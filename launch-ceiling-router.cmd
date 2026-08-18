@echo off
cd /d C:\Users\Davi\loom
title Ceiling Router - Claude Code (Fable 5)
powershell -NoLogo -NoExit -Command "$env:MAX_THINKING_TOKENS='31999'; $p = Get-Content -Raw -Encoding UTF8 'C:\Users\Davi\loom\launch-prompt.txt'; & 'C:\Users\Davi\.local\bin\claude.exe' --model claude-fable-5 --dangerously-skip-permissions $p"
