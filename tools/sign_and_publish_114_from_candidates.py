# -*- coding: utf-8 -*-
"""Sign pre-built v1.1.4 RC auto_update candidate offline and optionally publish as GitHub Latest.

Reads strictly from E:\\Projects\\Fallout2_Dist\\Candidates\\v1.1.4\\ (no rebuild, no game writes).
Requires interactive TTY for the encrypted offline Ed25519 signing key passphrase.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(r"E:\FALLOUT Ult pjt")
CAND_DIR = Path(r"E:\Projects\Fallout2_Dist\Candidates\v1.1.4")
AUTO_DIR = CAND_DIR / "auto_update"
MANUAL_ZIP = CAND_DIR / "manual_patch" / "Patch_UWE_v1.1.4_Manual.zip"
REPO = "laptev106-code/fallout2-ultimate-wasteland-2026"
TAG = "v1.1.4"

sys.path.insert(0, str(PROJECT_ROOT / "tools"))
sys.path.insert(0, str(PROJECT_ROOT / "launcher_nextgen"))
import sign_update_manifest as signing
import update_manifest_auth as auth
import update_trust


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1024 * 1024):
            h.update(block)
    return h.hexdigest().lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--signing-key", default=r"D:\Fallout2_Release_Keys\release_signer_ed25519.pem")
    ap.add_argument("--valid-days", type=int, default=90)
    ap.add_argument("--publish", action="store_true")
    args = ap.parse_args()

    unsigned_path = AUTO_DIR / "manifest.unsigned.json"
    signed_path = AUTO_DIR / "manifest.json"
    if not unsigned_path.is_file():
        raise FileNotFoundError(f"Missing unsigned manifest: {unsigned_path}")

    raw_unsigned = unsigned_path.read_bytes()
    manifest_obj = auth.strict_json(raw_unsigned)
    if manifest_obj.get("game_version") != "1.1.4" or manifest_obj.get("launcher_version") != "1.1.4":
        raise RuntimeError(f"Unexpected manifest version: {manifest_obj.get('game_version')}")

    print("[1/4] Verifying SHA-256 of pre-built v1.1.4 candidate assets...")
    assets = [signed_path]
    for entry in manifest_obj["files"]:
        p = AUTO_DIR / entry["path"]
        if not p.is_file() or p.stat().st_size != entry["size"] or sha256_file(p) != entry["sha256"]:
            raise RuntimeError(f"Asset mismatch: {p}")
        assets.append(p)
    exe_meta = manifest_obj["launcher_exe"]
    exe_path = AUTO_DIR / "Fallout2_NextGen_Launcher.exe"
    if not exe_path.is_file() or exe_path.stat().st_size != exe_meta["size"] or sha256_file(exe_path) != exe_meta["sha256"]:
        raise RuntimeError(f"Launcher EXE mismatch: {exe_path}")
    assets.append(exe_path)
    if MANUAL_ZIP.is_file():
        assets.append(MANUAL_ZIP)
    print(f"  OK: {len(assets) - 1} payload files verified.")

    print("[2/4] Signing manifest.unsigned.json -> manifest.json (offline Ed25519)...")
    key = signing.load_offline_signer(args.signing_key)
    signed_bytes = signing.sign_manifest(raw_unsigned, key, pins=update_trust.PINNED_KEYS, valid_days=args.valid_days)
    auth.authenticate(signed_bytes, update_trust.PINNED_KEYS)
    signed_path.write_bytes(signed_bytes)
    print(f"  OK: Signed {signed_path} ({len(signed_bytes)} B, sha256={hashlib.sha256(signed_bytes).hexdigest()[:12]}...).")

    if not args.publish:
        print("Signed only (--publish not specified).")
        return

    confirm = input(f"Type {TAG} to publish official Latest release on GitHub: ").strip()
    if confirm != TAG:
        print("Aborted by user.")
        sys.exit(1)

    notes = (
        "Fallout 2: Ultimate Wasteland Edition v1.1.4 (включает 1.1.3).\n\n"
        "- Боевая система: баллистика, прицельная стрельба, ночные бои, стойка и манёвр, "
        "индивидуальная перезарядка (2/3/4 ОД, Fast Reload 1-2 ОД), Heave Ho!.\n"
        "- Кровотечение героя, индикаторы КРОВЬ / ЯД / БОМБА, перки Низкое давление и Росомаха, "
        "Змееед (ур. 3), Одарённый (раз в 4 уровня для новых героев), Хулиган (+2 СЛ / -1 ОД / +20 ф.).\n"
        "- Подсветка 4 видов заряженного оружия, правки ИИ напарников и 27 моделей жителей.\n"
        "- 517 строк перевода 18+ и исправления английских текстов.\n"
        "- Новый лёгкий лаунчер (24.8 МБ), переключатель баланса UWE / EcCo и безопасная миграция INI.\n\n"
        "Игроки на 1.1.3 получат обновление автоматически через лаунчер. "
        "Для ручной установки скачай Patch_UWE_v1.1.4_Manual.zip и запусти Apply_Patch.bat.\n"
    )
    notes_file = AUTO_DIR / ".release_notes_1_1_4.md"
    notes_file.write_text(notes, encoding="utf-8")

    print(f"[3/4] Uploading {len(assets)} files to GitHub release {TAG} (Latest)...")
    cmd = [
        "gh", "release", "create", TAG,
        *[str(p) for p in assets],
        "--repo", REPO,
        "--title", "Fallout 2: Ultimate Wasteland Edition v1.1.4",
        "--notes-file", str(notes_file),
        "--latest",
    ]
    subprocess.run(cmd, check=True)
    notes_file.unlink(missing_ok=True)

    print("[4/4] Verifying live /releases/latest/download/manifest.json...")
    req = urllib.request.Request(
        f"https://github.com/{REPO}/releases/latest/download/manifest.json",
        headers={"Cache-Control": "no-cache"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        live_raw = resp.read()
        verified = auth.authenticate(live_raw, update_trust.PINNED_KEYS)
        print(
            f"  LIVE OK: HTTP {resp.status} | version={verified['game_version']} "
            f"| files={len(verified['files'])} | deleted={len(verified.get('deleted', []))} "
            f"| launcher_exe={bool(verified.get('launcher_exe'))}"
        )


if __name__ == "__main__":
    main()
