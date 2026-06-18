@echo off
setlocal
cd /d "%~dp0"
.venv\Scripts\python.exe -m uvicorn backend.app:app --reload
