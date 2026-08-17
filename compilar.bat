@echo off
title Compilar AutoDigitador Pro
cd /d "%~dp0"
echo Compilando o executavel...
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" build_exe.py
) else (
    python build_exe.py
)
pause
