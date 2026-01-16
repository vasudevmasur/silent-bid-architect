@echo off
REM Windows Batch Script to run CSV updater
REM This script is called by Windows Task Scheduler

echo ========================================
echo SAM.gov CSV Update - Scheduled Run
echo Started: %date% %time%
echo ========================================
echo.

REM Change to project directory
cd /d "%~dp0"

REM Activate virtual environment (if using one)
REM call venv\Scripts\activate

REM Run the updater
python watchtower\csv_updater.py

echo.
echo ========================================
echo Completed: %date% %time%
echo ========================================
