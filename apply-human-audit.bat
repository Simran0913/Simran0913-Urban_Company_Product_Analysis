@echo off
cd /d "%~dp0backend"
if not exist .venv\Scripts\python.exe (
  echo Run start-backend.bat once first.
  pause
  exit /b 1
)
set /p "auditfile=Paste full path to completed_golden_set.csv (without quotes): "
.venv\Scripts\python.exe scripts\apply_human_audit.py "%auditfile%"
if errorlevel 1 (echo Audit not saved.) else (echo Audit saved. Restart backend and refresh Trust ^& Limits.)
pause
