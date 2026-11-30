@echo off
if not exist "%~dp0.venv\Scripts\python.exe" (
    echo No se encontro el entorno .venv. Sigue los pasos de instalacion en README.md. 1>&2
    exit /b 1
)
"%~dp0.venv\Scripts\python.exe" "%~dp0map_ui.py"
exit /b %errorlevel%
