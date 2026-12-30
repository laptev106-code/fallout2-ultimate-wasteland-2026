@echo off
setlocal
chcp 65001 >nul
cd /d "E:\FALLOUT Ult pjt"

echo ============================================================================
echo   Fallout 2 UWE v1.1.3: Sign and Publish Online Update + Manual ZIP
echo ============================================================================
echo Key: D:\Fallout2_Release_Keys\release_signer_ed25519.pem
echo.

echo [Step 1/3] Checking GitHub CLI auth, repo visibility, preflight, staging...
gh auth status
if errorlevel 1 goto fail_gh
gh repo view laptev106-code/fallout2-ultimate-wasteland-2026 --json visibility,isPrivate
if errorlevel 1 goto fail_repo
py -3.13 -B -c "import sys; sys.path.insert(0, r'E:\FALLOUT Ult pjt\tools'); import publish_update as pu; pu.preflight(); print('preflight: OK')"
if errorlevel 1 goto fail_preflight
py -3.13 -B "E:\FALLOUT Ult pjt\tools\release_staging.py" verify
if errorlevel 1 goto fail_staging

echo.
echo [Step 2/3] Signing manifest.json, building manual ZIP and publishing v1.1.3...
echo ----------------------------------------------------------------------------
echo  1. Wait for: Offline signing key passphrase:
echo  2. Type your NEW key password and press Enter. Characters stay hidden.
echo  3. Wait ~60-90 seconds while online delta and manual ZIP are built.
echo  4. When asked to confirm the tag, type: v1.1.3 and press Enter.
echo ----------------------------------------------------------------------------
echo.
py -3.13 -B "E:\FALLOUT Ult pjt\tools\publish_update.py" --version 1.1.3 --signing-key "D:\Fallout2_Release_Keys\release_signer_ed25519.pem" --manual-zip --publish --notes "UWE v1.1.3: Ballistics V3.2 JOINT, Night combat fairness, Stance and Maneuver, Companion AI, FIX-199 encounter KO fix, NPC Variety V2.0 (27 models from Mutants Rising), 44.1 kHz music fix, new launcher with auto-update key."
if errorlevel 1 goto fail_publish

echo.
echo [Step 3/3] Verifying live GitHub Latest release and HTTP 200 manifest.json...
gh release view v1.1.3 --repo laptev106-code/fallout2-ultimate-wasteland-2026 --json tagName,isPrerelease,isDraft,url
if errorlevel 1 goto fail_live
py -3.13 -B -c "import urllib.request, sys; sys.path.insert(0, r'E:\FALLOUT Ult pjt\launcher_nextgen'); import update_manifest_auth as a, update_trust as t; r=urllib.request.urlopen(urllib.request.Request('https://github.com/laptev106-code/fallout2-ultimate-wasteland-2026/releases/latest/download/manifest.json', headers={'Cache-Control':'no-cache'}), timeout=15); m=a.authenticate(r.read(), t.PINNED_KEYS); print('HTTP', r.status, 'OK | version=', m['game_version'], '| files=', len(m['files']), '| deleted=', len(m.get('deleted', [])), '| launcher_exe=', bool(m.get('launcher_exe')))"
if errorlevel 1 goto fail_live

echo.
echo [DONE] UWE v1.1.3 is live and verified!
pause
exit /b 0

:fail_gh
echo [FAIL] gh CLI is not authenticated. Run gh auth login first.
pause
exit /b 1

:fail_repo
echo [FAIL] Cannot query GitHub repository visibility.
pause
exit /b 1

:fail_preflight
echo [FAIL] publish_update.preflight failed.
pause
exit /b 1

:fail_staging
echo [FAIL] release_staging.py verify failed.
pause
exit /b 1

:fail_publish
echo [FAIL] publish_update.py exited with error.
pause
exit /b 1

:fail_live
echo [WARN] Live manifest check failed or propagated slowly. Check GitHub Releases.
pause
exit /b 1