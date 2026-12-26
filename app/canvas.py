from PySide6.QtCore import Qt, QRectF, QPointF, QSizeF, Signal, QEvent
from PySide6.QtGui import QColor, QPainter, QImage, QFont, QPen, QIcon
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene
from PySide6.QtMultimediaWidgets import QGraphicsVideoItem
from PySide6.QtMultimedia import QVideoFrame
from .ink import Ink, Stroke
from .media_tools import resource
from .theme import BODY, COLORS

WIDTH, HEIGHT = 1920, 1080


def paint_frame(frame, painter):
    options = QVideoFrame.PaintOptions()
    options.aspectRatioMode = Qt.KeepAspectRatio
    options.backgroundColor = QColor('#111d19')
    options.paintFlags = QVideoFrame.PaintOptions.PaintFlag.DontDrawSubtitles
    frame.paint(painter, QRectF(0, 0, WIDTH, HEIGHT), options)


class VideoItem(QGraphicsVideoItem):
    def paint(self, painter, option, widget=None):
        frame = self.videoSink().videoFrame()
        if frame.isValid():
            paint_frame(frame, painter)


class Canvas(QGraphicsView):
    togglePlayback = Signal()
    fullscreenRequested = Signal()
    inkChanged = Signal()

    def __init__(self):
        super().__init__()
        self.setScene(QGraphicsScene(0, 0, WIDTH, HEIGHT, self))
        self.video = VideoItem()
        self.video.setSize(QSizeF(WIDTH, HEIGHT))
        self.scene().addItem(self.video)
        self.setBackgroundBrush(QColor('#FFFFFF'))
        self.setFrameShape(QGraphicsView.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setRenderHint(QPainter.Antialiasing)
        self.setViewportUpdateMode(QGraphicsView.FullViewportUpdate)
        self.setAlignment(Qt.AlignCenter)
        self.viewport().setAttribute(Qt.WA_AcceptTouchEvents)
        self.viewport().setMouseTracking(True)
        self.ink = Ink()
        self.edit_guard = lambda: False
        self.tool = 'pointer'
        self.color = '#ffdf59'
        self.pen_width = 6
        self.eraser_radius = 24
        self.erase_last = None
        self.drawing = False
        self.loaded = False
        self._drop_hover = self._dragging = False
        self._video_icon = QIcon(str(resource('assets/icons/green/video.svg')))
        self.subtitle = ''
        self.subtitle_visible = True
        self.video.videoSink().videoFrameChanged.connect(lambda _: self.viewport().update())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fitInView(self.sceneRect(), Qt.KeepAspectRatio)

    def drawBackground(self, painter, rect):
        painter.fillRect(rect, QColor('#111d19' if self.loaded else '#FFFFFF'))

    def set_tool(self, tool):
        self.tool = tool
        self.viewport().setCursor(Qt.ArrowCursor if tool == 'pointer' else Qt.CrossCursor)
        if not self.loaded and self._drop_hover:
            self.viewport().update()

    def set_dragging(self, active):
        if self._dragging != active:
            self._dragging = active
            if not self.loaded:
                self.viewport().update()

    def _drop_rect(self):
        view = self.viewport().rect()
        width = min(640, view.width() - 48)
        # 44 px above the box for the tagline and gap, 16 px outer margins.
        height = min(246, view.height() - 76)
        return QRectF((view.width() - width) // 2, (view.height() - height + 44) // 2,
                      width, height)

    def _draw_welcome(self, painter):
        # Keep the UI in logical pixels. Only media, subtitles and ink scale with the scene.
        painter.save()
        painter.resetTransform()
        view = QRectF(self.viewport().rect())
        painter.fillRect(view, QColor(COLORS['canvas']))
        painter.setPen(QPen(QColor(COLORS['line']), 1))
        painter.setBrush(QColor(COLORS['surface']))
        painter.drawRoundedRect(view.adjusted(.5, .5, -.5, -.5), 16, 16)

        box = self._drop_rect()
        active = self._dragging or (self._drop_hover and self.tool == 'pointer')
        stroke = QColor(COLORS['primary' if active else 'button_line'])
        painter.setPen(QPen(stroke, 2, Qt.DashLine, Qt.FlatCap))
        painter.setBrush(QColor(COLORS['mint' if active else 'canvas']))
        painter.drawRoundedRect(box.adjusted(1, 1, -1, -1), 10, 10)

        def line(text, y, height, size, color, weight=QFont.Weight.DemiBold, spacing=0):
            font = QFont(BODY)
            font.setWeight(weight)
            font.setPixelSize(size)
            font.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
            painter.setFont(font)
            painter.setPen(QColor(color))
            painter.drawText(QRectF(box.x(), y, box.width(), height), Qt.AlignCenter, text)

        line('보고, 쓰고, 함께 배우다', box.y() - 44, 26, 17, COLORS['dark'])
        x = box.center().x()
        top = int(box.center().y()) - 87
        self._video_icon.paint(painter, int(x) - 32, top, 64, 64)
        line('영상을 끌어 놓거나', top + 70, 44, 29, COLORS['brand'])
        hint = '파일 열기를 눌러 주세요'
        line(hint, top + 114, 24, 16, COLORS['primary'])
        half = painter.fontMetrics().horizontalAdvance(hint) / 2
        painter.drawLine(QPointF(x - half, top + 139.5), QPointF(x + half, top + 139.5))
        line('MOV · MP4 · MKV · AVI · WebM', top + 152, 22, 15, COLORS['muted'],
             QFont.Weight.Normal, spacing=.6)
        painter.restore()

    def drawForeground(self, painter, rect):
        painter.setRenderHint(QPainter.Antialiasing)
        if not self.loaded:
            self._draw_welcome(painter)
        self.paint_subtitle(painter)
        self.ink.paint(painter)

    def paint_subtitle(self, painter):
        if not self.subtitle or not self.subtitle_visible:
            return
        painter.save()
        painter.setFont(QFont('Malgun Gothic', 28, QFont.Bold))
        rect = QRectF(100, 835, WIDTH - 200, 205)
        flags = Qt.AlignHCenter | Qt.AlignBottom | Qt.TextWordWrap
        painter.setPen(QColor('#000000'))
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            painter.drawText(rect.translated(dx, dy), flags, self.subtitle)
        painter.setPen(QColor('white'))
        painter.drawText(rect, flags, self.subtitle)
        painter.restore()

    def stroke_begin(self, point):
        if not self.edit_guard(): return
        if self.tool == 'pointer' or not self.sceneRect().contains(point):
            return
        self.drawing = True
        self.erase_last = point
        self.ink.checkpoint()
        if self.tool not in ('eraser', 'area_eraser'):
            self.ink.strokes.append(Stroke(self.color, self.pen_width * (4 if self.tool == 'marker' else 1), self.tool == 'marker'))
        self.stroke_move(point)

    def stroke_move(self, point):
        if not self.drawing:
            return
        point = QPointF(max(0, min(WIDTH, point.x())), max(0, min(HEIGHT, point.y())))
        if self.tool == 'area_eraser':
            self.ink.erase_area(self.erase_last, point, self.eraser_radius)
            self.erase_last = point
        elif self.tool == 'eraser':
            self.ink.strokes = [s for s in self.ink.strokes if not s.hits(point)]
        elif self.ink.strokes:
            self.ink.strokes[-1].add_point((point.x(), point.y()))
        self.viewport().update()
        self.inkChanged.emit()

    def stroke_end(self, point=None):
        if not self.drawing:
            return
        if point is not None:
            self.stroke_move(point)
        self.drawing = False
        self.ink.commit()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self.tool == 'pointer':
                self.togglePlayback.emit()
            else:
                self.stroke_begin(self.mapToScene(event.position().toPoint()))
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        self.stroke_move(self.mapToScene(event.position().toPoint()))

    def mouseReleaseEvent(self, event):
        self.stroke_end(self.mapToScene(event.position().toPoint()))
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if self.tool == 'pointer':
            self.fullscreenRequested.emit()
        event.accept()

    def viewportEvent(self, event):
        kind = event.type()
        if kind in (QEvent.MouseMove, QEvent.Leave) and not self.loaded:
            hover = kind == QEvent.MouseMove and self._drop_rect().contains(event.position())
            if hover != self._drop_hover:
                self._drop_hover = hover
                self.viewport().update()
        if kind in (QEvent.TouchBegin, QEvent.TouchUpdate, QEvent.TouchEnd, QEvent.TouchCancel):
            if self.tool != 'pointer':
                points = event.points()
                if points:
                    point = self.mapToScene(points[0].position().toPoint())
                    if kind == QEvent.TouchBegin:
                        self.stroke_begin(point)
                    elif kind == QEvent.TouchUpdate:
                        self.stroke_move(point)
                    else:
                        self.stroke_end(point)
                if kind in (QEvent.TouchEnd, QEvent.TouchCancel):
                    self.stroke_end()
                event.accept()
                return True
        if kind in (QEvent.TabletPress, QEvent.TabletMove, QEvent.TabletRelease) and self.tool != 'pointer':
            point = self.mapToScene(event.position().toPoint())
            if kind == QEvent.TabletPress:
                self.stroke_begin(point)
            elif kind == QEvent.TabletMove:
                self.stroke_move(point)
            else:
                self.stroke_end(point)
            event.accept()
            return True
        return super().viewportEvent(event)

    def capture(self, width=WIDTH, height=HEIGHT):
        # Decode only on explicit capture; never copy GPU frames to CPU every frame.
        frame = self.video.videoSink().videoFrame()
        if not frame.isValid():
            raise ValueError('캡처할 영상이 없습니다. 영상을 먼저 재생해 주세요.')
        result = QImage(width, height, QImage.Format_RGB32)
        result.fill(QColor('#111d19'))
        painter = QPainter(result)
        painter.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        # Recording asks for its own size directly instead of rescaling every 1080p frame.
        painter.scale(width / WIDTH, height / HEIGHT)
        # Same Qt rendering path as the screen, including MOV rotation/mirroring.
        paint_frame(frame, painter)
        self.paint_subtitle(painter)
        self.ink.paint(painter)
        painter.end()
        return result
