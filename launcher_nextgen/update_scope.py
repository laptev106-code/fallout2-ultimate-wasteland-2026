"""Shared release/update rules. No trust decisions are made in this module."""
import os
import re
from pathlib import Path

PROFILES = {"Fallout2_Gameplay": "gameplay", "Fallout2_HD": "hd"}
LANES = {key.casefold(): value for key, value in PROFILES.items()}
COMMON = {"checksums.json", "changelog_2026.txt"}
MARKERS = ("fallout2.exe", "master.dat", "critter.dat", "ddraw.dll", "mods/mods_order.txt", "dustlight.exe")
PROFILE_DEFAULTS = {"ddraw.ini", "f2_res.ini", "fallout2.cfg"}
_SKIP_DIRS = {"savegame", "save_backups", "backups", "_old_files", "_internal", "_update_staging",
              "__pycache__", "bugs_inbox", "reports", "cache", "temp", "tmp", "disabled_mods_backup"}
_SKIP_NAMES = {"automap.db", "worldmap.dat", "печать.txt", "sfall-log.txt", "thumbs.db", "desktop.ini",
               "slotdat.ini", "launcher_config.json", "update_sources.json", "debug.log"}
_SKIP_ENDS = (".sav", ".save", ".tmp", ".off", ".part", ".old", ".orig", ".bak", ".log", ".dmp",
              ".pem", ".key", ".pfx", ".p12", ".pkcs8", ".priv", ".pyc", ".pyo", ".lnk", ".db", "~")


def installed_profiles(root):
    root = Path(root).resolve()
    found = []
    for name in PROFILES:
        directory = root / name
        if directory.resolve() != directory:
            raise ValueError(f"Redirected profile: {name}")
        # A saves-only directory left by uninstall is not an installed edition.
        if any((directory / marker).is_file() for marker in MARKERS):
            found.append(name)
    return tuple(found)


def lane(rel):
    return LANES.get(rel.replace("\\", "/").partition("/")[0].casefold(), "launcher")


def valid_relative(rel):
    return isinstance(rel, str) and all(
        part and not part.endswith((" ", ".")) and not os.path.isreserved(part)
        and not any(ch in part for ch in ':*?"<>|{}\r\n')
        for part in rel.replace("\\", "/").split("/"))


def runtime(rel):
    """Reject live state even if erroneously added to a local allowlist."""
    if not valid_relative(rel):
        return True
    parts = rel.replace("\\", "/").casefold().split("/")
    base = parts[-1]
    sub = "/".join(parts[1:])
    if (set(parts) & _SKIP_DIRS or any(s.startswith("backup_") for s in parts)
            or base in _SKIP_NAMES or base.endswith(_SKIP_ENDS)
            or ".bak" in base or base.startswith(("~", "rpu-install."))
            or re.search(r"\.(?:tmp|old|sav|log|part)\.", base)):
        return True
    # Authored RPU prototypes are *not* the engine's volatile DATA/proto.
    if base.endswith(".pro"):
        return not (parts[0] in LANES and re.fullmatch(
            r"mods/rpu_russian_uncensored\.dat/proto/critters/0000055[0-3]\.pro", sub))
    if parts[0] in LANES:
        if sub.startswith("data/"):
            return not (re.fullmatch(r"data/sound/music/[^/]+\.acm", sub)
                        or sub == "data/sound/sfx/sndlist.lst"
                        or (parts[0] == "fallout2_hd" and sub == "data/config/game#patch.cfg")
                        or (parts[0] == "fallout2_gameplay"
                            and sub in {"data/shaders/lumasharpen.fx", "data/shaders/sharpen.fx"}))
        if sub.startswith("reshade-shaders/") or sub in {
                "d3d9.dll", "reshade.ini", "reshadepreset.ini", "version.json"}:
            return True
        if parts[0] == "fallout2_hd" and (sub.startswith("ecco_config/") or "ecco" in base
                or sub in {"sfall/books.ini", "sfall/drugs.ini", "sfall/perks.ini",
                           "sfall/skills.ini", "sfall/stats.ini"}):
            return True
    return False


def personalized(rel):
    parts = rel.replace("\\", "/").casefold().split("/")
    return (parts[0] in LANES and ("/".join(parts[1:]) in PROFILE_DEFAULTS
            or (len(parts) >= 3 and parts[1] == "mods" and parts[-1].endswith(".ini"))))


def delta(rel):
    if runtime(rel) or personalized(rel):
        return False
    norm = rel.replace("\\", "/").casefold()
    return norm in COMMON or ("/" in norm and lane(norm) != "launcher" and
                               norm.rsplit("/", 1)[-1] not in {"version.json", "fallout2.cfg"})
