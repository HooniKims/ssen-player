"""Keyboard and hover cues drawn outside the media scene."""
from PySide6.QtCore import QObject, QEvent, QPoint, Qt, QTimer
from PySide6.QtGui import QColor, QTextLayout, QTextOption
from PySide6.QtWidgets import (QLabel, QWidget, QFrame, QAbstractButton, QComboBox, QSlider,
                               QGraphicsDropShadowEffect)


def shadow(widget, offset, radius, alpha):
    effect = QGraphicsDropShadowEffect(widget)
    effect.setOffset(0, offset)
    effect.setBlurRadius(radius)
    effect.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(effect)


def wrap_message(label, text, width):
    """Allow a long path or URL to break even if it contains no spaces."""
    label.ensurePolished()
    lines = []
    for paragraph in text.split('\n'):
        # QTextLine offsets count UTF-16 code units, including surrogate pairs.
        encoded = paragraph.encode('utf-16-le')
        layout = QTextLayout(paragraph, label.font())
        option = QTextOption()
        option.setWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        layout.setTextOption(option)
        layout.beginLayout()
        while (line := layout.createLine()).isValid():
            line.setLineWidth(width)
            start = line.textStart()
            lines.append(encoded[2*start:2*(start + line.textLength())].decode('utf-16-le').rstrip())
        layout.endLayout()
    return '\n'.join(lines)


class WidgetHints(QObject):
    def __init__(self, window):
        super().__init__(window)
        self.target = None
        self.focus = None
        self.timer = QTimer(self, singleShot=True, interval=450)
        self.timer.timeout.connect(self.show_tip)
        self.tip = QLabel(window, Qt.ToolTip | Qt.FramelessWindowHint, objectName='tip')
        self.tip.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.tip.setAttribute(Qt.WA_ShowWithoutActivating)
        self.tip.setTextFormat(Qt.PlainText)
        self.ring = QFrame(window)
        self.ring.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.ring.setStyleSheet('border:3px solid rgba(0,117,74,115); border-radius:12px;')
        self.ring.hide()
        for widget in window.findChildren(QWidget):
            if isinstance(widget, (QAbstractButton, QComboBox, QSlider)) or widget in (window.filename, window.status):
                widget.installEventFilter(self)

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QEvent.ToolTip and obj.toolTip():
            return True
        if kind == QEvent.Enter and obj.toolTip():
            self.target = obj
            self.timer.start()
        elif obj is self.target and kind in (QEvent.Leave, QEvent.Hide, QEvent.MouseButtonPress, QEvent.KeyPress):
            self.timer.stop()
            self.tip.hide()
            self.target = None
        if kind == QEvent.FocusIn and event.reason() in (Qt.TabFocusReason, Qt.BacktabFocusReason):
            self.focus = obj
            self.ring.setParent(obj.window())
            self.ring.show()
            self.ring.raise_()
        elif self.focus is obj and kind in (QEvent.FocusOut, QEvent.Hide, QEvent.MouseButtonPress):
            self.ring.hide()
            self.focus = None
        if self.focus is obj and kind in (QEvent.FocusIn, QEvent.Move, QEvent.Resize):
            self.ring.setGeometry(obj.rect().translated(obj.mapTo(obj.window(), QPoint())).adjusted(-5,-5,5,5))
        return False

    def show_tip(self):
        widget = self.target
        if not widget or not widget.isVisible():
            return
        screen = widget.screen().availableGeometry()
        self.tip.setText(wrap_message(self.tip, widget.toolTip(), min(352, screen.width()-44)))
        self.tip.adjustSize()
        origin = widget.mapToGlobal(QPoint())
        x = origin.x() + (widget.width() - self.tip.width()) // 2
        y = origin.y() + widget.height() + 7
        if y + self.tip.height() > screen.bottom():
            y = origin.y() - self.tip.height() - 7
        self.tip.move(max(screen.left()+8, min(x, screen.right()-self.tip.width()-8)), max(screen.top(), y))
        self.tip.show()
