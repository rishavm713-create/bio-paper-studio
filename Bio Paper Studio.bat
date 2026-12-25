@echo off
rem Starts Bio Paper Studio on this PC only (http://127.0.0.1:8765). Close this window to stop it.
set "APP=%USERPROFILE%\.claude\skills\paper-studio\app\server.py"
set "PY=python"
py -3 -c "" >nul 2>nul && set "PY=py -3"
%PY% "%APP%"
if errorlevel 1 pause
