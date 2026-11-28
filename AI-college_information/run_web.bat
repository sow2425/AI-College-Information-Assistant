@echo off
REM Launcher for Streamlit Web UI
set "PYTHON_EXE=%LOCALAPPDATA%\Python\bin\python.exe"
if not exist "%PYTHON_EXE%" (
    set "PYTHON_EXE=python"
)

echo Starting AI College Information Assistant Web UI...
"%PYTHON_EXE%" -m streamlit run app_streamlit.py
pause
