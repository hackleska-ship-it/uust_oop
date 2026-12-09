import json
import os
import tempfile
from pathlib import Path
from lab_4.shape_storage import ShapeStorage
from .shapes import Group


class ProjectStorage(ShapeStorage):
    def group_selected(self):
        selected = self.selected()
        if len(selected) < 2:
            return False
        group = Group(selected)
        # Замена на месте первого выделенного элемента сохраняет порядок слоёв.
        objects, inserted = [], False
        for obj in self:
            if obj in selected:
                if not inserted:
                    objects.append(group)
                    inserted = True
            else:
                objects.append(obj)
        group.set_selected(True)
        self.replace(objects)
        return True

    def ungroup_selected(self):
        objects = []
        for obj in self:
            if obj.is_selected() and isinstance(obj, Group):
                for child in obj.children:
                    child.set_selected(True)
                    objects.append(child)
            else:
                objects.append(obj)
        self.replace(objects)

    def project_data(self):
        return {"format": "uust-vector", "version": 1, "count": len(self),
                "objects": [obj.save() for obj in self]}

    def save(self, path):
        path = Path(path)
        data = self.project_data()
        # Сначала временный файл: при ошибке старый проект остаётся целым.
        fd, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
                stream.write("\n")
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def load(self, path, factory, width, height):
        with open(path, encoding="utf-8") as stream:
            data = json.load(stream)
        if (not isinstance(data, dict) or data.get("format") != "uust-vector"
                or type(data.get("version")) is not int or data["version"] != 1
                or not isinstance(data.get("objects"), list)
                or type(data.get("count")) is not int
                or data["count"] != len(data["objects"])):
            raise ValueError("Неверный формат или версия проекта")
        # Проверяем всё до замены текущего контейнера (атомарная загрузка).
        objects = [factory.create(record) for record in data["objects"]]
        for obj in objects:
            obj.fit(width, height)
        self.replace(objects)
