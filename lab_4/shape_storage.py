"""Развитие CircleStorage из ЛР3: тот же интерфейс, произвольные фигуры."""
from .shapes import Bounds


class ShapeStorage:
    def __init__(self):
        self.__objects = []

    def add(self, shape):
        self.__objects.append(shape)

    def __iter__(self):
        return iter(self.__objects)

    def __len__(self):
        return len(self.__objects)

    def count(self):
        return len(self)

    def selected(self):
        return [shape for shape in self if shape.is_selected()]

    def selected_count(self):
        return len(self.selected())

    def clear_selection(self):
        for shape in self:
            shape.set_selected(False)

    def select_all(self):
        for shape in self:
            shape.set_selected(True)

    def remove_selected(self):
        self.__objects = [s for s in self if not s.is_selected()]

    def replace(self, objects):
        self.__objects = list(objects)

    def hit_test(self, x, y):
        return [s for s in reversed(self.__objects) if s.contains_point(x, y)]

    def select_at(self, x, y, additive=False):
        hits = self.hit_test(x, y)
        if not additive:
            self.clear_selection()
        if hits:
            hits[0].set_selected(not hits[0].is_selected() if additive else True)

    def move_selected(self, dx, dy, width, height):
        objects = self.selected()
        if not objects:
            return
        b = Bounds.union(objects)
        dx = max(3 - b.x, min(dx, width - 3 - b.right))
        dy = max(3 - b.y, min(dy, height - 3 - b.bottom))
        for shape in objects:
            shape.transform(0, 0, 1, dx, dy)

    def scale_selected(self, factor, width, height):
        objects = self.selected()
        if not objects:
            return False
        b = Bounds.union(objects)
        target = Bounds(b.x, b.y, b.width * factor, b.height * factor)
        if (not target.inside(width, height)
                or min(s.minimum_size() for s in objects) * factor < 10):
            return False
        for shape in objects:
            shape.transform(b.x, b.y, factor)
        return True

    def color_selected(self, color):
        for shape in self.selected():
            shape.set_color(color)

    def fit(self, width, height):
        for shape in self:
            shape.fit(width, height)
