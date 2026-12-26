"""쎈 시리즈 공통 디자인 v1.2 · Qt에서 사용하는 색과 원본 서체."""
from PySide6.QtGui import QFontDatabase
from .media_tools import resource

COLORS = dict(
    canvas='#F2F0EB', surface='#FFFFFF', line='#E3E0D8', button_line='#D9D5CC',
    ink='#1F1F1F', strong='#111111', muted='#555555', dark='#1E3932',
    primary='#00754A', hover='#006A43', pressed='#005A39', busy='#8CC1AD',
    mint='#D4E9E2', brand='#006241', account='#E5F2EB', account_ink='#164B35',
    off_bg='#F6F5F1', off_line='#E8E5DE', off_ink='#8A8780',
    head='#DCEBE1', head_line='#BCD5C5', tool='#EEF3F8', tool_line='#CFDBE6',
    tool_button='#D6DFD8', foot_ink='#E3EFE7', danger='#C23B22', warn='#B25E09',
)
BODY = 'A2Z'
_loaded = False


def load_fonts():
    global _loaded
    if _loaded:
        return
    for name in ('A2Z-4Regular.ttf', 'A2Z-6SemiBold.ttf'):
        font_id = QFontDatabase.addApplicationFont(str(resource('assets/fonts/' + name)))
        if font_id < 0 or BODY not in QFontDatabase.applicationFontFamilies(font_id):
            raise RuntimeError('Bundled font could not be loaded: ' + name)
    _loaded = True
