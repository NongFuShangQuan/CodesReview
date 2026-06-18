@echo off
setlocal
cd /d "%~dp0"
cd desktop
call npm install
call npx electron .
