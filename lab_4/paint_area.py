"""Представление Qt: рисование и передача команд модели контейнера."""
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget


class QtRenderer:
    def __init__(self, painter):
        self.painter = painter

    def primitive(self, shape):
        p, b = self.painter, shape.bounds
        p.setPen(QPen(QColor(shape.color).darker(150), 2))
        p.setBrush(QColor(shape.color))
        rect = QRectF(b.x, b.y, b.width, b.height)
        if shape.kind in ("circle", "ellipse"):
            p.drawEllipse(rect)
        elif shape.kind == "triangle":
            p.drawPolygon(QPolygonF([QPointF(b.x + b.width / 2, b.y),
                                    QPointF(b.right, b.bottom), QPointF(b.x, b.bottom)]))
        elif shape.kind == "segment":
            p.drawLine(QPointF(b.x, b.y), QPointF(b.right, b.bottom))
        else:
            p.drawRect(rect)


class PaintArea(QWidget):
    changed = Signal()

    def __init__(self, storage, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumSize(320, 240)
        self._drag = None

    def refresh(self):
        self.update()
        self.changed.emit()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("white"))
        renderer = QtRenderer(p)
        for shape in self.storage:
            shape.paint(renderer)
            if shape.is_selected():
                b = shape.bounds
                p.setPen(QPen(QColor("#1263be"), 1, Qt.DashLine))
                p.setBrush(Qt.NoBrush)
                p.drawRect(QRectF(b.x - 2, b.y - 2, b.width + 4, b.height + 4))
        p.end()

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        self.setFocus()
        x, y = event.position().x(), event.position().y()
        additive = bool(event.modifiers() & (Qt.ControlModifier | Qt.MetaModifier))
        hits = self.storage.hit_test(x, y)
        if additive or not hits or not hits[0].is_selected():
            self.storage.select_at(x, y, additive)
        self._drag = event.position()
        self.refresh()

    def mouseMoveEvent(self, event):
        if self._drag is not None and event.buttons() & Qt.LeftButton:
            delta = event.position() - self._drag
            self.storage.move_selected(delta.x(), delta.y(), self.width(), self.height())
            self._drag = event.position()
            self.refresh()

    def mouseReleaseEvent(self, event):
        self._drag = None

    def keyPressEvent(self, event):
        key = event.key()
        step = 10 if event.modifiers() & Qt.ShiftModifier else 2
        shifts = {Qt.Key_Left: (-step, 0), Qt.Key_Right: (step, 0),
                  Qt.Key_Up: (0, -step), Qt.Key_Down: (0, step)}
        if key in shifts:
            self.storage.move_selected(*shifts[key], self.width(), self.height())
        elif key in (Qt.Key_Plus, Qt.Key_Equal, Qt.Key_Minus):
            self.storage.scale_selected(0.9 if key == Qt.Key_Minus else 1.1,
                                        self.width(), self.height())
        elif key == Qt.Key_Escape:
            self.storage.clear_selection()
        elif key in (Qt.Key_Tab, Qt.Key_Backtab):
            self.cycle(-1 if key == Qt.Key_Backtab else 1)
        else:
            return super().keyPressEvent(event)
        self.refresh()
        event.accept()

    def focusNextPrevChild(self, next):
        # Tab в рабочей области перебирает фигуры, а не кнопки панели.
        self.cycle(1 if next else -1)
        self.refresh()
        return True

    def cycle(self, direction):
        objects = list(self.storage)
        if not objects:
            return
        indices = [i for i, s in enumerate(objects) if s.is_selected()]
        index = ((indices[-1] if indices else -1) + direction) % len(objects)
        self.storage.clear_selection()
        objects[index].set_selected(True)

    def resizeEvent(self, event):
        self.storage.fit(self.width(), self.height())
        self.refresh()
        super().resizeEvent(event)
