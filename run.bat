@echo off
REM Work Tracker - Windows Startup Script (Enhanced)

echo ========================================
echo  Work Tracker - Daily Work Logger
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found in PATH
    echo Please install Python 3.10+ from python.org
    pause
    exit /b 1
)

REM Check Ollama
echo Checking Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Ollama not responding at http://localhost:11434
    echo AI enhancement will use fallback mode.
    echo.
    echo To enable AI: Install Ollama from ollama.com, then run:
    echo   ollama serve
    echo   ollama pull llama3.1:8b
    echo.
) else (
    echo Ollama is running.
)

echo.
echo Installing/updating dependencies...
pip install -q -r requirements.txt 2>&1 | findstr /C:"ERROR" >nul
if %errorlevel% eq 0 (
    pip install -r requirements.txt
)

echo.
echo ========================================
echo  Choose an option:
echo ========================================
echo 1. Launch Web UI (Streamlit)        [RECOMMENDED - Dark mode ready!]
echo 2. CLI - Log today's work
echo 3. CLI - Interactive menu
echo 4. CLI - View weekly summary (Mon-Fri)
echo 5. CLI - View monthly summary
echo 6. CLI - Show statistics
echo 7. Test Ollama connection
echo 8. Setup Email Reminder (4:30 PM daily)
echo 9. Test Email Reminder
echo 10. Exit
echo.

set /p choice="Enter choice (1-10): "

if "%choice%"=="1" (
    echo Starting Streamlit at http://localhost:8501
    echo Features: Dark mode, Mon-Fri week, Past date logging, Regenerate AI
    streamlit run streamlit_app.py
) else if "%choice%"=="2" (
    set /p work="What did you do today? "
    python cli.py log "%work%"
) else if "%choice%"=="3" (
    python cli.py
) else if "%choice%"=="4" (
    python cli.py weekly
) else if "%choice%"=="5" (
    python cli.py monthly
) else if "%choice%"=="6" (
    python cli.py stats
) else if "%choice%"=="7" (
    python -c "from ai_enhancer import test_ollama_connection; print('Connected!' if test_ollama_connection() else 'Failed')"
) else if "%choice%"=="8" (
    echo Run as Administrator to set up scheduled task
    powershell -ExecutionPolicy Bypass -File setup_reminder.ps1
) else if "%choice%"=="9" (
    python email_reminder.py
) else (
    echo Goodbye!
)

pause