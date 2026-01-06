@echo off
REM DETECTIFY - Windows Startup Script
REM This script starts the DETECTIFY application

echo.
echo ======================================================================
echo DETECTIFY - AI Object Detection Application
echo ======================================================================
echo.

cd /d "%~dp0"

echo Starting Python application...
python run_app.py

if errorlevel 1 (
    echo.
    echo ❌ Error: Application failed to start
    echo.
    pause
)
