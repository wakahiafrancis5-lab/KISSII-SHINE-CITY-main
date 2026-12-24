@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :needsetup
if not exist ".env" goto :needsetup

rem Apply any database changes pulled since the last run
".venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 goto :fail

echo.
echo Site:  http://127.0.0.1:8000
echo Admin: http://127.0.0.1:8000/admin/
echo Press Ctrl+C to stop.
start "" /min cmd /c "timeout /t 4 >nul & start http://127.0.0.1:8000"
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
if errorlevel 1 goto :fail
exit /b 0

:needsetup
echo Please run setup.bat first.
pause
exit /b 1

:fail
echo.
echo The site stopped with an error. Copy the messages above and send them to your developer.
pause
exit /b 1
