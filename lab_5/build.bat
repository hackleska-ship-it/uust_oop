@echo off
setlocal
cd /d "%~dp0"
if not exist build mkdir build
where g++ >nul 2>nul
if not errorlevel 1 (
    g++ -std=c++14 -Wall -Wextra -pedantic -Werror main.cpp objects.cpp -o build\lab5.exe
    if errorlevel 1 exit /b 1
    exit /b 0
)
where cl >nul 2>nul
if not errorlevel 1 (
    cl /nologo /EHsc /W4 /WX /utf-8 /std:c++14 main.cpp objects.cpp /Fe:build\lab5.exe /Fo:build\
    if errorlevel 1 exit /b 1
    exit /b 0
)
echo No C++ compiler found. Read README.md.
exit /b 2
