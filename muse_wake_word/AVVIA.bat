@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if errorlevel 1 (
  python muse_wake_word.py
) else (
  start "" pythonw muse_wake_word.py
)
