"""Откройте этот файл в редакторе и запустите обычной командой Run/F9."""
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QApplication, QColorDialog, QLabel, QMainWindow, QToolBar
from lab_4.paint_area import PaintArea
from lab_4.shape_storage import ShapeStorage
from lab_4.shapes import SHAPE_TYPES


class EditorWindow(QMainWindow):
    def __init__(self, storage=None, number=4, area_class=PaintArea):
        super().__init__()
        self.storage = storage if storage is not None else ShapeStorage()
        self.setWindowTitle(f"ЛР {number} — Визуальный редактор — Баширов Максим")
        self.resize(1020, 700)
        self.area = area_class(self.storage)
        self.setCentralWidget(self.area)
        self.actions = {}
        self.toolbar = QToolBar("Фигуры и действия", self)
        self.toolbar.setMovable(False)
        self.addToolBar(self.toolbar)
        menu = self.menuBar().addMenu("Фигуры")
        for i, cls in enumerate(SHAPE_TYPES, 1):
            action = self.action(cls.kind, cls.title, f"{i}",
                                 lambda checked=False, kind=cls: self.add_shape(kind))
            menu.addAction(action)
            self.toolbar.addAction(action)
        edit = self.menuBar().addMenu("Правка")
        for key, title, shortcut, handler in (
            ("all", "Выделить всё", "Ctrl+A", self.select_all),
            ("color", "Цвет", "C", self.choose_color),
            ("delete", "Удалить", "Delete", self.delete_selected),
        ):
            a = self.action(key, title, shortcut, handler)
            edit.addAction(a)
            self.toolbar.addAction(a)
        self.action("backspace", "Удалить", "Backspace", self.delete_selected)
        self.menuBar().addMenu("Справка").addAction(
            "Управление", self.show_help)
        self.status = QLabel()
        self.statusBar().addWidget(self.status, 1)
        self.area.changed.connect(self.update_status)
        self.update_status()
        self.area.setFocus()

    def action(self, key, title, shortcut, handler):
        a = QAction(title, self)
        a.setShortcut(QKeySequence(shortcut))
        a.triggered.connect(handler)
        self.addAction(a)
        self.actions[key] = a
        return a

    def add_shape(self, cls):
        offset = (len(self.storage) % 6) * 28
        shape = cls(x=40 + offset, y=40 + offset)
        shape.fit(self.area.width(), self.area.height())
        self.storage.clear_selection()
        shape.set_selected(True)
        self.storage.add(shape)
        self.area.setFocus()
        self.area.refresh()

    def select_all(self):
        self.storage.select_all()
        self.area.setFocus()
        self.area.refresh()

    def delete_selected(self):
        self.storage.remove_selected()
        self.area.refresh()

    def choose_color(self):
        if not self.storage.selected_count():
            return
        color = QColorDialog.getColor(parent=self, title="Цвет выделенных фигур")
        if color.isValid():
            self.storage.color_selected(color.name())
            self.area.refresh()
        self.area.setFocus()

    def update_status(self):
        self.status.setText(
            f"Объектов: {len(self.storage)} | Выделено: {self.storage.selected_count()}"
            " | 1–6: создать | Tab: выбор | Стрелки: двигать | +/−: размер | C: цвет")

    def show_help(self):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "Управление",
            "1–6 — добавить фигуру; Tab / Shift+Tab — выбрать следующую / предыдущую.\n"
            "Ctrl+A — выбрать все; Ctrl+щелчок — добавить / убрать из выделения.\n"
            "Стрелки — движение на 2 пикселя; Shift+стрелки — на 10.\n"
            "+ / − — увеличить / уменьшить; C — выбрать цвет; Delete — удалить.\n"
            "Esc — снять выделение. На macOS Ctrl в сочетаниях заменяется Command.\n"
            "Также можно выделять и перемещать фигуры мышью.")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = EditorWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
