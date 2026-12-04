@echo off
REM MFD Dashboard Launcher Batch Wrapper
REM This wraps the PowerShell launch script for Playwright webServer

powershell.exe -ExecutionPolicy Bypass -File "%~dp0launch-mfd.ps1"