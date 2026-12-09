"""Общий запуск лабораторных 4–7 без обязательных аргументов."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PySide6.QtWidgets import (
    QApplication, QLabel, QMainWindow, QPushButton, QTextEdit, QVBoxLayout, QWidget,
)

ROOT = Path(__file__).resolve().parent


def cpp_output():
    folder = ROOT / "lab_5"
    build = folder / "build"
    build.mkdir(exist_ok=True)
    executable = build / ("lab5.exe" if os.name == "nt" else "lab5")
    compiler = next((shutil.which(c) for c in ("g++", "clang++", "cl")
                     if shutil.which(c)), None)
    if compiler is None:
        return ("Компилятор C++ не найден. Установите g++ / clang++ или запустите\n"
                "из Developer Command Prompt for Visual Studio.\n"
                "Исходники: lab_5/main.cpp и lab_5/objects.cpp.")
    if Path(compiler).stem.lower() == "cl":
        command = [compiler, "/nologo", "/EHsc", "/W4", "/WX", "/utf-8", "/std:c++14",
                   "main.cpp", "objects.cpp", f"/Fe:{executable}", f"/Fo:{build}{os.sep}"]
    else:
        command = [compiler, "-std=c++14", "-Wall", "-Wextra", "-pedantic", "-Werror",
                   "main.cpp", "objects.cpp", "-o", str(executable)]
    try:
        result = subprocess.run(command, cwd=folder, text=True, encoding="utf-8",
                                errors="replace", capture_output=True, timeout=90)
        if result.returncode:
            return "Ошибка сборки:\n" + result.stdout + result.stderr
        result = subprocess.run([str(executable)], cwd=folder, text=True,
                                encoding="utf-8", errors="replace", capture_output=True,
                                timeout=20)
        return result.stdout + result.stderr + f"\nКод завершения: {result.returncode}\n"
    except (OSError, subprocess.TimeoutExpired) as error:
        return str(error)


class Launcher(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ООП — Баширов Максим — ПРО-209Б")
        self.resize(480, 240)
        self.windows = []
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Выберите лабораторную работу"))
        for number, title in ((4, "Визуальный редактор"),
                              (5, "Жизненный цикл C++ и виртуальность"),
                              (6, "Группировка и сохранение"),
                              (7, "Дерево объектов и подписка")):
            button = QPushButton(f"ЛР {number}. {title}")
            button.clicked.connect(lambda checked=False, n=number: self.open_lab(n))
            layout.addWidget(button)

    def open_lab(self, number):
        if number == 4:
            from lab_4.main import EditorWindow
            window = EditorWindow()
        elif number == 7:
            from lab_7.main import TreeEditor
            window = TreeEditor()
        elif number == 6:
            from lab_6.main import GroupEditorWindow
            window = GroupEditorWindow()
        else:
            window = QMainWindow()
            window.setWindowTitle("ЛР 5 — Вывод C++ — Баширов Максим")
            window.resize(1000, 740)
            text = QTextEdit()
            text.setReadOnly(True)
            window.setCentralWidget(text)
            window.show()
            text.setPlainText("Сборка и запуск C++…")
            QApplication.processEvents()
            result = cpp_output()
            text.setPlainText(result)
            print(result, flush=True)
        self.windows.append(window)
        window.show()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    launcher = Launcher()
    if len(sys.argv) == 2 and sys.argv[1] in ("4", "5", "6", "7"):
        launcher.open_lab(int(sys.argv[1]))
    else:
        launcher.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
