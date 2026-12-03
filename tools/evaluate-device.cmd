@echo off
setlocal
title Waste sorter - live AI checks
pushd "%~dp0.."
if errorlevel 1 exit /b 1
if not defined SORTER_SERIAL_PYTHON set "SORTER_SERIAL_PYTHON=%USERPROFILE%\.espressif\python_env\idf6.0_py3.11_env\Scripts\python.exe"
if not exist "%SORTER_SERIAL_PYTHON%" (
  echo Set SORTER_SERIAL_PYTHON to the existing ESP-IDF Python executable.
  popd
  pause
  exit /b 1
)
"%SORTER_SERIAL_PYTHON%" -u tools\model\evaluate_device.py %*
set "result=%errorlevel%"
echo.
echo Evaluation exit code: %result%. Results are under build\device-evaluation.
popd
pause
exit /b %result%
