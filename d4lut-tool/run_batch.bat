@echo off
setlocal
cd /d "%~dp0"
set /p LUTDIR=??? .cube ?????: 
set /p MODROOT=?????? nx300m-mod ??: 
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 batch_install.py "%LUTDIR%" --mod-root "%MODROOT%"
) else (
  python batch_install.py "%LUTDIR%" --mod-root "%MODROOT%"
)
pause