@echo off
cd /d "%~dp0"
"%~dp0runtime\python.exe" -E -s "%~dp0editor.py"
if errorlevel 1 pause
