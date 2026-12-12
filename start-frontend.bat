@echo off
cd /d "%~dp0frontend"
start "" http://localhost:5500/
py -3.12 -m http.server 5500
pause
