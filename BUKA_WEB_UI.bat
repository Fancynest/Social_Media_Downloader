@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Downloader Web UI Server
set PYTHON_BIN=C:\laragon\bin\python\python-3.13\python.exe
if not exist "%PYTHON_BIN%" set PYTHON_BIN=python
"%PYTHON_BIN%" web_ui.py
pause
