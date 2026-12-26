"""Keep each group in one piece when a row or a side panel runs out of room."""
from PySide6.QtCore import Qt, QEvent, QPoint
from PySide6.QtWidgets import QPushButton, QFrame, QWidget, QHBoxLayout, QVBoxLayout, QSizePolicy, QLabel
from .controls import button


class MorePopup(QFrame):
    def __init__(self, owner):
        super().__init__(owner, Qt.Popup | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.panel = QFrame(objectName='overflow')
        layout.addWidget(self.panel)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


class ToolStrip(QWidget):
    """Move the actual trailing controls into a popup, preserving all state and signals."""

    def __init__(self, title=None):
        super().__init__()
        self.vertical = bool(title)
        self.items = []
        self.split = self.trailing = None
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.line = (QVBoxLayout if title else QHBoxLayout)(self)
        self.line.setContentsMargins(0, 0, 0, 0)
        self.line.setSpacing(6 if title else 8)
        self.popup = MorePopup(self)
        self.extra = QVBoxLayout(self.popup.panel)
        self.extra.setContentsMargins(10, 10, 10, 10)
        self.extra.setSpacing(6)
        self.more = button('더보기', self.show_more, 'small' if title else None)
        self.more.setAccessibleName((title or '재생 도구') + ' 더보기')
        if title:
            heading = QHBoxLayout()
            heading.addWidget(QLabel(title, objectName='section'), 1)
            heading.addWidget(self.more)
            self.line.addLayout(heading)
            self.line.addStretch()
        else:
            self.more.setProperty('band', True)
            self.line.addStretch()
            self.line.addWidget(self.more)

    def add_control(self, item, *, trailing=False):
        if not self.vertical:
            item.setProperty('band', True)
        if trailing:
            self.trailing = item
        if self.vertical:
            for b in ([item] if isinstance(item, QPushButton) else item.findChildren(QPushButton)):
                b.clicked.connect(self.popup.hide)
        self.items.append(item)
        self.line.insertWidget(self._index(item, len(self.items) - 1), item)

    def _index(self, item, i):
        if item is self.trailing:
            return self.line.indexOf(self.more)
        return i + int(self.vertical)

    def fit(self):
        gap = self.line.spacing()
        if self.vertical:
            room = self.height() - self.more.sizeHint().height() - gap
            sizes = [item.sizeHint().height() for item in self.items]
        else:
            room = self.width()
            sizes = [max(item.minimumWidth(), item.sizeHint().width()) for item in self.items]
        total = sum(sizes) + gap * (len(sizes) - 1)
        n = len(sizes)
        if not self.vertical and total > room:
            room -= self.more.sizeHint().width() + gap
        while n and total > room:
            n -= 1
            total -= sizes[n] + gap
        if n == self.split:
            return
        self.split = n
        self.popup.hide()
        for i, item in enumerate(self.items):
            if i >= n:
                self.extra.insertWidget(i - n, item)
            elif item.parentWidget() != self:
                self.line.insertWidget(self._index(item, i), item)
            item.show()
        self.more.setVisible(n < len(self.items))

    def resizeEvent(self, event):
        self.fit()
        super().resizeEvent(event)

    def event(self, event):
        if event.type() == QEvent.LayoutRequest and self.isVisible():
            self.fit()
        return super().event(event)

    def show_more(self):
        self.popup.adjustSize()
        self.popup.resize(max(self.width() + 22 if self.vertical else 0,
                              self.popup.sizeHint().width()), self.popup.sizeHint().height())
        screen = self.screen().availableGeometry()
        corner = self.more.mapToGlobal(QPoint(self.more.width(), 0))
        x = corner.x() - self.popup.width()
        y = corner.y() + self.more.height() + 6 if self.vertical else corner.y() - self.popup.height() - 6
        self.popup.move(max(screen.left(), min(x, screen.right() - self.popup.width())),
                        max(screen.top(), min(y, screen.bottom() - self.popup.height())))
        self.popup.show()
        self.popup.focusNextChild()
