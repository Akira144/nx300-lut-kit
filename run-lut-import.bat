@echo off
setlocal
set "CARD=%~dp0"
set "LUTDIR=%CARD%LUT-IN"
set "MODROOT=%CARD%nx300m-mod"
if not exist "%LUTDIR%" mkdir "%LUTDIR%"
if not exist "%MODROOT%" (
  echo Cannot find %MODROOT%
  echo Put this folder at the card root, next to nx300m-mod.
  pause
  exit /b 1
)
echo Card root: %CARD%
echo Source:    %LUTDIR%
echo Target:    %MODROOT%
echo.
set "EXE=%CARD%d4lut-tool\NyLutTool.exe"
if exist "%EXE%" (
  "%EXE%" --import "%LUTDIR%" --mod-root "%MODROOT%" --replace --no-backup
) else (
  where py >nul 2>nul
  if %errorlevel%==0 (
    py -3 "%CARD%d4lut-tool\batch_install.py" "%LUTDIR%" --mod-root "%MODROOT%" --replace --no-backup
  ) else (
    python "%CARD%d4lut-tool\batch_install.py" "%LUTDIR%" --mod-root "%MODROOT%" --replace --no-backup
  )
)
echo.
echo Done. Safely eject the card, insert it into the camera, power off and on.
pause