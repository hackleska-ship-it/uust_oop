# uust_oop

Лабораторные работы по объектно-ориентированному программированию, УУНиТ.

**Баширов Максим Эдуардович, ПРО-209Б.**

[Методичка](docs/Методические_указания_ООП_2025.docx).

## Лабораторные работы

| Лабораторная | Тема | Технология | Отчёт |
| --- | --- | --- | --- |
| [Лабораторная 2](lab_2/START_HERE.md) | Объекты и классы | C++11 | — |
| [Лабораторная 3, часть 1](lab_3/README.md#часть-1--круги-на-форме) | Круги на форме | Python, PySide6 | — |
| [Лабораторная 3, часть 2](lab_3/README.md#часть-2--mvc) | MVC | Python, PySide6 | — |
| [Лабораторная 4](lab_4/README.md) | Визуальный редактор | Python, PySide6 | [Word](reports/Отчет_ЛР4_Баширов_Максим_ПРО-209Б.docx) |
| [Лабораторная 5](lab_5/README.md) | Жизненный цикл объектов C++ и виртуальность | C++14 | [Word](reports/Отчет_ЛР5_Баширов_Максим_ПРО-209Б.docx) |
| [Лабораторная 6](lab_6/README.md) | Группировка и сохранение | Python, PySide6 | [Word](reports/Отчет_ЛР6_Баширов_Максим_ПРО-209Б.docx) |

## Обычный запуск

Python 3.10 или новее. В Windows один раз откройте `setup.bat`, затем `run.bat`.
Откроется выбор лабораторной. Отдельные кнопки запуска есть в `lab_4`, `lab_5`, `lab_6`.
ЛР5 выполняет настоящий C++-код; Python только запускает компилятор и показывает вывод в окне.
Для неё нужен g++/clang++ или MSVC из Developer Command Prompt.

В редакторе можно открыть `run.py` или `lab_4/main.py`, `lab_5/run.py`, `lab_6/main.py`
и выполнить обычный запуск файла без аргументов. Выберите интерпретатор окружения `.venv`.
Если Run назначен на F9, используется эта клавиша. В VS Code стандартная отладка — F5;
чтобы использовать F9, назначьте её команде `Python: Run Python File in Terminal`
в сочетаниях клавиш. Глобальные настройки редактора репозиторий не изменяет.
Конфигурации отладки добавлены в [.vscode/launch.json](.vscode/launch.json).

Для macOS/Linux из корня репозитория:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py
```

## Сборка C++ и проверки

Из корня репозитория:

```sh
cmake -S . -B build
cmake --build build --config Debug
ctest --test-dir build -C Debug --output-on-failure
python -m unittest discover -s tests -v
```

Для последней команды нужен интерпретатор с установленными зависимостями.
[GitHub Actions](https://github.com/hackleska-ship-it/uust_oop/actions/workflows/checks.yml) проверяет Python и C++ в Windows и Linux.

## История разработки

Изменения находятся в [настоящей истории коммитов GitHub](https://github.com/hackleska-ship-it/uust_oop/commits/main/).
Истории по работам: [ЛР4](https://github.com/hackleska-ship-it/uust_oop/commits/main/lab_4), [ЛР5](https://github.com/hackleska-ship-it/uust_oop/commits/main/lab_5),
[ЛР6](https://github.com/hackleska-ship-it/uust_oop/commits/main/lab_6). Внутри каждой лабораторной есть описание файлов,
управления, проверок и отчёт. Скриншоты интерфейса хранятся в `screenshots`.

Оформление навигации и разделов README ориентировано на
[репозиторий ArthurDavletov](https://github.com/ArthurDavletov/uust_oop).
Реализация ЛР4 развивает собственный контейнер `CircleStorage` из ЛР3;
ЛР6 использует модель и интерфейс ЛР4.
