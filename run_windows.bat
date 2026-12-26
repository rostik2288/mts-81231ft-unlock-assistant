@echo off
cd /d "%~dp0"
py -3 src\unlock_assistant.py
if errorlevel 1 pause
