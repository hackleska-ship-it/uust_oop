"""Фабрика регистрирует типы. Контейнер не знает классы конкретных фигур."""
from lab_4.shapes import SHAPE_TYPES
from .shapes import Group


class ShapeFactory:
    def __init__(self):
        self._creators = {}

    def register(self, kind, creator):
        self._creators[kind] = creator

    def create(self, data):
        if not isinstance(data, dict):
            raise ValueError("Описание объекта должно быть словарём")
        creator = self._creators.get(data.get("type"))
        if creator is None:
            raise ValueError("Неизвестный тип фигуры")
        obj = creator()
        obj.load(data, self)
        return obj


def default_factory():
    factory = ShapeFactory()
    for cls in SHAPE_TYPES:
        factory.register(cls.kind, cls)
    # Пустой Composite нужен только фабрике до вызова load().
    factory.register(Group.kind, lambda: object.__new__(Group))
    return factory
