@echo off
setlocal
title EduVoice - Smart Campus Assistant
cd /d "%~dp0backend"

if not exist ".venv\Scripts\python.exe" (
    echo Creating Python virtual environment...
    py -m venv .venv
    if errorlevel 1 (
        echo Could not create the environment. Install Python 3.11 or newer and try again.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
echo Installing or checking project dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed. Check your internet connection.
    pause
    exit /b 1
)

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo.
    echo A private backend\.env file has been created.
    echo Add your Gemini API key to that file. Do not share or upload it.
    notepad ".env"
    echo Save the file, close Notepad, then return here.
    pause
)

echo.
echo Starting EduVoice API...
echo API: http://127.0.0.1:8000
echo API docs: http://127.0.0.1:8000/docs
echo Keep this window open while using the assistant.
start "" "%~dp0frontend\index.html"
python -m uvicorn main:app --host 127.0.0.1 --port 8000
pause
