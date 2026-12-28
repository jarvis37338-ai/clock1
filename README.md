# AquaClock – Liquid Glass Desktop Clock

## Get AquaClock.exe (not included: it must be built on Windows)
- **On a Windows PC:** install Python 3.12 (tick "Add to PATH"), double-click `build_exe.bat`. Result: `dist\AquaClock.exe`.
- **Without Python:** upload this folder's contents (including `.github`) to a GitHub repository, open Actions > Build AquaClock.exe > Run workflow, then download the artifact.

The EXE needs no Python. It is unsigned, so SmartScreen may warn (More info > Run anyway).

## Installer
Build the EXE, install Inno Setup 6, open `installer.iss`, press Compile. Output: `Output\AquaClockSetup.exe`.
(With the GitHub route, put the EXE in a `dist` folder and run `python make_icon.py`, or remove the SetupIconFile line.)

## Use
Drag to move. Right-click for menu and settings. Tray icon restores a hidden or click-through clock.
Settings and log: `%APPDATA%\AquaClock`. Enable "Start with Windows" after placing the EXE in its final folder.

## Limits
- Windows controls the blur radius; "Frost strength" changes the tint. Acrylic blur uses an undocumented Windows API and may be absent or cause drag lag: turn "Windows blur" off.
- Drawing is done by Qt's CPU painter at 20 fps, not the GPU. Turn animations off for the lowest CPU use.
- Weather uses Open-Meteo and needs internet.

## Test on Windows 10 and 11
Check drag, lock, click-through, tray, autostart, blur, and settings after restart.
