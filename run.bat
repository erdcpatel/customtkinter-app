@echo off
setlocal
cd /d "%~dp0"

REM 1. Look for virtual environment
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM 2. Launch Application
python main.py %*
endlocal
