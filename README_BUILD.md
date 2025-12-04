# Building Nexus Player Executable

## Quick Start

1. **Install PyInstaller** (if not already installed):
   ```bash
   pip install pyinstaller
   ```

2. **Run the build script**:
   - Double-click `build_exe_simple.bat` (easiest method)
   - OR use `build_exe.bat` for advanced options

3. **Find your executable**:
   - The `.exe` file will be in the `dist` folder
   - File name: `NexusPlayer.exe`

## Manual Build Command

If you prefer to build manually, run this command in the project folder:

```bash
pyinstaller --name="NexusPlayer" --onefile --windowed --hidden-import=vlc --hidden-import=tkinter main.py
```

## Build Options Explained

- `--name="NexusPlayer"` - Name of the executable
- `--onefile` - Creates a single executable file (easier to distribute)
- `--windowed` - No console window (GUI only)
- `--hidden-import=vlc` - Ensures VLC library is included
- `--hidden-import=tkinter` - Ensures Tkinter is included

## Important Notes

⚠️ **VLC Requirement**: Users will need VLC Media Player installed on their system for the application to work. The Python VLC bindings require the VLC application to be installed.

## Troubleshooting

- If the exe doesn't work, try building without `--onefile` first to see error messages
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check that VLC is properly installed on the target system

