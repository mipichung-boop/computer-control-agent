@echo off
echo ========================================
echo Computer Control Agent - Installation
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found!
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

echo ✅ Dependencies installed
echo.

REM Create startup shortcut
echo Creating startup shortcut...
set STARTUP_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT_PATH=%STARTUP_DIR%\ComputerControlAgent.bat

echo @echo off > "%SHORTCUT_PATH%"
echo cd /d "C:\Users\ming6\Coputer control" >> "%SHORTCUT_PATH%"
echo pythonw main.py >> "%SHORTCUT_PATH%"

echo ✅ Startup shortcut created
echo.

REM Instructions
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo ⚠️  IMPORTANT: Before first run:
echo.
echo 1. Edit config.py and add:
echo    - Your Telegram Bot Token (from @BotFather)
echo    - Your Telegram User ID (from @userinfobot)
echo    - Your NVIDIA API Key (optional, for cloud AI)
echo.
echo 2. Make sure Ollama is running with Qwen 3.5:
echo    ollama pull qwen3.5
echo    ollama serve
echo.
echo 3. Run start.bat to test
echo.
echo The agent will start automatically on Windows startup.
echo.
pause
