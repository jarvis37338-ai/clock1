import json, math, threading, time, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF, Signal
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget
from . import glass, winapi

def get_json(url, **q):
    with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(q), timeout=8) as r:
        return json.load(r)

class Clock(QWidget):
    weather_ready = Signal(str)

    def __init__(self, cfg, menu):
        super().__init__()
        self.cfg, self.menu, self.drag, self.weather = cfg, menu, None, ""
        self.bg, self.grabbed, self.refract = None, 0, False
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle("AquaClock")
        self.weather_ready.connect(self.set_weather)
        self.timer = QTimer(self, timeout=self.tick)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.wtimer = QTimer(self, timeout=self.fetch_weather, interval=1800000)
        self.last = None

    def apply(self):
        c = self.cfg
        flags = Qt.FramelessWindowHint
        if c["on_top"]: flags |= Qt.WindowStaysOnTopHint
        if c["hide_taskbar"]: flags |= Qt.Tool
        if c["click_through"]: flags |= Qt.WindowTransparentForInput
        if flags != getattr(self, "flags_", None):
            self.flags_ = flags
            self.setWindowFlags(flags)
        k = c["scale"] / 100
        self.setFixedSize(int(c["width"] * k), int(c["height"] * k))
        self.show()
        digits = c["glass_digits"] and not c["analog"]
        self.refract = winapi.hide_from_capture(int(self.winId()), digits) and digits
        self.bg, self.grabbed = None, 0
        dpr = self.devicePixelRatioF()
        winapi.blur(int(self.winId()), c["blur"] and not digits, QColor(c["color1"]).getRgb()[:3], c["frost"],
                    int(self.width() * dpr), int(self.height() * dpr), int(c["radius"] * k * dpr))
        self.timer.start(50 if c["animations"] else 200)
        key = (c["weather"], c["city"])
        if key != getattr(self, "wkey", None):
            self.wkey, self.weather = key, ""
            self.wtimer.start() if c["weather"] else self.wtimer.stop()
            if c["weather"]: self.fetch_weather()
        self.update()

    def fetch_weather(self):
        city = self.cfg["city"]
        def work():
            try:
                p = get_json("https://geocoding-api.open-meteo.com/v1/search", name=city, count=1)["results"][0]
                t = get_json("https://api.open-meteo.com/v1/forecast", latitude=p["latitude"],
                             longitude=p["longitude"], current="temperature_2m")["current"]["temperature_2m"]
                self.weather_ready.emit(f'{p["name"]}  {t:.0f}°C')
            except Exception:
                self.weather_ready.emit("Weather unavailable")
        threading.Thread(target=work, daemon=True).start()

    def set_weather(self, s):
        self.weather = s
        self.update()

    def now(self):
        z = self.cfg["zone"]
        try:
            return datetime.now() if z == "Local" else datetime.now(ZoneInfo(z))
        except Exception:
            return datetime.now()

    def tick(self):
        sec = int(time.time())
        if self.refract and self.isVisible() and time.time() - self.grabbed > .5:
            self.grabbed, g = time.time(), self.geometry()
            s = self.screen()
            o = s.geometry().topLeft()
            self.bg = s.grabWindow(0, g.x() - o.x(), g.y() - o.y(), g.width(), g.height())
            self.update()
        # repaint once a second unless the gradient is animating
        if self.isVisible() and (self.cfg["animations"] or sec != self.last):
            self.last = sec
            self.update()

    def paintEvent(self, _):
        c, p = self.cfg, QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        k = c["scale"] / 100
        p.scale(k, k)
        w, h = c["width"], c["height"]
        r = QRectF(1, 1, w - 2, h - 2)
        if c["glass_digits"] and not c["analog"]:
            self.paint_digits(p, w, h)
            return
        path = QPainterPath()
        path.addRoundedRect(r, c["radius"], c["radius"])
        t = time.time() * .35 if c["animations"] else 0.8
        def col(name, a):
            q = QColor(name)
            q.setAlpha(int(a))
            return q
        a = c["transparency"] * 2.55
        g = QLinearGradient(w * (.5 + .5 * math.cos(t)), 0, w * (.5 - .5 * math.cos(t)), h)
        g.setColorAt(0, col(c["color1"], a))
        g.setColorAt(1, col(c["color2"], a))
        # alpha 1 keeps the whole surface draggable even when fully clear
        p.fillPath(path, QColor(128, 128, 128, 1))
        p.fillPath(path, g)
        p.fillPath(path, col("#ffffff" if c["light"] else "#000000", 30))
        if c["reflections"]:
            p.save()
            p.setClipPath(path)
            blob = QRadialGradient(w * (.5 + .4 * math.sin(t * 1.3)), h * (.5 + .4 * math.cos(t)), w * .45)
            blob.setColorAt(0, col("#ffffff", 55))
            blob.setColorAt(1, col("#ffffff", 0))
            p.fillRect(r, blob)
            sheen = QLinearGradient(0, 0, 0, h * .5)
            sheen.setColorAt(0, col("#ffffff", 80))
            sheen.setColorAt(1, col("#ffffff", 0))
            p.setPen(Qt.NoPen)
            p.setBrush(sheen)
            p.drawRoundedRect(QRectF(7, 5, w - 14, h * .45), c["radius"] * .8, c["radius"] * .8)
            p.restore()
        rim = QLinearGradient(0, 0, w, h)
        for pos, al in ((0, 210), (.45, 35), (1, 140)):
            rim.setColorAt(pos, col("#ffffff", al))
        p.setPen(QPen(rim, 1.6))
        p.drawPath(path)

        now = self.now()
        p.setPen(QColor(c["text_color"]))
        def text(y, height, s, size, weight=QFont.Normal):
            f = QFont(c["font"])
            f.setPixelSize(size)
            f.setWeight(weight)
            p.setFont(f)
            p.drawText(QRectF(0, y, w, height), Qt.AlignCenter, s)
        info = []
        if c["date"]: info.append(now.strftime("%A, %d %B %Y"))
        if c["zone"] != "Local": info.append(c["zone"].split("/")[-1].replace("_", " "))
        if c["weather"] and self.weather: info.append(self.weather)
        lh = c["date_size"] * 1.5
        area = h - lh * len(info) - 20
        if c["analog"]:
            self.dial(p, QPointF(w / 2, 10 + area / 2), max(10, min(area, w) / 2 - 2), now)
        else:
            fmt = ("%H" if c["hour24"] else "%I") + ":%M" + (":%S" if c["seconds"] else "")
            s = now.strftime(fmt)
            if not c["hour24"]: s += " " + ("AM" if now.hour < 12 else "PM")
            f = QFont(c["font"])
            f.setPixelSize(c["time_size"])
            f.setWeight(QFont.Light)
            from PySide6.QtGui import QFontMetrics
            fit = min(1, (w - 30) / max(1, QFontMetrics(f).horizontalAdvance(s)))
            text(10, area, s, max(8, int(c["time_size"] * fit)), QFont.Light)
        for i, line in enumerate(info):
            text(10 + area + i * lh, lh, line, c["date_size"])

    def paint_digits(self, p, w, h):
        c, now = self.cfg, self.now()
        p.fillRect(0, 0, w, h, QColor(128, 128, 128, 1))  # keeps it draggable
        fmt = ("%H" if c["hour24"] else "%I") + ":%M" + (":%S" if c["seconds"] else "")
        s = now.strftime(fmt)
        if not c["hour24"]: s = s.lstrip("0")
        foot = c["date_size"] * 2 if c["date"] else 0
        glass.draw(p, glass.shape(s), QRectF(10, 8, w - 20, h - 16 - foot), self.bg, QRectF(0, 0, w, h).size())
        if c["date"]:
            f = QFont(c["font"]); f.setPixelSize(c["date_size"]); p.setFont(f)
            p.setPen(QColor(c["text_color"]))
            p.drawText(QRectF(0, h - foot - 4, w, foot), Qt.AlignCenter, now.strftime("%A, %d %B"))

    def dial(self, p, mid, R, now):
        col = QColor(self.cfg["text_color"])
        def hand(turn, length, width, color=col):
            a = turn * math.tau
            p.setPen(QPen(color, width, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(mid, mid + QPointF(math.sin(a), -math.cos(a)) * (R * length))
        for i in range(12):
            a = i / 12 * math.tau
            v = QPointF(math.sin(a), -math.cos(a))
            p.setPen(QPen(col, 2))
            p.drawLine(mid + v * R * .88, mid + v * R)
        sec = now.second + (now.microsecond / 1e6 if self.cfg["animations"] else 0)
        minute = now.minute + sec / 60
        hand((now.hour % 12 + minute / 60) / 12, .52, 5)
        hand(minute / 60, .76, 3)
        if self.cfg["seconds"]: hand(sec / 60, .84, 1.2, QColor("#ff6b6b"))

    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            self.menu.popup(e.globalPosition().toPoint())
        elif not self.cfg["locked"]:
            self.drag = e.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, e):
        if self.drag is not None:
            self.move(e.globalPosition().toPoint() - self.drag)

    def mouseReleaseEvent(self, _):
        if self.drag is not None:
            self.drag = None
            self.cfg["x"], self.cfg["y"] = self.x(), self.y()
            self.moved()
