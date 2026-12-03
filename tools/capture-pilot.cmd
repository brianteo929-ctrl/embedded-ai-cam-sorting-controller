@echo off
setlocal
title Waste sorter - paper cup pilot
pushd "%~dp0.."
if errorlevel 1 exit /b 1
if not exist ".venv\Scripts\python.exe" (
  echo The local data Python environment is missing. Stay online and report this message.
  popd
  pause
  exit /b 1
)
".venv\Scripts\python.exe" tools\data\pilot.py %*
set "result=%errorlevel%"
echo.
echo Reconnect normal Wi-Fi before returning to Codex. Pilot exit code: %result%
popd
pause
exit /b %result%
