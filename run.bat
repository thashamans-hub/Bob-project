@echo off
REM Startup script for Bob/JARVIS assistant
echo =========================================
echo    Starting Bob/JARVIS Assistant
echo =========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Set environment variable for hidden console window on Windows
set CREATE_NO_WINDOW=1

echo Starting Bob/JARVIS...
echo.

REM Run the main application
python main.py

REM On normal exit, say goodbye
if errorlevel 0 (
    echo.
    echo =========================================
    echo    Bob has finished or was stopped
    echo =========================================
) else if errorlevel 1 (
    echo.
    echo There was an error starting Bob.
    pause
)

pause
