@echo off
cd /d "%~dp0"

set PY=python
where python >nul 2>&1
if not %ERRORLEVEL%==0 (
    if exist "%USERPROFILE%\anaconda3\python.exe" set PY="%USERPROFILE%\anaconda3\python.exe"
)

echo Installing PyInstaller if needed...
%PY% -m pip install pygame pyinstaller --quiet
if %ERRORLEVEL% neq 0 (
    echo pip install failed.
    pause
    exit /b 1
)

echo Building BalloonMathCannon.exe ...
%PY% -m PyInstaller --noconfirm --onefile --windowed --name BalloonMathCannon main.py
if %ERRORLEVEL% neq 0 (
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo Done. The exe is in the dist folder:
echo     %cd%\dist\BalloonMathCannon.exe
echo.
pause
