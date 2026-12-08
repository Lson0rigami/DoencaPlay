@echo off
powershell.exe -NoProfile -File "%~dp0windows-install.ps1"
if errorlevel 1 echo Falha ao instalar. Abra Doencaplay.exe diretamente ou consulte o guia.
pause
