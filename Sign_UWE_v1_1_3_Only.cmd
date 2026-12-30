@echo off
title UWE 1.1.3 - SIGN ONLY
cd /d "E:\FALLOUT Ult pjt"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
echo Type the signing key passphrase. Characters will not appear.
echo No upload from this window.
set /a tries=0
:retry
set /a tries+=1
echo Attempt %tries% of 5
py -3.13 -B "E:\FALLOUT Ult pjt\tools\publish_update.py" --version 1.1.3 --signing-key "D:\Fallout2_Release_Keys\release_signer_ed25519.pem" --manual-zip --notes "UWE v1.1.3 public beta: revised combat balance, NPC Variety 2.0, audio configuration and launcher update delivery. Gameplay testing continues."
if not errorlevel 1 goto success
if exist "E:\Projects\Fallout2_Dist\Updates\v1.1.3" goto stop
if %tries% GEQ 5 goto stop
choice /C YN /N /M "Retry? [Y/N] "
if errorlevel 2 goto stop
goto retry
:success
echo Signing succeeded. Dot will verify and publish.
pause
exit /b 0
:stop
echo Signing stopped. No release published.
pause
exit /b 1
