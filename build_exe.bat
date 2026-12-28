@echo off
cd /d "%~dp0"
python -m venv .venv || goto :err
call .venv\Scripts\activate.bat
pip install -r requirements.txt || goto :err
python make_icon.py || goto :err
pyinstaller --noconfirm --clean --onefile --windowed --name AquaClock --icon icon.ico --collect-data tzdata main.py || goto :err
echo Built dist\AquaClock.exe
pause
exit /b 0
:err
echo BUILD FAILED
pause
exit /b 1
