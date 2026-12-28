import logging, sys
from PySide6.QtCore import Qt, QLockFile
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap, QLinearGradient, QPen
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon
from . import config, winapi
from .clock import Clock
from .settings import Settings

def make_icon(size=256):
    pm = QPixmap(size, size); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing); p.scale(size/256, size/256)
    g = QLinearGradient(0, 0, 256, 256); g.setColorAt(0, QColor("#35d0ff")); g.setColorAt(1, QColor("#7b2ff7"))
    p.setPen(Qt.NoPen); p.setBrush(g); p.drawRoundedRect(8, 8, 240, 240, 62, 62)
    p.setBrush(QColor(255, 255, 255, 60)); p.drawRoundedRect(22, 18, 212, 92, 46, 46)
    p.setPen(QPen(Qt.white, 16, Qt.SolidLine, Qt.RoundCap)); p.setBrush(Qt.NoBrush)
    p.drawEllipse(48, 48, 160, 160); p.drawLine(128, 128, 128, 82); p.drawLine(128, 128, 164, 146)
    p.end()
    return QIcon(pm)

def main():
    config.DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=config.DIR / "aquaclock.log", level=logging.WARNING)
    sys.excepthook = lambda *e: logging.error("Unhandled", exc_info=e)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    lock = QLockFile(str(config.DIR / "app.lock"))
    if not lock.tryLock(100):
        return
    cfg = config.load()
    app.setWindowIcon(make_icon())
    menu = QMenu()
    clock = Clock(cfg, menu)

    def persist():
        cfg["x"], cfg["y"] = clock.x(), clock.y()
        config.save(cfg)
    def apply():
        clock.apply()
        winapi.autostart(cfg["autostart"])
    clock.moved = persist
    dialog = Settings(cfg, apply, persist)

    def toggle(key):
        cfg[key] = not cfg[key]; apply(); persist()
    def quit_():
        if dialog.isVisible(): dialog.reject()
        persist(); app.quit()

    menu.addAction("Settings…", dialog.open_fresh)
    menu.addAction("Show / hide", lambda: clock.setVisible(not clock.isVisible()))
    checks = {}
    for key, label in (("on_top", "Always on top"), ("locked", "Lock position"), ("click_through", "Click-through")):
        checks[key] = menu.addAction(label, lambda k=key: toggle(k))
        checks[key].setCheckable(True)
    menu.aboutToShow.connect(lambda: [a.setChecked(cfg[k]) for k, a in checks.items()])
    menu.addAction("Exit", quit_)

    tray = QSystemTrayIcon(make_icon(), app)
    tray.setToolTip("AquaClock"); tray.setContextMenu(menu)
    tray.activated.connect(lambda r: r == QSystemTrayIcon.DoubleClick and dialog.open_fresh())
    tray.show()

    def close(e):
        e.ignore()
        clock.hide() if cfg["to_tray"] and tray.isSystemTrayAvailable() else quit_()
    clock.closeEvent = close

    apply()
    area = app.primaryScreen().availableGeometry()
    visible = cfg["x"] is not None and any(
        s.availableGeometry().contains(cfg["x"] + 40, cfg["y"] + 40) for s in app.screens())
    clock.move(cfg["x"], cfg["y"]) if visible else clock.move(area.right() - clock.width() - 30, area.top() + 30)
    app.aboutToQuit.connect(tray.hide)
    if "--smoke" in sys.argv:
        from PySide6.QtCore import QTimer
        def smoke():
            dialog.open_fresh(); app.processEvents()
            clock.grab().save("smoke_clock.png"); dialog.grab().save("smoke_settings.png")
            app.quit()
        QTimer.singleShot(2500, smoke)
    sys.exit(app.exec())
