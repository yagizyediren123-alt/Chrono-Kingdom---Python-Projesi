@echo off
cd /d "%~dp0"
python -m pip install --quiet -r requirements.txt pyinstaller==6.22.3
python -m PyInstaller --noconfirm --clean --onefile --windowed --name ChronoKingdom --icon assets\kalp.ico --add-data "assets;assets" --add-data "bilgi_tabani;bilgi_tabani" macera.py
if errorlevel 1 pause