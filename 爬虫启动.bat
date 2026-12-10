@echo off
chcp 65001 >nul
cd /d "%~dp0"
".\backend\pythonzip\python.exe" ".\backend\main.py"
pause
