"""Геометрия без зависимости от Qt. Координаты описывают рамку фигуры."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
import math
import re


@dataclass(frozen=True)
class Bounds:
    x: float
    y: float
    width: float
    height: float

    @property
    def right(self):
        return self.x + self.width

    @property
    def bottom(self):
        return self.y + self.height

    def inside(self, width, height):
        # Три пикселя оставлены для толщины контура и рамки выделения.
        return (self.x >= 3 - 1e-8 and self.y >= 3 - 1e-8
                and self.right <= width - 3 + 1e-8
                and self.bottom <= height - 3 + 1e-8)

    @classmethod
    def union(cls, items):
        boxes = [item.bounds for item in items]
        x, y = min(b.x for b in boxes), min(b.y for b in boxes)
        return cls(x, y, max(b.right for b in boxes) - x,
                   max(b.bottom for b in boxes) - y)


class Shape(ABC):
    """Общий интерфейс фигуры: геометрия, выделение и преобразования."""
    kind = "shape"
    title = "Фигура"

    def __init__(self, x=40, y=40, width=80, height=60, color="#4a90d9"):
        values = (x, y, width, height)
        if any(isinstance(v, bool) or not isinstance(v, (int, float))
               or not math.isfinite(v) for v in values):
            raise ValueError("Координаты и размеры должны быть конечными числами")
        if width < 1 or height < 1:
            raise ValueError("Размеры должны быть положительными")
        if any(abs(v) > 1_000_000 for v in values):
            raise ValueError("Координаты и размеры слишком велики")
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Цвет должен иметь вид #RRGGBB")
        self._bounds = Bounds(*map(float, values))
        self.color = color
        self._selected = False

    @property
    def bounds(self):
        return self._bounds

    def set_selected(self, selected):
        self._selected = bool(selected)

    def is_selected(self):
        return self._selected

    def set_color(self, color):
        self.color = color

    def transform(self, origin_x, origin_y, scale, dx=0, dy=0):
        b = self.bounds
        self._bounds = Bounds(origin_x + (b.x - origin_x) * scale + dx,
                              origin_y + (b.y - origin_y) * scale + dy,
                              b.width * scale, b.height * scale)

    def minimum_size(self):
        return min(self.bounds.width, self.bounds.height)

    def fit(self, width, height):
        b = self.bounds
        scale = min(1, (width - 6) / b.width, (height - 6) / b.height)
        self.transform(b.x, b.y, scale)
        b = self.bounds
        self.transform(b.x, b.y, 1,
                       max(3, min(b.x, width - 3 - b.width)) - b.x,
                       max(3, min(b.y, height - 3 - b.height)) - b.y)

    @abstractmethod
    def contains_point(self, x, y):
        pass

    def paint(self, renderer):
        renderer.primitive(self)

    def save(self):
        b = self.bounds
        return {"type": self.kind, "x": b.x, "y": b.y,
                "width": b.width, "height": b.height, "color": self.color}

    def load(self, data, factory=None):
        # Инициализация проверяет данные до замены состояния фигуры.
        self.__init__(data["x"], data["y"], data["width"],
                      data["height"], data["color"])


class Rectangle(Shape):
    kind, title = "rectangle", "Прямоугольник"

    def contains_point(self, x, y):
        b = self.bounds
        return b.x <= x <= b.right and b.y <= y <= b.bottom


class Square(Rectangle):
    kind, title = "square", "Квадрат"

    def __init__(self, x=40, y=40, width=70, height=70, color="#63b98b"):
        if abs(width - height) > 1e-6:
            raise ValueError("Ширина и высота квадрата должны совпадать")
        super().__init__(x, y, width, height, color)


class Ellipse(Shape):
    kind, title = "ellipse", "Эллипс"

    def contains_point(self, x, y):
        b = self.bounds
        return ((x - b.x - b.width / 2) / (b.width / 2)) ** 2 + (
            (y - b.y - b.height / 2) / (b.height / 2)) ** 2 <= 1


class Circle(Ellipse):
    kind, title = "circle", "Круг"

    def __init__(self, x=40, y=40, width=70, height=70, color="#e7a14b"):
        if abs(width - height) > 1e-6:
            raise ValueError("Диаметры круга должны совпадать")
        super().__init__(x, y, width, height, color)


class Triangle(Shape):
    kind, title = "triangle", "Треугольник"

    def contains_point(self, x, y):
        b = self.bounds
        if not (b.y <= y <= b.bottom):
            return False
        half = b.width / 2 * (y - b.y) / b.height
        return abs(x - b.x - b.width / 2) <= half


class Segment(Shape):
    kind, title = "segment", "Отрезок"

    def contains_point(self, x, y):
        b = self.bounds
        t = max(0, min(1, ((x - b.x) * b.width + (y - b.y) * b.height)
                       / (b.width ** 2 + b.height ** 2)))
        return math.hypot(x - b.x - t * b.width, y - b.y - t * b.height) <= 5


SHAPE_TYPES = (Circle, Square, Ellipse, Rectangle, Triangle, Segment)
