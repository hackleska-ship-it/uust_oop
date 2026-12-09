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
        # У каждой фигуры свой предел. Group при этом остаётся одной фигурой.
        for shape in self.selected():
            b = shape.bounds
            shift_x = max(3 - b.x, min(dx, width - 3 - b.right))
            shift_y = max(3 - b.y, min(dy, height - 3 - b.bottom))
            shape.transform(0, 0, 1, shift_x, shift_y)

    def scale_selected(self, factor, width, height):
        if factor <= 0:
            return False
        changed = False
        for shape in self.selected():
            b = shape.bounds
            if factor > 1:
                # Последний шаг доводит фигуру точно до края, не за него.
                scale = min(factor, (width - 3 - b.x) / b.width,
                            (height - 3 - b.y) / b.height)
                if scale <= 1:
                    continue
            else:
                scale = max(factor, min(1, 10 / shape.minimum_size()))
                if scale >= 1:
                    continue
            target = Bounds(b.x, b.y, b.width * scale, b.height * scale)
            if target.inside(width, height):
                # Масштабируем относительно собственного угла, не всей выборки.
                shape.transform(b.x, b.y, scale)
                changed = True
        return changed

    def color_selected(self, color):
        for shape in self.selected():
            shape.set_color(color)

    def fit(self, width, height):
        for shape in self:
            shape.fit(width, height)
