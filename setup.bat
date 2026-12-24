@echo off
setlocal
cd /d "%~dp0"
echo === Kissii Shine City setup ===

set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1 && set "PY=python"
if not defined PY (
    echo Python 3.10 or newer was not found.
    echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
    echo Then run setup.bat again.
    goto :fail
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    %PY% -m venv .venv || goto :fail
)
set "VPY=.venv\Scripts\python.exe"

echo Downloading requirements...
"%VPY%" -m pip install -r requirements.txt || goto :fail

if not exist ".env" (
    echo Creating local settings file...
    "%VPY%" -c "import secrets; open('.env','w').write('DJANGO_DEBUG=True\nDJANGO_SECRET_KEY=' + secrets.token_urlsafe(50) + '\nDJANGO_ALLOWED_HOSTS=localhost,127.0.0.1\n')" || goto :fail
)

echo Preparing the database...
"%VPY%" manage.py migrate || goto :fail

"%VPY%" manage.py shell -c "import sys; from apps.accounts.models import User; sys.exit(not User.objects.filter(is_superuser=True).exists())" >nul 2>&1
if errorlevel 1 (
    echo.
    echo Create your admin login. The password stays hidden while you type.
    "%VPY%" manage.py createsuperuser || goto :fail
)

echo.
echo Setup complete. Now run start.bat
pause
exit /b 0

:fail
echo.
echo Setup did not finish. Copy the messages above and send them to your developer.
pause
exit /b 1
