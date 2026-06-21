@echo off
setlocal
cd /d C:\Users\j_car\KnowledgeGraph
set LOG=C:\Users\j_car\KnowledgeGraph\system\remote-desktop\last-start.log
del "%LOG%" 2>nul
powershell.exe -ExecutionPolicy Bypass -File C:\Users\j_car\KnowledgeGraph\scripts\start-ultravnc-portable.ps1 > "%LOG%" 2>&1
type "%LOG%"
pause
endlocal
