@echo off
echo Killing Python processes...
taskkill /F /IM python.exe /IM pythonw.exe 2>nul
echo Waiting 10 seconds for Telegram API to clear...
timeout /t 10 /nobreak >nul
echo Done.
pause
