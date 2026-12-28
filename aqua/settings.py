import copy, zoneinfo
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import *
from . import config

STYLE = """QDialog,QTabWidget::pane,QWidget#page{background:#151a28;color:#eef;border:0}
QLabel,QCheckBox{color:#eef}QTabBar::tab{color:#aab;padding:8px 18px}
QTabBar::tab:selected{color:white;border-bottom:2px solid #4cc2ff}
QPushButton,QComboBox,QLineEdit,QFontComboBox{background:#252d43;color:white;border:1px solid #3a4565;border-radius:8px;padding:6px}
QPushButton:hover{background:#34405f}"""

TABS = {
 "Appearance": [("transparency","Glass opacity",(0,100)), ("blur","Windows blur",bool),
    ("frost","Frost strength",(0,100)), ("scale","Clock size %",(60,200)), ("width","Width",(260,800)),
    ("height","Height",(140,500)), ("radius","Corner radius",(0,70)), ("color1","Glass color","color"),
    ("color2","Gradient color","color"), ("reflections","Reflections",bool),
    ("animations","Animations",bool), ("light","Light theme",bool)],
 "Clock": [("glass_digits","Liquid glass numbers",bool), ("analog","Analog mode",bool), ("hour24","24-hour format",bool), ("seconds","Show seconds",bool),
    ("date","Show date",bool), ("font","Font","font"), ("time_size","Time size",(24,140)),
    ("date_size","Date size",(9,36)), ("text_color","Text color","color"), ("zone","Time zone","zone"),
    ("weather","Weather (online)",bool), ("city","Weather city","str")],
 "Desktop": [("on_top","Always on top",bool), ("locked","Lock position",bool),
    ("autostart","Start with Windows",bool), ("hide_taskbar","Hide taskbar icon",bool),
    ("click_through","Click-through (undo from tray)",bool), ("to_tray","Close to tray",bool)],
}

class Settings(QDialog):
    def __init__(self, cfg, apply, persist):
        super().__init__()
        self.cfg, self.apply, self.persist = cfg, apply, persist
        self.setWindowTitle("AquaClock Dashboard")
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.setStyleSheet(STYLE)
        self.resize(430, 620)
        self.setters, self.loading = {}, False
        root = QVBoxLayout(self)
        row = QHBoxLayout()
        self.themes = QComboBox()
        self.themes.activated.connect(self.pick_theme)
        row.addWidget(self.themes, 1)
        self.button(row, "Save as theme", self.save_theme)
        root.addLayout(row)
        tabs = QTabWidget()
        for name, fields in TABS.items():
            page = QWidget(objectName="page")
            form = QFormLayout(page)
            for key, label, kind in fields:
                form.addRow(label, self.control(key, kind))
            tabs.addTab(page, name)
        root.addWidget(tabs)
        row = QHBoxLayout()
        self.button(row, "Reset to Default", self.reset)
        self.button(row, "Cancel", self.reject)
        self.button(row, "Save Settings", self.accept)
        root.addLayout(row)

    def button(self, layout, text, fn):
        b = QPushButton(text, autoDefault=False)
        b.clicked.connect(lambda: fn())
        layout.addWidget(b)
        return b

    def set(self, key, value):
        if not self.loading:
            self.cfg[key] = value
            self.apply()

    def control(self, key, kind):
        change = lambda v: self.set(key, v)
        if kind is bool:
            w = QCheckBox(); w.toggled.connect(change); setter = w.setChecked
        elif isinstance(kind, tuple):
            w = QSlider(Qt.Horizontal); w.setRange(*kind); w.valueChanged.connect(change); setter = w.setValue
        elif kind == "color":
            w = QPushButton(autoDefault=False)
            def pick():
                c = QColorDialog.getColor(QColor(self.cfg[key]), self)
                if c.isValid():
                    self.set(key, c.name()); setter(c.name())
            w.clicked.connect(pick)
            def setter(v):
                w.setText(v)
                w.setStyleSheet(f"background:{v};color:{'black' if QColor(v).lightness()>128 else 'white'}")
        elif kind == "font":
            w = QFontComboBox(); w.currentFontChanged.connect(lambda f: change(f.family()))
            setter = lambda v: w.setCurrentFont(QFont(v))
        elif kind == "zone":
            w = QComboBox(); w.addItems(["Local"] + sorted(zoneinfo.available_timezones()))
            w.currentTextChanged.connect(change); setter = w.setCurrentText
        else:
            w = QLineEdit(); w.editingFinished.connect(lambda: change(w.text().strip())); setter = w.setText
        self.setters[key] = setter
        return w

    def refresh(self):
        self.loading = True
        for k, f in self.setters.items():
            f(self.cfg[k])
        self.themes.clear()
        self.themes.addItems(["Choose a theme…", *config.PRESETS, *self.cfg["themes"]])
        self.loading = False

    def open_fresh(self):
        if not self.isVisible():
            self.backup = copy.deepcopy(self.cfg)
            self.refresh()
        self.show(); self.raise_(); self.activateWindow()

    def pick_theme(self, _):
        name = self.themes.currentText()
        t = config.PRESETS.get(name) or self.cfg["themes"].get(name)
        if t:
            self.cfg.update(t); self.refresh(); self.apply()

    def save_theme(self):
        name, ok = QInputDialog.getText(self, "Save theme", "Theme name:")
        name = name.strip()
        if ok and name and name not in config.PRESETS:
            self.cfg["themes"][name] = {k: self.cfg[k] for k in config.theme("", "")}
            self.backup["themes"] = copy.deepcopy(self.cfg["themes"])
            self.persist(); self.refresh()

    def reset(self):
        keep = self.cfg["themes"]
        self.cfg.update(copy.deepcopy(config.DEFAULTS), themes=keep)
        self.refresh(); self.apply()

    def accept(self):
        self.persist(); super().accept()

    def reject(self):
        pos = self.cfg["x"], self.cfg["y"]
        self.cfg.update(self.backup)
        self.cfg["x"], self.cfg["y"] = pos
        self.apply(); super().reject()
