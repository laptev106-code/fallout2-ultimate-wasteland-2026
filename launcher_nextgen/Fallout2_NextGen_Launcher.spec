# -*- mode: python ; coding: utf-8 -*-
"""Canonical PyInstaller build spec for Fallout2_NextGen_Launcher.exe."""

from pathlib import Path

LN_DIR = Path(SPECPATH).resolve()
REPO_ROOT = LN_DIR.parent
GP_DEFAULTS = REPO_ROOT / "installer" / "release_defaults" / "Fallout2_Gameplay"

INI_DEFAULTS = [
    "combat_ballistics.ini",
    "companion_revive.ini",
    "dynamic_theft.ini",
    "npc_variety.ini",
    "party_equip.ini",
    "rpg_balance_2026.ini",
    "status_hud_bleeding.ini",
    "survival_rest.ini",
]

datas = [
    (str(LN_DIR / "ui"), "ui"),
    (str(LN_DIR / "presets"), "presets"),
    (str(LN_DIR / "checksums.json"), "."),
    (str(LN_DIR / "version.json"), "."),
    (str(GP_DEFAULTS / "ecco_config" / "combat.ini"), "config_defaults/ecco_config"),
    (str(GP_DEFAULTS / "sfall" / "perks.ini"), "config_defaults/sfall"),
    (str(GP_DEFAULTS / "mods" / "mods_order.txt"), "order_defaults"),
    (str(GP_DEFAULTS / "mods" / "mods_order_prev.txt"), "order_defaults"),
]
for ini_name in INI_DEFAULTS:
    datas.append((str(GP_DEFAULTS / "mods" / ini_name), "ini_defaults"))

a = Analysis(
    [str(LN_DIR / "main.py")],
    pathex=[str(LN_DIR)],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "updater",
        "update_scope",
        "update_trust",
        "cryptography",
        "cryptography.hazmat.primitives.asymmetric.ed25519",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["System"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Fallout2_NextGen_Launcher",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(LN_DIR / "ui" / "assets" / "vault13_icon.ico"),
)
