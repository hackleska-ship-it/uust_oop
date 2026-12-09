"""Модель сцены и подписки на движение. Координаты меняются только в модели."""
import json
from collections import defaultdict, deque
from dataclasses import dataclass

from PySide6.QtCore import QObject, Signal
from lab_4.shapes import Bounds
from lab_6.shape_storage import ProjectStorage
from lab_6.shapes import Group


def walk(objects, prefix=()):
    for index, obj in enumerate(objects):
        path = prefix + (index,)
        yield path, obj
        if isinstance(obj, Group):
            yield from walk(obj.children, path)


@dataclass(frozen=True)
class Arrow:
    source: object
    target: object

    def on_move(self, notify):
        # Получатель уведомления передаёт движение конечной фигуре.
        notify(self.target)


class Events(QObject):
    changed = Signal()


class Scene(ProjectStorage):
    def __init__(self):
        super().__init__()
        self.events = Events()
        self.set_arrows([])

    def set_arrows(self, arrows):
        self.arrows = list(arrows)
        self.subscribers = defaultdict(list)
        for arrow in self.arrows:
            self.subscribers[arrow.source].append(arrow.on_move)

    def add(self, shape):
        super().add(shape)
        self.events.changed.emit()

    def replace(self, objects):
        super().replace(objects)
        live = {obj for _, obj in walk(self)}
        self.set_arrows(a for a in self.arrows if a.source in live and a.target in live)
        self.events.changed.emit()

    def remove_selected(self):
        self.replace([obj for obj in self if not obj.is_selected()])

    def set_selection(self, objects):
        for obj in self:
            obj.set_selected(obj in objects)
        self.events.changed.emit()

    def connect_shapes(self, source, target):
        edge = Arrow(source, target)
        if source is target or edge in self.arrows:
            return False
        self.set_arrows([*self.arrows, edge])
        self.events.changed.emit()
        return True

    def ungroup_selected(self):
        # Стрелка к распущенной группе переходит к каждому её участнику.
        parts = {g: g.children for g in self.selected() if isinstance(g, Group)}
        edges = (Arrow(s, t) for a in self.arrows for s in parts.get(a.source, (a.source,))
                 for t in parts.get(a.target, (a.target,)) if s is not t)
        self.set_arrows(dict.fromkeys(edges))
        super().ungroup_selected()

    def move_selected(self, dx, dy, width, height):
        roots = list(self)
        owners = {obj: roots[path[0]] for path, obj in walk(roots)}
        components = []

        # Движение передаётся только по исходящим стрелкам выбранной фигуры.
        # Пересечение цепочек означает, что у них есть общий получатель.
        for start in self.selected():
            pending = deque([start])
            reached = set()

            def notify(obj):
                pending.append(owners[obj])

            while pending:
                root = pending.popleft()
                if root in reached:
                    continue
                reached.add(root)
                for _, member in walk([root]):
                    for observer in self.subscribers.get(member, ()):
                        observer(notify)

            independent = []
            for component in components:
                if reached.isdisjoint(component):
                    independent.append(component)
                else:
                    reached.update(component)
            components = independent + [reached]

        for component in components:
            box = Bounds.union(component)
            shift_x = max(3 - box.x, min(dx, width - 3 - box.right))
            shift_y = max(3 - box.y, min(dy, height - 3 - box.bottom))
            for obj in component:
                obj.transform(0, 0, 1, shift_x, shift_y)
        if components:
            self.events.changed.emit()

    def project_data(self):
        data = super().project_data()
        paths = {obj: path for path, obj in walk(self)}
        data.update(version=2, arrows=[[paths[a.source], paths[a.target]] for a in self.arrows])
        return data

    def load(self, path, factory, width, height):
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        if (not isinstance(data, dict) or data.get("format") != "uust-vector"
                or type(data.get("version")) is not int or data["version"] not in (1, 2)
                or not isinstance(data.get("objects"), list) or type(data.get("count")) is not int
                or data["count"] != len(data["objects"])):
            raise ValueError("Неверный формат проекта")
        objects = [factory.create(record) for record in data["objects"]]
        nodes = dict(walk(objects))
        arrows = []
        records = data["arrows"] if data["version"] == 2 else []
        if not isinstance(records, list):
            raise ValueError("Неверный список стрелок")
        for record in records:
            if not isinstance(record, list) or len(record) != 2:
                raise ValueError("У стрелки должны быть начало и конец")
            ends = []
            for address in record:
                if (not isinstance(address, list) or not all(type(i) is int for i in address)
                        or tuple(address) not in nodes):
                    raise ValueError("Не найден объект стрелки")
                ends.append(nodes[tuple(address)])
            edge = Arrow(*ends)
            if edge.source is edge.target or edge in arrows:
                raise ValueError("Некорректная или повторная стрелка")
            arrows.append(edge)
        for obj in objects:
            obj.fit(width, height)
        # Текущий проект заменяется только после полной проверки нового.
        self.set_arrows(arrows)
        self.replace(objects)
