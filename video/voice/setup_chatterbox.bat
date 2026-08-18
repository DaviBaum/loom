@echo off
cd /d "%~dp0"
echo Creating isolated env (reuses your system torch, no 2GB re-download)...
python -m venv --system-site-packages .venv-chatterbox
call .venv-chatterbox\Scripts\activate.bat
python -m pip install --upgrade pip
pip install chatterbox-tts
echo.
echo Chatterbox ready. Now run:  run_chatterbox.bat   (and run_chatterbox_emotive.bat)
