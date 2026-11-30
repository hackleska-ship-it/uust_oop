@echo off
setlocal
cd /d "%~dp0"
if defined PYTHON_EXE goto custom
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -m venv .venv
    goto install
)
python -m venv .venv
goto install
:custom
"%PYTHON_EXE%" -m venv .venv
:install
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo Setup completed. Open run.bat.
pause
exit /b 0
:failed
echo Setup failed. Install Python 3.10 or newer and read README.md.
pause
exit /b 1
