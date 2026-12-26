from string import Template
from .media_tools import resource
from .theme import COLORS, BODY

# Qt style sheets measure the content box. Each 1px border adds 2px to its height.
STYLE = Template("""
QWidget { font-family:"$body","Malgun Gothic"; font-size:16px; font-weight:400; color:$ink; }
QMainWindow { background:$canvas; }
QDialog, QDialog QScrollArea > QWidget > QWidget { background:$surface; }
QFrame#header { background:$head; border-bottom:1px solid $head_line; }
QFrame#footer { background:$tool; border:1px solid $tool_line; border-radius:12px; }
QFrame#tools, QFrame#queuePanel, QFrame#overflow {
    background:$surface; border:1px solid $line; border-radius:16px;
}
QFrame#overflow { border-radius:10px; border-color:$button_line; }
QLabel#muted { color:$muted; font-size:15px; }
QLabel#section { font-weight:600; font-size:18px; color:$strong; }
QLabel#filename { font-weight:600; color:$strong; }
QLabel#dialogTitle { font-weight:600; font-size:21px; color:$strong; }
QLabel#authNotice { background:#FDF1E2; color:$warn; font-size:15px; border-radius:8px; padding:7px 14px; }
QLabel#status { background:$dark; color:$foot_ink; font-size:14px; padding:0 16px; }
QLabel#toast { background:$dark; color:white; border-radius:10px; padding:13px 20px; font-weight:600; }
QLabel#countdown { font-size:96px; color:white; background:$dark; border-radius:16px; font-weight:600; }
QLabel#clock { font-size:15px; color:$dark; }
QPushButton {
    font-weight:600; font-size:15px; color:$dark; background:$surface;
    border:1px solid $button_line; border-radius:8px; padding:0 14px; min-height:40px;
}
QWidget[compact="true"] QPushButton { font-size:14px; }
QFrame#header[compact="true"] QPushButton { padding:0 9px; }
QPushButton[band="true"] { min-height:42px; padding:0 10px; border-color:$tool_button; }
QPushButton[dialogAction="true"] { min-height:42px; font-size:16px; }
QPushButton#small { min-height:32px; font-size:14px; padding:0 10px; }
QPushButton#tool, QPushButton#color, QPushButton#utility { padding:0 5px; }
QPushButton#color { min-height:32px; }
QPushButton#account { background:$account; color:$account_ink; border-color:$primary; }
QPushButton#danger { color:$danger; }
QPushButton:hover { background:#FBFAF7; border-color:#BDB8AD; }
QPushButton:pressed { background:#F4F2ED; }
QPushButton:checked { background:$mint; border-color:$primary; color:$brand; }
QPushButton[band="true"]:checked, QPushButton#tool:checked { border:2px solid $primary; min-height:40px; }
QPushButton#primary { background:$primary; color:white; border-color:$primary; padding:0 18px; }
QPushButton#primary:hover { background:$hover; border-color:$hover; }
QPushButton#primary:pressed { background:$pressed; border-color:$pressed; }
QPushButton:disabled, QPushButton#primary:disabled, QPushButton#account:disabled,
QPushButton#danger:disabled, QPushButton#tool:disabled {
    background:$off_bg; border-color:$off_line; color:$off_ink;
}
QPushButton[busy="true"]:disabled, QPushButton#primary[busy="true"]:disabled, QPushButton[busy="true"] {
    background:$busy; border-color:$busy; color:white;
}
QScrollArea { border:0; background:transparent; }
QScrollBar { background:transparent; border:0; }
QScrollBar:vertical { width:10px; }
QScrollBar:horizontal { height:10px; }
QScrollBar::handle { background:#CFCAC0; border-radius:3px; margin:2px; min-height:24px; min-width:24px; }
QScrollBar::handle:hover { background:#B5B0A6; }
QScrollBar::add-line, QScrollBar::sub-line { height:0; width:0; }
QScrollBar::add-page, QScrollBar::sub-page { background:transparent; }
QSlider::groove:horizontal { height:6px; background:$tool_line; border-radius:3px; }
QSlider::sub-page:horizontal { background:$primary; border-radius:3px; }
QSlider::handle:horizontal { width:16px; margin:-7px 0; background:$primary; border:2px solid white; border-radius:10px; }
QProgressBar { background:$mint; border:0; border-radius:4px; text-align:center; }
QProgressBar::chunk { background:$primary; border-radius:4px; }
QLineEdit, QComboBox, QDoubleSpinBox {
    background:$surface; padding:0 10px; border:1px solid $button_line; border-radius:8px;
    min-height:38px; font-size:15px; selection-background-color:$primary; selection-color:white;
}
QDoubleSpinBox { padding-right:32px; min-height:40px; }
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    subcontrol-origin:padding; width:28px; height:19px; border:none;
}
QDoubleSpinBox::up-button { subcontrol-position:top right; }
QDoubleSpinBox::down-button { subcontrol-position:bottom right; }
QDoubleSpinBox::up-arrow { image:url("$plus"); width:14px; height:14px; }
QDoubleSpinBox::down-arrow { image:url("$minus"); width:14px; height:14px; }
QDoubleSpinBox QLineEdit { padding:0; border:none; min-height:0; }
QComboBox#speed { border-color:$tool_button; min-height:42px; }
QComboBox::drop-down { border:0; width:22px; }
QComboBox::down-arrow { image:url("$arrow"); width:13px; height:13px; }
QComboBox QAbstractItemView { background:$surface; selection-background-color:$mint; selection-color:$brand; padding:6px; }
QListWidget { background:$surface; border:0; outline:none; }
QListWidget::item { padding:10px 8px; background:#F3F5F1; border:2px solid transparent; border-radius:10px; }
QListWidget::item:selected { background:#E2EFE5; border-color:$primary; color:$brand; }
QCheckBox { font-size:15px; spacing:10px; padding:6px 0; }
QCheckBox::indicator { width:20px; height:20px; border:1px solid $button_line; border-radius:4px; background:$surface; }
QCheckBox::indicator:checked { background:$primary; border-color:$primary; image:url("$check"); }
QPlainTextEdit { background:$surface; padding:12px; border:1px solid $button_line; border-radius:8px; font-size:15px; }
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QDoubleSpinBox:focus { border-color:$primary; }
QToolTip, QLabel#tip { background:$dark; color:white; border:0; border-radius:7px; font-size:15px; padding:8px 12px; }
""").substitute(COLORS, body=BODY, check=resource('assets/icons/white/check.svg').as_posix(),
               plus=resource('assets/icons/green/plus.svg').as_posix(),
               minus=resource('assets/icons/green/minus.svg').as_posix(),
               arrow=resource('assets/icons/green/caret-down.svg').as_posix())
