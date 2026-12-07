@echo off
setlocal
set "PYTHONUTF8=1"

set "WORKBENCH=%ProgramFiles%\MySQL\MySQL Workbench 8.0 CE\swb\shell"
set "BOT=%~dp0Service-Chatbot.py"

if exist "%WORKBENCH%\lib\Python3.13\python.exe" goto workbench

py -3 -c "import sys; sys.exit(sys.version_info.major != 3)" >nul 2>&1
if not errorlevel 1 goto python_launcher

python -c "import sys; sys.exit(sys.version_info.major != 3)" >nul 2>&1
if not errorlevel 1 goto python_path

echo Python 3 wurde nicht gefunden.
pause
exit /b 1

:workbench
set "PATH=%WORKBENCH%\bin;%PATH%"
"%WORKBENCH%\lib\Python3.13\python.exe" "%BOT%"
goto finish

:python_launcher
py -3 "%BOT%"
goto finish

:python_path
python "%BOT%"

:finish
set "BOT_EXITCODE=%ERRORLEVEL%"
if not "%BOT_EXITCODE%"=="0" pause
exit /b %BOT_EXITCODE%
