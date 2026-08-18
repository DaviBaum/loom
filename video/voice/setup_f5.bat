@echo off
cd /d "%~dp0"
python -m venv --system-site-packages .venv-f5
call .venv-f5\Scripts\activate.bat
python -m pip install --upgrade pip
pip install f5-tts
echo.
echo F5-TTS ready. Now run:  run_f5.bat
