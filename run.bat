@echo off
chcp 65001 >nul
title One Tab Community - Web Platform

echo ========================================================
echo         One Tab Community - Python ^& Django Server
echo ========================================================
echo.

:: 1. Check Python installation
echo [*] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not added to your PATH!
    echo Please install Python 3.10+ from https://www.python.org/
    echo and make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VER=%%i
echo [+] Python detected: %PYTHON_VER%
echo.

:: 2. Check and install dependencies
echo [*] Checking and installing required packages from requirements.txt...
python -m pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo [!] Retrying pip installation with verbose output...
    python -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install required packages!
        pause
        exit /b 1
    )
)
echo [+] All dependencies are up to date!
echo.

:: 3. Ensure required media directories exist
echo [*] Ensuring media directories exist...
if not exist "media" mkdir "media"
if not exist "media\rules_pdf" mkdir "media\rules_pdf"
if not exist "media\streamers" mkdir "media\streamers"
if not exist "media\streamers\avatars" mkdir "media\streamers\avatars"
if not exist "media\streamers\thumbnails" mkdir "media\streamers\thumbnails"
if not exist "media\team" mkdir "media\team"
if not exist "media\blog" mkdir "media\blog"
echo [+] Directories verified.
echo.

:: 4. Apply database migrations
echo [*] Applying database migrations...
python manage.py migrate --noinput
if %errorlevel% neq 0 (
    echo [ERROR] Database migration failed!
    pause
    exit /b 1
)
echo [+] Database is ready!
echo.

:: 5. Initialize seed data if needed
echo [*] Initializing initial database records ^& accounts...
if exist "scripts\seed_db.py" (
    python scripts\seed_db.py
)
echo [+] Setup complete!
echo.

:: 6. Launch default browser
echo [*] Opening One Tab Community in your default browser...
start http://127.0.0.1:8000/

:: 7. Start Django development server
echo ========================================================
echo   Server is running at: http://127.0.0.1:8000/
echo   Admin Panel (Gold):   http://127.0.0.1:8000/admin-panel/
echo.
echo   Default Admin:  admin  /  admin123456
echo   Default Player: player /  player123456
echo.
echo   Press Ctrl+C to stop the server at any time.
echo ========================================================
echo.

python manage.py runserver 127.0.0.1:8000

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Server terminated with error code %errorlevel%.
    pause
)
