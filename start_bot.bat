@echo off
echo ============================================
echo Computer Control Agent - Startup Script
echo ============================================
echo.
echo Step 1: Checking for running Python processes...

:: Kill any existing Python processes
taskkill /F /IM python.exe 2>nul
taskkill /F /IM pythonw.exe 2>nul

:: Wait for processes to die
timeout /t 3 /nobreak >nul

echo Step 2: Waiting for Telegram API to clear...
timeout /t 5 /nobreak >nul

echo Step 3: Starting bot...
cd /d "C:\Users\ming6\Coputer control"

:: Use the official Python installation (not Windows Store)
"C:\Users\ming6\AppData\Local\Programs\Python\Python312\python.exe" main.py

echo.
echo Bot stopped. Press any key to exit.
pause >nul
