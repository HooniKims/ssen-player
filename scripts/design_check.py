"""Capture the shared design's five Qt window sizes without a network or a real account."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PySide6.QtCore import Qt, QSettings, QSize
from PySide6.QtGui import QRawFont
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from app.controls import ActionButton
from app.style import STYLE
from app.theme import load_fonts
from scripts.qa_auth import test_player

SIZES = [(1920, 1009), (1440, 900), (1366, 768), (1280, 800), (1024, 700)]


def verify_buttons(container):
    for b in container.findChildren(ActionButton):
        if not b.isVisible() or b.window() is not container:
            continue
        text_width = b.fontMetrics().horizontalAdvance(b.text())
        needed = text_width + b.gap() + b.iconSize().width() + 4
        assert b.width() >= needed, (b.text(), b.width(), needed)
        assert b.parentWidget().rect().contains(b.geometry()), (b.text(), b.geometry())
        assert QRawFont.fromFont(b.font()).weight() == 600, b.text()


def check(w, out):
    w.show()
    for width, height in SIZES:
        w.resize(width, height)
        w.auth_changed({'ready': True, 'canEdit': True, 'plan': 'edu_free'})
        QTest.qWait(80)
        assert w.size() == QSize(width, height), w.size()
        image = w.grab().toImage()
        scale = image.devicePixelRatio()
        for x, y, expected in ((5, 8, '#dcebe1'), (30, w.footer.y()+4, '#eef3f8'),
                               (5, height-8, '#1e3932')):
            actual = image.pixelColor(round(x * scale), round(y * scale)).name()
            assert actual == expected, (width, expected, actual)
        assert w.header.height() == 72 and w.status.height() == 42
        assert QRawFont.fromFont(w.status.font()).weight() == 400
        assert QRawFont.fromFont(w.play_button.font()).familyName() == 'A2Z'
        assert w.version_button.font().pixelSize() == 11
        assert w.play_button.font().pixelSize() == (14 if width <= 1440 else 15)
        assert image.save(str(out / f'시작화면-{width}-{round(scale*100)}.png'))
        verify_buttons(w)
        w.queue_button.click()
        w.filename.setText('긴 파일 이름 ' * 40)
        w.auth_button.setText('이용권 확인 중…')
        w.play_button.setText('일시 정지')
        w.mute_button.setText('소리 켜기')
        w.ab_button.setText('반복 해제')
        w.record_button.setText('녹화 종료 01:00')
        w.auth_notice.show()
        QTest.qWait(50)
        verify_buttons(w)
        assert w.queue_list.horizontalScrollBar().maximum() == 0
        for strip in (w.tools, w.transport):
            assert all(i.isVisible() and strip.rect().contains(i.geometry())
                       for i in strip.items[:strip.split]), width
            if strip.more.isVisible():
                strip.more.click()
                QTest.qWait(40)
                assert strip.popup.isVisible()
                assert all(i.isVisible() for i in strip.items[strip.split:])
                verify_buttons(strip.popup)
                QTest.keyClick(strip.popup, Qt.Key_Escape)
                assert not strip.popup.isVisible()
        w.queue_button.click()
        w.filename.setText('수업에 집중하는 영상 플레이어')
        w.play_button.setText('재생')
        w.mute_button.setText('음소거')
        w.ab_button.setText('여기부터')
        w.record_button.setText('수업 녹화')
        print(width, height, 'OK')

    # Disabled takes precedence over primary. Busy takes precedence over disabled.
    w.play_button.setEnabled(False)
    for busy, color in ((False, '#f6f5f1'), (True, '#8cc1ad')):
        w.play_button.set_busy(busy)
        face = w.play_button.grab().toImage()
        assert face.pixelColor(round(10 * scale), round(10 * scale)).name() == color
    w.play_button.set_busy(False)
    w.play_button.setEnabled(True)
    w.tools.more.click()
    w.colors.buttons()[1].click()
    assert w.canvas.color == '#ff6565' and w.canvas.tool == 'pen'
    assert not w.tools.popup.isVisible()
    w.transport.more.click()
    w.mute_button.click()
    assert w.audio.isMuted()
    w.transport.popup.close()
    w.resize(1440, 900)
    QTest.qWait(50)
    assert w.mute_button.isVisible() and w.mute_button.text() == '소리 켜기'
    assert w.colors.buttons()[1].isChecked()
    w.notify('캡처 저장 완료 · ' + '저장경로' * 25)
    assert w.toast.geometry().bottom() < w.footer.y()
    assert all(w.toast.fontMetrics().horizontalAdvance(line) <= w.toast.width()-40
               for line in w.toast.text().splitlines())


if __name__ == '__main__':
    QApplication.setAttribute(Qt.AA_ShareOpenGLContexts)
    app = QApplication([])
    load_fonts()
    app.setStyle('Fusion')
    app.setStyleSheet(STYLE)
    output = ROOT / 'artifacts/qa/design'
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        window = test_player(QSettings(str(Path(tmp) / 'test.ini'), QSettings.IniFormat))
        try:
            check(window, output)
        finally:
            window.close()
