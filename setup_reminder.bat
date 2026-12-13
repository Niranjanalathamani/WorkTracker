@echo off
REM Work Tracker - Email Reminder Setup for Windows Task Scheduler
REM Run this as Administrator to create a daily 4:30 PM reminder

echo ========================================
echo  Work Tracker - Email Reminder Setup
echo ========================================
echo.

REM Check if running as admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Please run this script as Administrator
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

REM Get the full path to the project
set PROJECT_DIR=%~dp0
set PYTHON_EXE=python.exe
set SCRIPT=%PROJECT_DIR%email_reminder.py

echo Project directory: %PROJECT_DIR%
echo Python: %PYTHON_EXE%
echo Script: %SCRIPT%
echo.

REM Check if Python script exists
if not exist "%SCRIPT%" (
    echo ERROR: email_reminder.py not found in %PROJECT_DIR%
    pause
    exit /b 1
)

REM Email configuration
echo Please configure email settings:
echo.
set /p SENDER_EMAIL="Sender email (e.g., your@gmail.com): "
set /p SENDER_PASSWORD="Sender app password (not regular password): "
set /p SMTP_SERVER="SMTP server [smtp.gmail.com]: "
if "%SMTP_SERVER%"=="" set SMTP_SERVER=smtp.gmail.com
set /p SMTP_PORT="SMTP port [587]: "
if "%SMTP_PORT%"=="" set SMTP_PORT=587
set /p REMINDER_EMAIL="Recipient email [niranjana.k@incture.com]: "
if "%REMINDER_EMAIL%"=="" set REMINDER_EMAIL=niranjana.k@incture.com

echo.
echo Creating Windows Task Scheduler task...
echo.

REM Create the task
schtasks /create /tn "WorkTracker_EmailReminder" ^
    /tr "\"%PYTHON_EXE%\" \"%SCRIPT%\"" ^
    /sc daily /st 16:30 ^
    /ru System ^
    /f

if %errorlevel% neq 0 (
    echo ERROR: Failed to create scheduled task
    pause
    exit /b 1
)

echo Task created successfully!
echo.

REM Set environment variables for the task
echo Setting environment variables...
setx SENDER_EMAIL "%SENDER_EMAIL%" /M
setx SENDER_PASSWORD "%SENDER_PASSWORD%" /M
setx SMTP_SERVER "%SMTP_SERVER%" /M
setx SMTP_PORT "%SMTP_PORT%" /M
setx REMINDER_EMAIL "%REMINDER_EMAIL%" /M

echo.
echo ========================================
echo  Setup Complete!
echo ========================================
echo.
echo The reminder will run daily at 4:30 PM.
echo It will skip weekends (Saturday/Sunday).
echo.
echo To test the reminder now:
echo   python email_reminder.py
echo.
echo To view/edit the task:
echo   Task Scheduler -> Task Scheduler Library -> WorkTracker_EmailReminder
echo.
echo To delete the task:
echo   schtasks /delete /tn "WorkTracker_EmailReminder" /f
echo.
pause