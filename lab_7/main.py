import math
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import QPointF, QSignalBlocker, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPainterPathStroker, QPen, QPolygonF
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QDockWidget,
                               QTreeWidget, QTreeWidgetItem)
from lab_4.paint_area import PaintArea
from lab_6.main import GroupEditorWindow
from lab_7.model import Arrow, Scene, walk


def arrow_curve(edge):
    def center(shape):
        b = shape.bounds
        return QPointF(b.x + b.width / 2, b.y + b.height / 2)

    a, b = center(edge.source), center(edge.target)
    delta = b - a
    length = math.hypot(delta.x(), delta.y())
    path = QPainterPath(a)
    if length < 1:
        path.cubicTo(a + QPointF(42, -45), b + QPointF(52, 35), b)
    else:
        normal = QPointF(-delta.y(), delta.x()) / length
        path.quadTo((a + b) / 2 + normal * min(26, length / 3), b)
    return path


class LinkArea(PaintArea):
    selected_arrow = None

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        for edge in self.storage.arrows:
            curve = arrow_curve(edge)
            color = QColor("#b83d25" if edge == self.selected_arrow else "#263f64")
            p.setPen(QPen(color, 2))
            p.setBrush(Qt.NoBrush)
            p.drawPath(curve)
            tip = curve.pointAtPercent(.78)
            direction = tip - curve.pointAtPercent(.74)
            direction /= max(.01, math.hypot(direction.x(), direction.y()))
            side = QPointF(-direction.y(), direction.x())
            p.setBrush(color)
            p.drawPolygon(QPolygonF([tip, tip - direction*11 + side*5, tip - direction*11 - side*5]))
        p.end()

    def mousePressEvent(self, event):
        self.selected_arrow = None
        if event.button() == Qt.LeftButton and not self.storage.hit_test(event.position().x(), event.position().y()):
            stroke = QPainterPathStroker()
            stroke.setWidth(12)
            for arrow in reversed(self.storage.arrows):
                if stroke.createStroke(arrow_curve(arrow)).contains(event.position()):
                    self.selected_arrow = arrow
                    self.storage.set_selection([])
                    self.setFocus()
                    self.refresh()
                    return
        super().mousePressEvent(event)


class TreeEditor(GroupEditorWindow):
    def __init__(self):
        super().__init__(Scene(), LinkArea)
        self.setWindowTitle("ЛР 7 — Дерево объектов и подписка — Баширов Максим")
        self.project_dir = Path(__file__).resolve().parent / "examples"
        self.resize(1160, 710)
        self.source = None
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("Объекты и стрелки")
        self.tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
        dock = QDockWidget("Дерево проекта", self)
        dock.setWidget(self.tree)
        self.addDockWidget(Qt.LeftDockWidgetArea, dock)
        self.structure = None
        self.items = {}
        self.toolbar.addAction(self.action("arrow", "Начать стрелку", "", self.link))
        self.tree.itemSelectionChanged.connect(self.from_tree)
        # Дерево подписывается на контейнер. Полотно сообщает и о действиях из ЛР4.
        self.storage.events.changed.connect(self.sync_tree)
        self.area.changed.connect(self.storage.events.changed.emit)
        self.sync_tree()

    def sync_tree(self):
        nodes = list(walk(self.storage))
        roots = list(self.storage)
        owners = {obj: roots[path[0]] for path, obj in nodes}
        self.owners = owners
        if self.source not in owners:
            self.source = None
            self.actions["arrow"].setText("Начать стрелку")
        if self.area.selected_arrow not in self.storage.arrows or self.storage.selected():
            self.area.selected_arrow = None
        signature = (nodes, tuple(self.storage.arrows))
        # Пока обновляем дерево из модели, обратный сигнал выделения блокируется.
        with QSignalBlocker(self.tree):
            if signature != self.structure:
                self.structure = signature
                self.tree.clear()
                self.items.clear()
                parents = {(): self.tree.invisibleRootItem()}
                names = {}
                for path, obj in nodes:
                    name = ".".join(str(i + 1) for i in path)
                    names[obj] = name
                    item = QTreeWidgetItem(parents[path[:-1]], [f"{name}  {obj.title}"])
                    parents[path] = item
                    self.items[obj] = item
                for edge in self.storage.arrows:
                    self.items[edge] = QTreeWidgetItem(parents[()], [f"Стрелка {names[edge.source]} → {names[edge.target]}"])
                self.tree.expandAll()
            for obj, item in self.items.items():
                selected = obj == self.area.selected_arrow if isinstance(obj, Arrow) else owners[obj].is_selected()
                item.setSelected(selected)
        self.area.update()

    def from_tree(self):
        # Вложенная фигура принадлежит своей группе, поэтому выделяется группа целиком.
        chosen = [o for o, item in self.items.items() if item.isSelected()]
        shapes = {self.owners[o] for o in chosen if o in self.owners}
        self.area.selected_arrow = next((o for o in chosen if isinstance(o, Arrow)), None) if not shapes else None
        self.storage.set_selection(shapes)
        self.area.refresh()

    def link(self):
        selected = self.storage.selected()
        if len(selected) != 1:
            self.statusBar().showMessage("Выберите одну фигуру или группу", 3500)
            return
        if self.source is None:
            self.source = selected[0]
            self.actions["arrow"].setText("Завершить стрелку")
            self.statusBar().showMessage("Выберите получателя и нажмите «Завершить стрелку»")
        elif self.storage.connect_shapes(self.source, selected[0]):
            self.source = None
            self.actions["arrow"].setText("Начать стрелку")
            self.statusBar().showMessage("Стрелка создана", 3000)
        else:
            self.statusBar().showMessage("Выберите другой объект без такой связи", 3500)

    def delete_selected(self):
        edge = self.area.selected_arrow
        if edge:
            self.storage.set_arrows(a for a in self.storage.arrows if a != edge)
            self.area.selected_arrow = None
            self.area.refresh()
        else:
            super().delete_selected()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = TreeEditor()
    window.show()
    sys.exit(app.exec())
