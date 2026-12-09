@echo off
setlocal
set "PYTHONUTF8=1"

set "WORKBENCH=%ProgramFiles%\MySQL\MySQL Workbench 8.0 CE\swb\shell"
set "PROGRAMM=%~dp0servicedesk.py"

if exist "%WORKBENCH%\lib\Python3.13\python.exe" goto workbench

py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto python_launcher

python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 goto python_path

echo Python 3.10 oder neuer wurde nicht gefunden.
pause
exit /b 1

:workbench
set "PATH=%WORKBENCH%\bin;%PATH%"
"%WORKBENCH%\lib\Python3.13\python.exe" "%PROGRAMM%"
goto finish

:python_launcher
py -3 "%PROGRAMM%"
goto finish

:python_path
python "%PROGRAMM%"

:finish
set "EXITCODE=%ERRORLEVEL%"
if not "%EXITCODE%"=="0" pause
exit /b %EXITCODE%
