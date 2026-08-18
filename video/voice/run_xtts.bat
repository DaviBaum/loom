@echo off
cd /d "%~dp0"
call .venv-xtts\Scripts\activate.bat
set COQUI_TOS_AGREED=1
python synth.py --model xtts --ref reference\ref_a_01m30.wav
