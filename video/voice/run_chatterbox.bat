@echo off
cd /d "%~dp0"
call .venv-chatterbox\Scripts\activate.bat
python synth.py --model chatterbox --ref reference\ref_a_01m30.wav
