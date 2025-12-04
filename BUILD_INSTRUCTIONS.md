# How to Build Nexus Player Executable

## Method 1: Using the Batch File (Easiest)

1. **Navigate to your project folder**:
   - Open File Explorer
   - Go to: `d:\Experiments\MyCustomPlayer`
   - OR right-click on `build_exe_simple.bat` and select "Run as administrator"

2. **Double-click** `build_exe_simple.bat`

3. **Wait for the build to complete** (may take 2-5 minutes)

4. **Find your executable** in the `dist` folder: `NexusPlayer.exe`

## Method 2: Manual Command (If batch file doesn't work)

1. **Open Command Prompt or PowerShell**

2. **Navigate to your project folder**:
   ```bash
   cd d:\Experiments\MyCustomPlayer
   ```

3. **Verify you're in the right place**:
   ```bash
   dir main.py
   ```
   (Should show main.py file)

4. **Install PyInstaller** (if not already installed):
   ```bash
   python -m pip install pyinstaller
   ```

5. **Build the executable**:
   ```bash
   python -m PyInstaller --name="NexusPlayer" --onefile --windowed --hidden-import=vlc --hidden-import=tkinter main.py
   ```

6. **Find your executable** in the `dist` folder

## Troubleshooting

### Error: "main.py does not exist"
- **Solution**: Make sure you're in the correct directory (`d:\Experiments\MyCustomPlayer`)
- Check by running: `dir main.py` in Command Prompt

### Error: "pyinstaller is not recognized"
- **Solution**: Use `python -m PyInstaller` instead of just `pyinstaller`

### Error: "No module named 'vlc'"
- **Solution**: Install python-vlc first: `pip install python-vlc`

## Important Notes

⚠️ **VLC Requirement**: Users will need VLC Media Player installed on their system for the application to work.

📦 **File Size**: The executable will be large (50-100MB) because it bundles Python and all dependencies.

⏱️ **Build Time**: First build may take 2-5 minutes. Subsequent builds are faster.

