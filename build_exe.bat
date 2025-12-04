@echo off
echo Building Nexus Player executable...
echo.

REM Check if PyInstaller is installed
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    python -m pip install pyinstaller
)

echo.
echo Creating executable...
echo.

REM Check if icon.ico exists
if exist "icon.ico" (
    echo Found icon.ico - will be included in executable
) else (
    echo Note: icon.ico not found - using default icon
)
echo.

REM Build the executable using the spec file (includes icon support)
python -m PyInstaller NexusPlayer.spec

echo.
echo Build complete! Check the 'dist' folder for NexusPlayer.exe
echo.
pause

