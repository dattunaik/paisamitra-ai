@echo off
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  py -3.11 -m venv venv || goto failed
)
set "PY=venv\Scripts\python.exe"
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt || goto failed
"%PY%" -m pip check || goto failed
"%PY%" -m unittest discover -s tests || goto failed
"%PY%" showcase.py || goto failed
exit /b 0
:failed
echo Start stopped. Check Python 3.11 and the messages above.
pause
exit /b 1
