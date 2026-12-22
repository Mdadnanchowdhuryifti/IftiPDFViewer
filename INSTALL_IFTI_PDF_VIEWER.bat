@echo off
title Ifti PDF Viewer — Automatic Standard Installer
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0installer.ps1"
if %errorlevel% neq 0 (
    echo.
    echo Installation encountered an error. Check "%LOCALAPPDATA%\IftiPDFViewer\install.log" for details.
    pause
)
