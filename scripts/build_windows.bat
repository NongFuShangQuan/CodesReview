@echo off
setlocal
cd /d "%~dp0\.."
.venv\Scripts\pip.exe install -r requirements.txt
.venv\Scripts\pyinstaller.exe desktop/app.py --name CodeReviewMaster --noconfirm --onefile --add-data "backend/ui;backend/ui"
