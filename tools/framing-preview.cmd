@echo off
setlocal
pushd "%~dp0.."
if errorlevel 1 exit /b 1
if not exist ".venv\Scripts\pythonw.exe" (
  echo The local data Python environment is missing.
  popd
  pause
  exit /b 1
)
start "" ".venv\Scripts\pythonw.exe" tools\data\framing_preview.py %*
popd
