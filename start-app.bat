@echo off
setlocal

cd /d "%~dp0"

start "AI SQL Backend" cmd /k "%~dp0run-backend.bat"
start "AI SQL Frontend" cmd /k "%~dp0run-frontend.bat"

echo Backend and frontend are starting in separate windows.
echo Frontend URL: http://localhost:5173
