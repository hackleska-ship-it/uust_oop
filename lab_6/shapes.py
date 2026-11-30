from lab_4.shapes import Bounds, Shape


class Group(Shape):
    """Composite. Работа с детьми только через общий интерфейс Shape."""
    kind, title = "group", "Группа"

    def __init__(self, children):
        self._children = tuple(children)
        if len(self._children) < 2:
            raise ValueError("В группе должно быть не меньше двух объектов")
        self._selected = False
        for child in self._children:
            child.set_selected(False)

    @property
    def children(self):
        return self._children

    @property
    def bounds(self):
        return Bounds.union(self._children)

    def contains_point(self, x, y):
        return any(child.contains_point(x, y) for child in self._children)

    def transform(self, origin_x, origin_y, scale, dx=0, dy=0):
        for child in self._children:
            child.transform(origin_x, origin_y, scale, dx, dy)

    def minimum_size(self):
        return min(child.minimum_size() for child in self._children)

    def set_color(self, color):
        for child in self._children:
            child.set_color(color)

    def paint(self, renderer):
        for child in self._children:
            child.paint(renderer)

    def save(self):
        return {"type": self.kind, "children": [c.save() for c in self._children]}

    def load(self, data, factory=None):
        self.__init__([factory.create(child) for child in data["children"]])
