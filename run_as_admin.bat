@echo off
:: ──────────────────────────────────────────────────────────
:: Temp File Cleaner — Admin Launcher
:: This batch file re-launches itself with Administrator
:: privileges via the UAC prompt, then runs the Python script.
:: ──────────────────────────────────────────────────────────

:: Check for admin rights
net session >nul 2>&1
if %errorLevel% == 0 (
    goto :run
) else (
    echo Requesting administrative privileges ...
    powershell -Command "Start-Process cmd.exe -ArgumentList '/c \"%~f0\"' -Verb RunAs"
    exit /b
)

:run
cd /d "%~dp0"
echo Starting Temp File Cleaner with Admin privileges ...
python temp_cleaner.py
pause
