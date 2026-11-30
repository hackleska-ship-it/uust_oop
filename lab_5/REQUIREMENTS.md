# Соответствие методичке

Раздел ЛР5 из «Методических указаний по выполнению лабораторных работ по ООП», редакция 2025.

| Требование | Реализация |
| --- | --- |
| Невиртуальные и виртуальные методы | `Base::nonvirtual, virtual_method; VirtualDemo` |
| Вызов метода из метода предка | `Base::call_nonvirtual, call_virtual` |
| Виртуальный деструктор | `Base::~Base; delete Base*, содержащего Desc` |
| Проверки classname и isA | `TypesDemo, DeepDesc` |
| Ручное безопасное приведение | `isA перед static_cast; контракт честной иерархии` |
| dynamic_cast | `Успешный указатель, nullptr, исключение bad_cast` |
| Передача тремя способами | `passing::func1(Base), func2(Base*), func3(Base&)` |
| Три конструктора у Base и Desc | `Без параметров, по указателю, копирования` |
| Шесть вариантов возврата | `returning::func1, func4–6; unsafe_returns.cpp: func2–3` |
| Ошибки памяти при возврате локальных объектов | `Неправильные функции вынесены отдельно; разыменование исключено` |
| unique_ptr и shared_ptr | `SmartDemo, MakeUnique, ObserveUnique, ConsumeUnique, MakeShared, Share` |
| Отладочный вывод и время жизни | `Идентификаторы в конструкторах и деструкторах, Base::live` |

Проверки: `python -m unittest discover -s tests -v` из корня; для ЛР5 — CMake/CTest и запуск с санитайзерами.
