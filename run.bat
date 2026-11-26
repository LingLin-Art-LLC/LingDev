@echo off
rem LingDev launcher: prefers the release build of ling next door, falls back to an installed ling.
rem Everything the editor prints (including errors) goes to lingdev.log.
setlocal
set ROOT=%~dp0
set LING=%ROOT%..\ling\target\release\ling.exe
if not exist "%LING%" set LING=ling
cd /d "%ROOT%"
"%LING%" run --interp ling\main.ling %* > "%ROOT%lingdev.log" 2>&1
if errorlevel 1 (
  echo LingDev stopped with an error. The last lines of lingdev.log:
  powershell -NoProfile -Command "Get-Content -Tail 40 '%ROOT%lingdev.log'"
  pause
)
