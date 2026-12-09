import json
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QColorDialog, QFileDialog, QMessageBox
from PySide6.QtGui import QColor
from lab_4.main import EditorWindow
from lab_4.shapes import SHAPE_TYPES, Circle, Rectangle, Square
from lab_4.shape_storage import ShapeStorage
from lab_6.main import GroupEditorWindow
from lab_6.factory import default_factory
from lab_6.shape_storage import ProjectStorage
from lab_6.shapes import Group


class GeometryTests(unittest.TestCase):
    def test_shapes_and_hit_testing(self):
        for cls in SHAPE_TYPES:
            shape = cls()
            b = shape.bounds
            self.assertTrue(shape.contains_point(b.x + b.width/2, b.y + b.height/2))
            self.assertFalse(shape.contains_point(-100, -100))

    def test_movement_and_scale_at_all_edges(self):
        storage = ShapeStorage()
        for cls in SHAPE_TYPES:
            shape = cls()
            shape.set_selected(True)
            storage.add(shape)
        for dx, dy in ((-1000, -1000), (1000, 0), (0, 1000), (-1000, 0), (0, -1000)):
            storage.move_selected(dx, dy, 500, 400)
            self.assertTrue(all(s.bounds.inside(500, 400) for s in storage))
        storage.scale_selected(100, 500, 400)
        self.assertTrue(all(s.bounds.inside(500, 400) for s in storage))
        storage.scale_selected(0.01, 500, 400)
        self.assertTrue(all(s.minimum_size() >= 10 - 1e-8 for s in storage))

    def test_selected_objects_stop_independently_at_each_edge(self):
        cases = ((417, 100, 20, 0, "x", 417, 120),
                 (3, 100, -20, 0, "x", 3, 80),
                 (100, 337, 0, 20, "y", 337, 120),
                 (100, 3, 0, -20, "y", 3, 80))
        for x, y, dx, dy, axis, stopped, moving in cases:
            with self.subTest(edge=(dx, dy)):
                storage = ShapeStorage()
                edge = Rectangle(x=x, y=y)
                free = Rectangle(x=100, y=100)
                untouched = Rectangle(x=250, y=200)
                for obj in (edge, free, untouched):
                    storage.add(obj)
                edge.set_selected(True); free.set_selected(True)
                storage.move_selected(dx, dy, 500, 400)
                self.assertEqual(getattr(edge.bounds, axis), stopped)
                self.assertEqual(getattr(free.bounds, axis), moving)
                self.assertEqual((untouched.bounds.x, untouched.bounds.y), (250, 200))
                # Свободная фигура продолжает движение до собственной границы.
                storage.move_selected(dx * 100, dy * 100, 500, 400)
                self.assertEqual(getattr(free.bounds, axis), stopped)
                self.assertTrue(all(s.bounds.inside(500, 400) for s in storage))

    def test_partial_step_does_not_limit_other_objects(self):
        storage = ShapeStorage()
        edge = Rectangle(x=410, y=330)
        free = Rectangle(x=100, y=100)
        for obj in (edge, free):
            obj.set_selected(True); storage.add(obj)
        storage.move_selected(20, 20, 500, 400)
        self.assertEqual((edge.bounds.x, edge.bounds.y), (417, 337))
        self.assertEqual((free.bounds.x, free.bounds.y), (120, 120))
        storage.move_selected(-20, -20, 500, 400)
        self.assertEqual((edge.bounds.x, edge.bounds.y), (397, 317))

    def test_scaling_stops_at_own_edge_and_keeps_other_objects_growing(self):
        for x, y, expected_width, expected_height in ((413, 40, 84, 63),
                                                     (40, 334, 84, 63)):
            with self.subTest(position=(x, y)):
                storage = ShapeStorage()
                edge = Rectangle(x=x, y=y)
                free = Rectangle(x=40, y=150)
                for obj in (edge, free):
                    obj.set_selected(True); storage.add(obj)
                self.assertTrue(storage.scale_selected(1.1, 500, 400))
                self.assertAlmostEqual(edge.bounds.width, expected_width)
                self.assertAlmostEqual(edge.bounds.height, expected_height)
                stopped = edge.bounds
                self.assertTrue(storage.scale_selected(1.1, 500, 400))
                self.assertEqual(edge.bounds, stopped)
                self.assertAlmostEqual(free.bounds.width, 80 * 1.1 ** 2)
                self.assertEqual((free.bounds.x, free.bounds.y), (40, 150))
                self.assertTrue(all(s.bounds.inside(500, 400) for s in storage))

    def test_minimum_size_does_not_stop_shrinking_other_objects(self):
        storage = ShapeStorage()
        small = Square(x=20, y=20, width=10, height=10)
        large = Circle(x=100, y=100, width=100, height=100)
        for obj in (small, large):
            obj.set_selected(True); storage.add(obj)
        self.assertTrue(storage.scale_selected(0.9, 500, 400))
        self.assertEqual(small.bounds.width, 10)
        self.assertEqual(large.bounds.width, 90)
        self.assertTrue(storage.scale_selected(0.01, 500, 400))
        self.assertEqual(large.bounds.width, 10)
        self.assertFalse(storage.scale_selected(0.9, 500, 400))

    def test_fit_preserves_circle_and_square(self):
        for cls in (Circle, Square):
            obj = cls(x=700, y=600, width=500, height=500)
            obj.fit(320, 240)
            self.assertTrue(obj.bounds.inside(320, 240))
            self.assertEqual(obj.bounds.width, obj.bounds.height)

    def test_layered_selection_and_delete(self):
        storage = ShapeStorage()
        storage.add(Circle()); storage.add(Square())
        storage.select_at(65, 65)
        self.assertTrue(list(storage)[1].is_selected())
        storage.select_at(65, 65, True)
        self.assertEqual(storage.selected_count(), 0)
        storage.select_all(); storage.remove_selected()
        self.assertEqual(len(storage), 0)


