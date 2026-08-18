@echo off
cd /d "%~dp0"
call .venv-f5\Scripts\activate.bat
python synth.py --model f5 --ref reference\ref_a_01m30.wav
