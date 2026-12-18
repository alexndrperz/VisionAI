@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m pip install -q "pyinstaller>=6,<7"
.venv\Scripts\python.exe -m PyInstaller main.py --noconfirm --windowed --name ControlAsistencia --add-data "modelos;modelos"