class ProjectTests(unittest.TestCase):
    def make_project(self):
        storage = ProjectStorage()
        for x in (20, 150):
            shape = Circle(x=x)
            shape.set_selected(True)
            storage.add(shape)
        storage.group_selected()
        storage.add(Rectangle(x=300))
        storage.select_all()
        storage.group_selected()
        return storage

    def test_nested_composite_and_ungroup(self):
        storage = self.make_project()
        group = next(iter(storage))
        self.assertIsInstance(group.children[0], Group)
        before = group.children[0].children[1].bounds.x - group.children[0].children[0].bounds.x
        storage.move_selected(1000, 1000, 600, 400)
        self.assertTrue(group.bounds.inside(600, 400))
        self.assertEqual(group.children[0].children[1].bounds.x
                         - group.children[0].children[0].bounds.x, before)
        storage.color_selected("#112233")
        self.assertEqual(group.children[0].children[0].color, "#112233")
        storage.ungroup_selected()
        self.assertEqual(len(storage), 2)
        storage.ungroup_selected()
        self.assertEqual(len(storage), 3)

    def test_save_roundtrip(self):
        storage = self.make_project()
        original = [o.save() for o in storage]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"Проект с пробелами.json"
            storage.save(path)
            storage.replace([])
            storage.load(path, default_factory(), 1000, 800)
        self.assertEqual([o.save() for o in storage], original)
        self.assertFalse(any(o.is_selected() for o in storage))

    def test_malformed_files_do_not_replace_project(self):
        storage = self.make_project()
        original = list(storage)
        bad_records = [
            {"type": "unknown"},
            {"type": "circle", "x": 1, "y": 2, "width": 30, "height": 40, "color": "#112233"},
            {"type": "rectangle", "x": float("nan"), "y": 2, "width": 30, "height": 40, "color": "#112233"},
            {"type": "group", "children": []},
            {"type": "square"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"bad.json"
            for record in bad_records:
                path.write_text(json.dumps({"format":"uust-vector", "version":1,
                                            "count":1, "objects":[record]}))
                with self.assertRaises((ValueError, KeyError)):
                    storage.load(path, default_factory(), 600, 400)
                self.assertEqual(list(storage), original)

    def test_factory_extension_without_storage_changes(self):
        class Custom(Rectangle):
            kind = "custom"
        factory = default_factory()
        factory.register("custom", Custom)
        self.assertIsInstance(factory.create(Custom().save()), Custom)


class WidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = GroupEditorWindow()
        self.window.show()
        self.app.processEvents()

    def tearDown(self):
        self.window.close()
        self.app.processEvents()

    def test_keyboard_create_select_move_resize_delete(self):
        area = self.window.area
        area.setFocus()
        for key in (Qt.Key_1, Qt.Key_2, Qt.Key_3, Qt.Key_4, Qt.Key_5, Qt.Key_6):
            QTest.keyClick(area, key)
        self.assertEqual(len(self.window.storage), 6)
        self.window.actions["all"].trigger()
        before = next(iter(self.window.storage)).bounds.x
        QTest.keyClick(area, Qt.Key_Right)
        self.assertEqual(next(iter(self.window.storage)).bounds.x, before+2)
        QTest.keyClick(area, Qt.Key_Plus)
        QTest.keyClick(area, Qt.Key_Escape)
        self.assertEqual(self.window.storage.selected_count(), 0)
        QTest.keyClick(area, Qt.Key_Tab)
        self.assertEqual(self.window.storage.selected_count(), 1)
        self.window.actions["all"].trigger()
        self.window.actions["delete"].trigger()
        self.assertEqual(len(self.window.storage), 0)

    def test_color_dialog_accept_and_cancel(self):
        self.window.add_shape(Circle)
        with patch.object(QColorDialog, "getColor", return_value=QColor("#123456")):
            self.window.choose_color()
        self.assertEqual(next(iter(self.window.storage)).color, "#123456")
        with patch.object(QColorDialog, "getColor", return_value=QColor()):
            self.window.choose_color()
        self.assertEqual(next(iter(self.window.storage)).color, "#123456")

    def test_gui_group_file_dialogs_and_resize(self):
        self.window.add_shape(Circle); self.window.add_shape(Square)
        self.window.select_all(); self.window.actions["group"].trigger()
        self.assertEqual(len(self.window.storage), 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp)/"scene.json")
            with patch.object(QFileDialog, "getSaveFileName", return_value=(path, "")):
                self.window.save_project()
            self.window.new_project()
            with patch.object(QFileDialog, "getOpenFileName", return_value=(path, "")):
                self.window.open_project()
            self.assertEqual(len(self.window.storage), 1)
            with patch.object(QFileDialog, "getOpenFileName", return_value=("", "")):
                self.window.open_project()
            self.assertEqual(len(self.window.storage), 1)
        self.window.resize(600, 400); self.app.processEvents()
        self.assertTrue(all(o.bounds.inside(self.window.area.width(), self.window.area.height())
                            for o in self.window.storage))


if __name__ == "__main__":
    unittest.main()
