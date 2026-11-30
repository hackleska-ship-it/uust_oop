# Соответствие методичке

Раздел ЛР4 из «Методических указаний по выполнению лабораторных работ по ООП», редакция 2025.

| Требование | Реализация |
| --- | --- |
| Шесть типов векторных объектов | `shapes.py: SHAPE_TYPES, наследники Shape` |
| Меню, панель, добавление, изменение размеров окна | `main.py: EditorWindow; PaintArea.resizeEvent` |
| Один/несколько выбранных объектов | `ShapeStorage.select_at, select_all; флаг Shape` |
| Цвет, размер, положение, удаление | `color_selected, scale_selected, move_selected, remove_selected` |
| Вся фигура внутри рабочей области | `Bounds.inside, Shape.fit; общая рамка перемещения` |
| Манипуляции клавиатурой | `PaintArea.keyPressEvent, cycle; QAction shortcuts` |
| Стандартный диалог цвета | `EditorWindow.choose_color: QColorDialog` |
| Свой контейнер из ЛР3 | `ShapeStorage: развитие того же интерфейса CircleStorage` |
| Разделение логики и интерфейса | `shapes.py / shape_storage.py без Qt; paint_area.py / main.py` |

Проверки: `python -m unittest discover -s tests -v` из корня; для ЛР5 — CMake/CTest и запуск с санитайзерами.
