@echo off
REM Change to the directory where this batch file is located
cd /d "%~dp0"

echo Building Nexus Player executable...
echo Current directory: %CD%
echo.

REM Check if main.py exists
if not exist "main.py" (
    echo ERROR: main.py not found in current directory!
    echo Please make sure this batch file is in the same folder as main.py
    echo.
    pause
    exit /b 1
)

REM Install PyInstaller if not already installed
echo Installing PyInstaller...
python -m pip install pyinstaller

echo.
echo Creating executable...
echo.

REM Use python -m pyinstaller instead of just pyinstaller (more reliable on Windows)
python -m PyInstaller --name="NexusPlayer" --onefile --windowed --hidden-import=vlc --hidden-import=tkinter main.py

echo.
if exist "dist\NexusPlayer.exe" (
    echo.
    echo ========================================
    echo Build complete! 
    echo ========================================
    echo Your executable is in: %CD%\dist\NexusPlayer.exe
    echo.
) else (
    echo Build may have failed. Check the output above for errors.
)
echo.
pause

