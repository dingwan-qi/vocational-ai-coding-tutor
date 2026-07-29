@echo off
cd /d "%~dp0"
C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-final-demo.ps1" -Restart
echo.
echo If an error appears above, send a screenshot to Codex.
pause