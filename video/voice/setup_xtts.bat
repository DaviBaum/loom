@echo off
cd /d "%~dp0"
python -m venv --system-site-packages .venv-xtts
call .venv-xtts\Scripts\activate.bat
python -m pip install --upgrade pip
pip install coqui-tts
echo.
echo XTTS ready. Now run:  run_xtts.bat
