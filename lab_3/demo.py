"""Воспроизводимые примеры для показа обеих частей из терминала."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from PySide6.QtCore import QPoint, QSettings, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from part_1.main import MainWindow as CirclesWindow
from part_2.main import MainWindow as NumbersWindow, NumberModel


def show_circles(app: QApplication) -> None:
    window = CirclesWindow()
    window.show()
    app.processEvents()
    area = window.paint_area
    for x in (100, 150, 260):
        QTest.mouseClick(area, Qt.LeftButton, Qt.NoModifier, QPoint(x, 100))
    # В пересечении выбирается верхний круг. Ctrl добавляет первый к выделению.
    QTest.mouseClick(area, Qt.LeftButton, Qt.NoModifier, QPoint(125, 100))
    QTest.mouseClick(area, Qt.LeftButton, Qt.ControlModifier, QPoint(100, 100))
    QTest.keyClick(area, Qt.Key_Delete)
    window.close()


def show_mvc(app: QApplication, path: str) -> None:
    model = NumberModel(QSettings(path, QSettings.IniFormat))
    window = NumbersWindow(model)
    model.initialize()
    window.show()
    app.processEvents()
    for label, widget, value in (
        ("Ползунок A", window.row_a.slider, 80),
        ("Счётчик C", window.row_c.spin_box, 20),
        ("Ползунок C", window.row_c.slider, 90),
        ("Счётчик B", window.row_b.spin_box, 100),
    ):
        print(f"{label} → {value}")
        widget.setValue(value)
    field = window.row_a.line_edit
    field.setFocus()
    field.clear()
    QTest.keyClick(field, Qt.Key_Return)
    print(f"Пустое A + Enter → {field.text()}. Обновлений формы: {window.update_count}")
    window.close()
    restored = NumberModel(QSettings(path, QSettings.IniFormat))
    restored.initialize()
    print("Повторная загрузка без формы:", restored.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("circles", "mvc"))
    part = parser.parse_args().part
    app = QApplication([])
    if part == "circles":
        show_circles(app)
    else:
        with TemporaryDirectory() as folder:
            show_mvc(app, str(Path(folder) / "demo.ini"))
