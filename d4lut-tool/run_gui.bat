@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 d4lut_tool.py --gui
) else (
  python d4lut_tool.py --gui
)
if errorlevel 1 pause