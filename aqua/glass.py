"""Liquid-glass numerals: tall rounded tubes that refract what is behind them."""
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QColor, QLinearGradient, QPainterPath, QPainterPathStroker, QPen, QTransform

def digit(ch):
    p = QPainterPath()
    m, l = p.moveTo, p.lineTo
    if ch == "0":
        p.addRoundedRect(0, 0, 100, 260, 50, 50)
    elif ch == "1":
        m(10, 48); l(70, 0); l(70, 260)
    elif ch == "2":
        m(0, 52); p.cubicTo(0, -18, 100, -18, 100, 55); p.cubicTo(100, 110, 20, 180, 0, 260); l(100, 260)
    elif ch == "3":
        m(2, 40); p.cubicTo(20, -20, 100, -10, 100, 62); p.cubicTo(100, 105, 75, 124, 38, 124)
        p.cubicTo(80, 124, 100, 148, 100, 194); p.cubicTo(100, 272, 15, 283, 0, 218)
    elif ch == "4":
        m(78, 0); l(0, 188); l(108, 188); m(78, 90); l(78, 260)
    elif ch == "5":
        m(94, 0); l(12, 0); l(4, 122); p.cubicTo(30, 92, 100, 90, 100, 178)
        p.cubicTo(100, 275, 15, 280, 0, 220)
    elif ch in "69":
        p.addRoundedRect(0, 110, 100, 150, 50, 50)
        m(0, 185); l(0, 65); p.cubicTo(0, -15, 85, -20, 98, 40)
        if ch == "9":
            p = QTransform(-1, 0, 0, -1, 100, 260).map(p)
    elif ch == "7":
        m(0, 0); l(100, 0); l(34, 260)
    elif ch == "8":
        p.addRoundedRect(8, 0, 84, 118, 42, 42)
        p.addRoundedRect(0, 118, 100, 142, 50, 50)
    return p

def shape(text):
    skeleton, x = QPainterPath(), 0
    dots = []
    for ch in text:
        if ch == ":":
            dots += [QPointF(x + 5, 80), QPointF(x + 5, 190)]
            x += 55
        else:
            skeleton.addPath(digit(ch).translated(x, 0))
            x += 150
    s = QPainterPathStroker()
    s.setWidth(30); s.setCapStyle(Qt.RoundCap); s.setJoinStyle(Qt.RoundJoin)
    out = s.createStroke(skeleton).simplified()
    out.setFillRule(Qt.WindingFill)
    for d in dots:
        dot = QPainterPath(); dot.addEllipse(d, 18, 18)
        out = out.united(dot)
    return out

def draw(p, path, area, background, size):
    """background: pixmap of the screen behind the widget, or None."""
    b = path.boundingRect()
    k = min(area.width() / b.width(), area.height() / b.height())
    t = QTransform().translate(area.center().x(), area.center().y()).scale(k, k)
    path = t.translate(-b.center().x(), -b.center().y()).map(path)
    c = path.boundingRect().center()
    edge = QPainterPathStroker(); edge.setWidth(14 * k)
    rim = edge.createStroke(path).intersected(path)
    if background:
        # centre magnifies a little, the rim bends more, like a thick lens
        for clip, zoom in ((path, 1.12), (rim, 1.4)):
            p.save(); p.setClipPath(clip)
            w, h = size.width() * zoom, size.height() * zoom
            p.drawPixmap(QRectF(c.x() * (1 - zoom), c.y() * (1 - zoom), w, h), background,
                         QRectF(background.rect()))
            p.restore()
    def grad(*stops):
        g = QLinearGradient(path.boundingRect().topLeft(), path.boundingRect().bottomRight())
        for pos, alpha in stops:
            g.setColorAt(pos, QColor(255, 255, 255, alpha))
        return g
    p.fillPath(path, grad((0, 75), (.5, 22), (1, 55)))
    p.save(); p.setClipPath(path)
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(0, 0, 0, 55), 9 * k)); p.drawPath(path.translated(-3 * k, -4 * k))
    p.setPen(QPen(grad((0, 190), (.4, 20), (1, 130)), 6 * k)); p.drawPath(path.translated(2 * k, 3 * k))
    p.restore()
    p.setPen(QPen(grad((0, 240), (.5, 70), (1, 210)), 1.3)); p.drawPath(path)
