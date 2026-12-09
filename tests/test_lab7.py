import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from lab_4.shapes import Circle, Rectangle, Triangle
from lab_6.factory import default_factory
from lab_6.shapes import Group
from lab_7.main import TreeEditor
from lab_7.model import Arrow, Scene


class MovementTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene()
        self.a, self.b, self.c = (cls(x=x) for cls, x in zip((Circle, Rectangle, Triangle), (40, 180, 320)))
        self.scene.replace([self.a, self.b, self.c])
        self.scene.connect_shapes(self.a, self.b)
        self.scene.connect_shapes(self.b, self.c)

    def test_chain_then_cycle_with_multiple_start_points(self):
        self.scene.set_selection([self.a])
        self.scene.move_selected(10, 0, 800, 600)
        self.assertEqual([o.bounds.x for o in self.scene], [50, 190, 330])
        self.scene.connect_shapes(self.c, self.a)
        self.scene.set_selection([self.a, self.b])
        self.scene.move_selected(10, 0, 800, 600)
        self.assertEqual([o.bounds.x for o in self.scene], [60, 200, 340])
        self.scene.move_selected(1000, 0, 800, 600)
        self.assertAlmostEqual(self.c.bounds.right, 797)

    def test_unlinked_selection_at_edge(self):
        self.scene.set_arrows([])
        self.scene.set_selection([self.a, self.c])
        width = self.c.bounds.right + 3
        self.scene.move_selected(10, 0, width, 600)
        self.assertEqual((self.a.bounds.x, self.c.bounds.x), (50, 320))
        before = self.a.bounds.width, self.c.bounds.width
        self.scene.scale_selected(1.1, width, 600)
        self.assertAlmostEqual(self.a.bounds.width, before[0] * 1.1)
        self.assertEqual(self.c.bounds.width, before[1])

    def test_group_source_and_target_after_ungroup(self):
        self.scene.set_arrows([])
        self.scene.set_selection([self.a, self.b])
        self.scene.group_selected()
        group = self.scene.selected()[0]
        self.scene.connect_shapes(group, self.c)
        self.scene.connect_shapes(self.c, group)
        self.scene.ungroup_selected()
        self.assertEqual(set(self.scene.arrows), {Arrow(self.a,self.c),Arrow(self.b,self.c),
                                                  Arrow(self.c,self.a),Arrow(self.c,self.b)})
        self.scene.set_selection([self.c])
        self.scene.move_selected(5, 0, 900, 600)
        self.assertEqual([o.bounds.x for o in self.scene], [45,185,325])
        self.scene.remove_selected()
        self.assertEqual(self.scene.arrows, [])

    def test_nested_link_roundtrip_and_bad_file(self):
        self.scene.replace([Group([Group([self.a,self.b]), self.c])])
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/"project.json"
            self.scene.save(p)
            expected = json.loads(p.read_text())
            restored = Scene()
            restored.load(p,default_factory(),900,600)
            self.assertEqual(json.loads(json.dumps(restored.project_data())),expected)
            bad = dict(expected, arrows=[[[0], [99]]])
            p.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                restored.load(p,default_factory(),900,600)
            self.assertEqual(json.loads(json.dumps(restored.project_data())),expected)


class WidgetTests(unittest.TestCase):
    def test_canvas_tree_and_link_actions(self):
        app = QApplication.instance() or QApplication([])
        w = TreeEditor()
        w.show()
        a,b = Circle(x=40), Rectangle(x=210)
        w.storage.replace([a,b])
        app.processEvents()
        QTest.mouseClick(w.area, Qt.LeftButton, pos=QPoint(75,75))
        self.assertEqual(w.tree.selectedItems(), [w.items[a]])
        w.actions["arrow"].trigger()
        QTest.mouseClick(w.tree.viewport(), Qt.LeftButton, pos=w.tree.visualItemRect(w.items[b]).center())
        self.assertEqual(w.storage.selected(), [b])
        w.actions["arrow"].trigger()
        self.assertEqual(w.storage.arrows, [Arrow(a,b)])
        w.tree.setCurrentItem(w.items[Arrow(a,b)])
        w.delete_selected()
        self.assertFalse(w.storage.arrows)
        self.assertEqual(len(w.storage),2)
        w.close()
