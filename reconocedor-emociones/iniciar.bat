@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto ejecutar
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

:ejecutar
.venv\Scripts\python.exe main.py %*
if errorlevel 1 pause
