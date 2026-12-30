@echo off
setlocal
chcp 65001 >nul
cd /d "E:\FALLOUT Ult pjt"

echo ============================================================================
echo   Fallout 2 UWE v1.1.4: Sign manifest.json and Publish GitHub Latest
echo ============================================================================
echo Key: D:\Fallout2_Release_Keys\release_signer_ed25519.pem
echo Source: E:\Projects\Fallout2_Dist\Candidates\v1.1.4\auto_update\
echo.
echo [Step 1/2] Checking GitHub auth and repo visibility...
gh auth status
if errorlevel 1 goto fail
gh repo view laptev106-code/fallout2-ultimate-wasteland-2026 --json visibility,isPrivate
if errorlevel 1 goto fail

echo.
echo [Step 2/2] Type your Ed25519 passphrase when prompted (hidden characters),
echo then confirm with v1.1.4 to publish GitHub Latest (enables auto-update).
echo.
py -3.13 -B "E:\FALLOUT Ult pjt\tools\sign_and_publish_114_from_candidates.py" --signing-key "D:\Fallout2_Release_Keys\release_signer_ed25519.pem" --publish
if errorlevel 1 goto fail

echo.
echo [DONE] UWE v1.1.4 is signed, published as Latest, and verified!
pause
exit /b 0

:fail
echo.
echo [FAIL] Sign/publish stopped with error. Check output above.
pause
exit /b 1
