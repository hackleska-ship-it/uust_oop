# Проверки ЛР5

Локально Apple Clang: C++14, -Wall -Wextra -pedantic -Werror.
Полный запуск и пять отдельных разделов вернули 0.
AddressSanitizer и UndefinedBehaviorSanitizer не сообщили ошибок.
Дополнительная сборка -fno-elide-constructors: раздел returning завершился без утечек, счётчик 0.
unsafe_returns.cpp отдельно проверен -fsyntax-only: компилятор диагностирует обе висячие ссылки на локальную переменную.
CMake собрал ЛР2 и ЛР5; три CTest прошли.
