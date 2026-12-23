@echo off
cd /d "%~dp0"
python -m pip install --quiet -r requirements.txt
set /p ad=Test eden kisinin adi: 
python macera.py --oyuncu %ad%
python kayit.py
pause