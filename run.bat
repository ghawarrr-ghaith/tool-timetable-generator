@echo off
echo ==========================================
echo    Timetable Generator Runner
echo ==========================================
echo.

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python from https://www.python.org/
    pause
    exit /b
)

:: Install requirements
echo [1/2] Installing requirements...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install requirements.
    pause
    exit /b
)

:: Run the generator
echo [2/2] Running Timetable Generator...
python main.py --config config.json
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Generator failed to run.
    pause
    exit /b
)

echo.
echo ==========================================
echo    Process Completed Successfully!
echo ==========================================
echo Opening schedule.html...
start schedule.html
echo.
pause
