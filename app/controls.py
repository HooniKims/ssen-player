"""Family-app buttons with bundled Phosphor icons and touch targets."""
from functools import lru_cache
from PySide6.QtCore import Qt, QSize, QRectF, QTimer
from PySide6.QtGui import QIcon, QPainter, QPalette, QColor, QPen, QFontMetricsF
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QStyleOptionButton, QStyle
from .media_tools import resource
from .theme import COLORS

ICONS = {'파일 열기':'folder-open','YouTube':'youtube-logo','재생 목록':'list-bullets',
    '설정':'sliders-horizontal','선택':'cursor','펜':'pen','형광펜':'highlighter',
    '지우개':'eraser','되돌리기':'arrow-counter-clockwise','다시 실행':'arrow-clockwise',
    '모두 지우기':'trash','캡처 저장':'camera','저장 폴더':'folder-open',
    '전체 화면':'corners-out','완전 화면':'corners-out','창 모드':'corners-in',
    '이전':'skip-back','다음':'skip-forward','−5초':'rewind','+5초':'fast-forward',
    '재생':'play','일시 정지':'pause','한 편 반복':'repeat','음소거':'speaker-high',
    '소리 켜기':'speaker-slash','여기부터':'bookmark-simple','여기까지':'bookmark-simple',
    '반복 해제':'repeat','구간 설정':'scissors','수업 녹화':'record','수업 도구 보기':'pen',
    '5초 후 재생':'timer', '획 지우개':'eraser', '부분 지우개':'eraser',
    '닫기':'x','취소':'x','다음에':'x','나중에':'x','기본 앱 설정 열기':'sliders-horizontal','이용약관 보기':'file','이용약관 닫기':'file',
    '새 버전 확인':'arrow-clockwise','지금 업데이트':'download','업데이트 확인':'arrow-clockwise',
    '저장 폴더 변경':'folder-open','기본 동영상 앱으로 설정':'sliders-horizontal',
    '이용권':'shield-check','센스쿨 계정':'shield-check','무료 체험':'shield-check','통합 이용권':'shield-check',
    '업데이트':'download','새 ZIP 받기':'download','재시작하여 설치':'arrow-clockwise','지금 확인':'arrow-clockwise',
    '업데이트 확인 중…':'arrow-clockwise','이 버전 건너뛰기':'skip-forward','이 버전은 건너뛰었어요':'skip-forward',
    '자막':'subtitles','자막 파일 열기 · SRT / SMI / VTT':'subtitles','더보기':'list',
    '위로':'arrow-up','아래로':'arrow-down','삭제':'trash','선택 구간 삭제':'trash',
    'YouTube 링크 추가':'youtube-logo','목록에 추가':'plus','업데이트 안내':'arrow-clockwise',
    '−0.5초':'minus','+0.5초':'plus',
    '검색 / 열기':'search','현재 위치':'bookmark-simple','녹화 시작':'record'}

@lru_cache(maxsize=100)
def icon(name, primary=False):
    result = QIcon()
    # SVG is the first source, so Qt selects its scalable SVG icon engine.
    # Do not cap the source at 20/40 raster pixels on high-DPI whiteboards.
    for state, color in [(QIcon.Off, 'white' if primary else 'green'), (QIcon.On, 'white' if primary else 'green')]:
        result.addFile(str(resource(f'assets/icons/{color}/{name}.svg')), QSize(), QIcon.Normal, state)
    return result

class ActionButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setIconSize(QSize(18,18))
        self.setText(text)

    def setText(self, text):
        super().setText(text)
        self.setAccessibleName(text)
        key = '수업 녹화' if text.startswith('녹화 ') else text
        symbol = ICONS.get(key)
        if symbol is None:
            symbol = ('folder-open' if '열기' in text else 'download' if '저장' in text else
                      'x' if '닫' in text or '삭제' in text else 'repeat' if '반복' in text else
                      'check' if '완료' in text else 'file')
        self.setIcon(icon(symbol))

    def set_busy(self, busy):
        if bool(self.property('busy')) == busy:
            return
        self.setProperty('busy', busy)
        self.style().unpolish(self)
        self.style().polish(self)
        if busy:
            self._angle = 0
            self._spinner = QTimer(self)
            self._spinner.timeout.connect(self._spin)
            self._spinner.start(50)
        else:
            self._spinner.stop()
            self._spinner.deleteLater()
        self.update()

    def _spin(self):
        self._angle = (self._angle + 18) % 360
        self.update()

    def gap(self):
        if self.iconSize().width() == 17:
            return 4
        return 6 if self.property('band') else 7

    def sizeHint(self):
        size = super().sizeHint()
        # Qt reserves four pixels between icon and text. The series uses 4, 6 or 7.
        size.setWidth(size.width() + self.gap() - 4)
        return size

    def paintEvent(self, event):
        option = QStyleOptionButton()
        self.initStyleOption(option)
        option.text = ''
        option.icon = QIcon()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        self.style().drawControl(QStyle.CE_PushButton, option, painter, self)
        fm = QFontMetricsF(self.font())
        text = self.text().replace('&', '')
        side = self.iconSize().width()
        offset = side + self.gap()
        x = (self.width() - fm.horizontalAdvance(text) - offset) / 2
        y = (self.height() - side) / 2
        swatch = self.property('swatch')
        busy = self.property('busy')
        if busy:
            painter.setPen(QPen(QColor('white'), 2, Qt.SolidLine, Qt.RoundCap))
            painter.drawArc(QRectF(x+2, y+2, side-4, side-4), -self._angle*16, 260*16)
        elif swatch:
            painter.setPen(QPen(QColor(COLORS['button_line']), 1))
            painter.setBrush(QColor(swatch))
            painter.drawRoundedRect(QRectF(x, y, side, side), 3, 3)
        else:
            pix = self.icon().pixmap(self.iconSize(), self.devicePixelRatioF())
            if not pix.isNull():
                tint = QPainter(pix)
                tint.setCompositionMode(QPainter.CompositionMode_SourceIn)
                ink = self.palette().color(QPalette.ButtonText)
                if ink.name().upper() in (COLORS['dark'], COLORS['brand']):
                    ink = QColor(COLORS['primary'])
                tint.fillRect(pix.rect(), ink)
                tint.end()
                painter.drawPixmap(round(x), round(y), pix)
        if busy:
            painter.setPen(QColor('white'))
        elif self.isChecked() and self.isEnabled():
            painter.setPen(QColor(COLORS['brand']))
        else:
            painter.setPen(self.palette().color(QPalette.ButtonText))
        painter.drawText(QRectF(x + offset, 0, self.width(), self.height()),
                         Qt.AlignVCenter | Qt.AlignLeft | Qt.TextSingleLine, text)

def button(text, callback, name=None, tip=None):
    b = ActionButton(text)
    if name:
        b.setObjectName(name)
        b.setText(text)
    b.clicked.connect(callback)
    if tip: b.setToolTip(tip)
    return b

def icon_only(b):
    # Compatibility for existing callers: all actions now retain visible labels.
    b.setToolTip(b.toolTip() or b.text())
    return b

def dialog_actions(*buttons):
    row = QHBoxLayout()
    row.setSpacing(8)
    row.addStretch()
    for action in buttons:
        action.setProperty('dialogAction', True)
        row.addWidget(action)
    return row
