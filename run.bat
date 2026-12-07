@echo off
title StudentHub - Fergusson College Digital Notice Board
cd /d "%~dp0"
echo ===================================================================
echo     StudentHub - Fergusson College (Autonomous), Pune
echo ===================================================================
echo.
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not found on your system!
    echo.
    echo Please install Python 3.8 or higher from:
    echo   https://www.python.org/downloads/
    echo.
    echo IMPORTANT: Make sure to check the box:
    echo   "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

python run.py
if errorlevel 1 (
    echo.
    echo [ERROR] Application stopped with an exit code.
    pause
)
