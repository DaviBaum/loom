@echo off
cd /d C:\Users\Davi\loom
title Ceiling Router - Claude Code (Fable 5)
powershell -NoLogo -NoExit -Command "$env:MAX_THINKING_TOKENS='31999'; & 'C:\Users\Davi\.local\bin\claude.exe' --model claude-fable-5 --dangerously-skip-permissions --continue"
