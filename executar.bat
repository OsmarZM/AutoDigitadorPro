@echo off
title AutoDigitador Pro
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    start "" ".venv\Scripts\pythonw.exe" run.py
) else (
    python run.py
)
