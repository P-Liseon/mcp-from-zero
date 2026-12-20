@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
if not exist ".venv\Scripts\python.exe" (
  echo Please follow README.md to create .venv first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -X utf8 -c "import sys,subprocess; n=input('Lesson [1-30]: ').strip(); sys.exit(subprocess.call([sys.executable,'-X','utf8','lab.py',n]))"
set "status=%errorlevel%"
pause
exit /b %status%
