import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from lab_4.main import EditorWindow
from lab_4.paint_area import PaintArea
from lab_6.factory import default_factory
from lab_6.shape_storage import ProjectStorage


class GroupEditorWindow(EditorWindow):
    def __init__(self, storage=None, area_class=PaintArea):
        super().__init__(ProjectStorage() if storage is None else storage, number=6, area_class=area_class)
        self.setWindowTitle("ЛР 6 — Группировка и сохранение — Баширов Максим")
        self.factory = default_factory()
        self.project_dir = Path(__file__).resolve().parent / "examples"
        self.addToolBarBreak()
        from PySide6.QtWidgets import QToolBar
        self.toolbar = QToolBar("Группы и файлы", self)
        self.toolbar.setMovable(False)
        self.addToolBar(self.toolbar)
        menu = self.menuBar().addMenu("Группы")
        for key, title, shortcut, handler in (
            ("group", "Группировать", "Ctrl+G", self.group),
            ("ungroup", "Разгруппировать", "Ctrl+Shift+G", self.ungroup),
        ):
            a = self.action(key, title, shortcut, handler)
            menu.addAction(a)
            self.toolbar.addAction(a)
        menu = self.menuBar().addMenu("Файл")
        for key, title, shortcut, handler in (
            ("new", "Новый проект", "Ctrl+N", self.new_project),
            ("save", "Сохранить", "Ctrl+S", self.save_project),
            ("open", "Открыть", "Ctrl+O", self.open_project),
        ):
            menu.addAction(self.action(key, title, shortcut, handler))
        self.toolbar.addAction(self.actions["save"])
        self.toolbar.addAction(self.actions["open"])

    def group(self):
        if not self.storage.group_selected():
            self.statusBar().showMessage("Выделите не меньше двух объектов", 3500)
        self.area.refresh()

    def ungroup(self):
        self.storage.ungroup_selected()
        self.area.refresh()

    def new_project(self):
        self.storage.replace([])
        self.area.refresh()

    def save_project(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить проект", str(self.project_dir / "project.json"),
            "Проект редактора (*.json)")
        if not path:
            return
        try:
            self.storage.save(path)
            self.project_dir = Path(path).parent
            self.statusBar().showMessage("Проект сохранён", 3500)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Не удалось сохранить проект", str(error))

    def open_project(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Открыть проект", str(self.project_dir), "Проект редактора (*.json)")
        if not path:
            return
        try:
            self.storage.load(path, self.factory, self.area.width(), self.area.height())
            self.project_dir = Path(path).parent
            self.area.refresh()
        except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:
            QMessageBox.warning(self, "Не удалось открыть проект", str(error))


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = GroupEditorWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
