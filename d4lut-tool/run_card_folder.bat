@echo off
setlocal
for %%I in ("%~dp0..") do set "CARD=%%~fI"
set "LUTDIR=%CARD%\LUT-IN"
set "MODROOT=%CARD%\nx300m-mod"
if not exist "%LUTDIR%" mkdir "%LUTDIR%"
if not exist "%MODROOT%" (
  echo ??? %MODROOT%
  pause
  exit /b 1
)
echo ??: %LUTDIR%
echo ??: %MODROOT%
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%~dp0batch_install.py" "%LUTDIR%" --mod-root "%MODROOT%" --replace --no-backup
) else (
  python "%~dp0batch_install.py" "%LUTDIR%" --mod-root "%MODROOT%" --replace --no-backup
)
pause