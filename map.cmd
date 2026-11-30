@echo off
setlocal
set "MAP_PYTHON=%~dp0Dijkstra-Managua\.venv\Scripts\python.exe"
if not exist "%MAP_PYTHON%" set "MAP_PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%MAP_PYTHON%" (
    echo No se encontro el entorno .venv. Sigue los pasos en Dijkstra-Managua\README.md. 1>&2
    exit /b 1
)
"%MAP_PYTHON%" "%~dp0Dijkstra-Managua\map_ui.py"
exit /b %errorlevel%
