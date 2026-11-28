@echo off
REM Launcher for Terminal CLI
set "PYTHON_EXE=%LOCALAPPDATA%\Python\bin\python.exe"
if not exist "%PYTHON_EXE%" (
    set "PYTHON_EXE=python"
)

echo Starting AI College Information Assistant CLI...
"%PYTHON_EXE%" main.py
pause
