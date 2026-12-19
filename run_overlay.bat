@echo off
cd /d "%~dp0"
set PY=
for %%V in (3.13 3.12 3.11 3.10) do (
  if not defined PY (py -%%V -c "import sys" >nul 2>nul && set PY=py -%%V)
)
if not defined PY (where py >nul 2>nul && set PY=py -3)
if not defined PY (where python >nul 2>nul && set PY=python)
if not defined PY goto nopy
echo Using: %PY%
%PY% --version
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto pipfail
echo.
echo Starting overlay... (you can minimize this window; close it to quit)
%PY% vkb_overlay.py
echo.
echo Overlay exited with code %errorlevel%. Any error is shown above.
pause
exit /b
:pipfail
echo.
echo Package install failed. This usually means your Python is too new.
echo Fix: open a terminal and run   py install 3.12
echo Then run this file again.
pause
exit /b 1
:nopy
echo.
echo Python is not installed (or not on PATH).
echo Install it from https://www.python.org/downloads/
echo IMPORTANT: tick "Add python.exe to PATH" on the first installer screen.
echo Then run this file again.
start https://www.python.org/downloads/
pause
