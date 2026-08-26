@echo off
cd /d "%~dp0"

where python >nul 2>&1
if %ERRORLEVEL%==0 (
    python main.py
    goto :eof
)

if exist "%USERPROFILE%\anaconda3\python.exe" (
    "%USERPROFILE%\anaconda3\python.exe" main.py
    goto :eof
)

if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" main.py
    goto :eof
)

echo Python 3 was not found. Install Python 3, then run:
echo     pip install pygame
echo     python main.py
pause
