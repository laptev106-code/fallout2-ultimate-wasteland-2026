"""Shared release/update rules. No trust decisions are made in this module."""
import os
import re
from pathlib import Path

PROFILES = {"Fallout2_Gameplay": "gameplay", "Fallout2_HD": "hd"}
LANES = {key.casefold(): value for key, value in PROFILES.items()}
COMMON = {"checksums.json", "changelog_2026.txt"}
MARKERS = ("fallout2.exe", "master.dat", "critter.dat", "ddraw.dll", "mods/mods_order.txt", "dustlight.exe")
PROFILE_DEFAULTS = {"ddraw.ini", "f2_res.ini", "fallout2.cfg"}
GAMEPLAY_ORDER_REL = "Fallout2_Gameplay/mods/mods_order.txt"
MIGRATED_CONFIG_DEFAULTS = (
    "Fallout2_Gameplay/sfall/perks.ini",
    "Fallout2_Gameplay/ecco_config/combat.ini",
)
_MIGRATED_CONFIG_KEYS = {p.casefold() for p in MIGRATED_CONFIG_DEFAULTS}
BALANCE_INI_REL = "Fallout2_Gameplay/mods/rpg_balance_2026.ini"
BALANCE_MODES = ("uwe", "classic_ecco")
BALANCE_DAT = "combat_ballistics.dat"
VOICE_EN_MODS = ("en_voice.dat", "en_cassidy_voice.dat")
VOICE_RU_MODS = ("upu_russian_sound.dat", "cassidy_voice_joey_bracken_hq.dat")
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
            or base in {"patch098.dat", "patch099.dat", "uwe_voice_1c_override.dat"}
            or "uwe_analytics" in parts or "agent_bridge" in parts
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


def is_mutable_order(rel):
    return rel.replace("\\", "/").casefold() == GAMEPLAY_ORDER_REL.casefold()


def is_migrated_config(rel):
    return rel.replace("\\", "/").casefold() in _MIGRATED_CONFIG_KEYS


def delta(rel):
    if runtime(rel) or personalized(rel) or is_mutable_order(rel) or is_migrated_config(rel):
        return False
    norm = rel.replace("\\", "/").casefold()
    return norm in COMMON or ("/" in norm and lane(norm) != "launcher" and
                               norm.rsplit("/", 1)[-1] not in {"version.json", "fallout2.cfg"})


def _split_order_bytes(raw: bytes):
    if not isinstance(raw, (bytes, bytearray)):
        raise ValueError("Invalid mods_order.txt type")
    data = bytes(raw)
    if not data or b"\x00" in data:
        raise ValueError("mods_order.txt пуст или повреждён")
    if b"\r\r\n" in data:
        raise ValueError("Повреждённые переносы строк (CRCRLF) в mods_order.txt")
    bom = b"\xef\xbb\xbf" if data.startswith(b"\xef\xbb\xbf") else b""
    body = data[len(bom):]
    text = body.decode("utf-8")
    if "\r\n" in text:
        nl = "\r\n"
    elif "\n" in text:
        nl = "\n"
    else:
        nl = "\r\n"
    trailing_nl = text.endswith(("\r\n", "\n"))
    lines = text.splitlines()
    return bom, nl, trailing_nl, lines


def _parse_order_line(line: str):
    """Return (kind, key_lower, entry_name, commented) for a single mods_order line."""
    stripped = line.strip()
    if not stripped:
        return ("blank", "", "", False)
    if stripped[0] in (";", "#"):
        rest = stripped[1:].strip()
        if rest.lower().endswith(".dat") and not any(ch in rest for ch in " \t<>:\"|?*"):
            return ("entry", rest.casefold(), rest, True)
        return ("comment", "", "", True)
    if stripped.lower().endswith(".dat") and not any(ch in stripped for ch in "<>:\"|?*"):
        return ("entry", stripped.casefold(), stripped, False)
    if ";" in stripped:
        left = stripped.split(";", 1)[0].strip()
        if left.lower().endswith(".dat"):
            return ("entry", left.casefold(), left, False)
    return ("other", stripped.casefold(), stripped, False)


def parse_mods_order(raw: bytes) -> dict:
    """Strictly parse mods_order.txt without altering lines."""
    bom, nl, trailing_nl, lines = _split_order_bytes(raw)
    entries = []
    seen = {}
    duplicates = []
    for idx, line in enumerate(lines):
        kind, key, name, commented = _parse_order_line(line)
        if kind == "entry":
            entries.append((idx, key, name, commented))
            if key in seen:
                duplicates.append(name)
            else:
                seen[key] = (idx, name, commented)
    if not entries:
        raise ValueError("В mods_order.txt нет записей архивов")
    return {
        "bom": bom,
        "nl": nl,
        "trailing_nl": trailing_nl,
        "lines": lines,
        "entries": entries,
        "by_key": seen,
        "duplicates": duplicates,
    }


def detect_order_state(raw: bytes) -> dict:
    """Detect effective voice and balance mode from mods_order.txt bytes."""
    try:
        parsed = parse_mods_order(raw)
    except Exception as exc:
        return {"valid": False, "voice": "unknown", "balance": "invalid", "duplicates": [], "reason": str(exc)}
    by_key = parsed["by_key"]
    dups = parsed["duplicates"]
    if dups:
        return {"valid": False, "voice": "unknown", "balance": "invalid", "duplicates": dups,
                "reason": "Дубликаты в mods_order.txt: " + ", ".join(dups)}
    cb = by_key.get(BALANCE_DAT)
    if not cb:
        balance = "invalid"
    else:
        balance = "classic_ecco" if cb[2] else "uwe"
    ru_main = by_key.get("upu_russian_sound.dat")
    en_main = by_key.get("en_voice.dat")
    ru_on = bool(ru_main and not ru_main[2])
    en_on = bool(en_main and not en_main[2])
    if ru_on and not en_on:
        voice = "russian"
    elif en_on and not ru_on:
        voice = "english"
    else:
        voice = "unknown"
    return {
        "valid": True,
        "voice": voice,
        "balance": balance,
        "duplicates": [],
        "reason": "" if balance != "invalid" else f"Отсутствует строка {BALANCE_DAT}",
    }


def _join_order_bytes(bom: bytes, nl: str, trailing_nl: bool, lines: list) -> bytes:
    text = nl.join(lines) + (nl if trailing_nl else "")
    return bom + text.encode("utf-8")


def render_mods_order(raw: bytes, *, voice=None, balance=None, available_files=None) -> bytes:
    """Single pure renderer for (voice, balance) updates in mods_order.txt.

    Preserves order, comments, BOM, newline style (no CRCRLF), and untouched lines.
    Disabled managed entries always use `; ` comments (never `#`).
    Fails closed on duplicates, empty/corrupt input, or missing required DATs.
    """
    parsed = parse_mods_order(raw)
    if parsed["duplicates"]:
        raise ValueError("Дубликаты в mods_order.txt: " + ", ".join(parsed["duplicates"]))
    avail = {name.casefold() for name in available_files} if available_files is not None else None
    lines = list(parsed["lines"])
    by_key = parsed["by_key"]

    if balance is not None:
        mode = str(balance).strip().lower()
        if mode not in BALANCE_MODES:
            raise ValueError(f"Неизвестный режим баланса: {balance}")
        cb = by_key.get(BALANCE_DAT)
        if not cb:
            raise ValueError(f"В mods_order.txt не найдена управляемая строка {BALANCE_DAT}")
        if avail is not None and BALANCE_DAT not in avail:
            raise ValueError(f"Отсутствует обязательный архив {BALANCE_DAT}")
        idx, orig_name, _ = cb
        lines[idx] = orig_name if mode == "uwe" else f"; {orig_name}"

    if voice is not None:
        v = str(voice).strip().lower()
        if v not in ("russian", "english"):
            raise ValueError(f"Неизвестный язык озвучки: {voice}")
        is_en = (v == "english")
        if avail is not None:
            has_en = "en_voice.dat" in avail
            has_ru = "upu_russian_sound.dat" in avail
            if is_en and not has_en and has_ru:
                is_en = False
            elif (not is_en) and not has_ru and has_en:
                is_en = True
        for key in VOICE_EN_MODS:
            info = by_key.get(key)
            if not info:
                continue
            idx, orig_name, _ = info
            present = (avail is None) or (key in avail)
            lines[idx] = orig_name if (is_en and present) else f"; {orig_name}"
        for key in VOICE_RU_MODS:
            info = by_key.get(key)
            if not info:
                continue
            idx, orig_name, _ = info
            present = (avail is None) or (key in avail)
            lines[idx] = orig_name if ((not is_en) and present) else f"; {orig_name}"

    return _join_order_bytes(parsed["bom"], parsed["nl"], parsed["trailing_nl"], lines)


def merge_mods_order(old_canonical, live_raw: bytes, new_canonical: bytes, *, available_files=None):
    """Three-way versioned merge for Gameplay mods_order.txt during updates.

    Preserves user voice, balance mode, comments, and custom third-party rows.
    Inserts new mandatory entries from new_canonical relative to their anchors.
    Fails closed on duplicates, corrupt encoding, or ambiguous live state.
    """
    live = parse_mods_order(live_raw)
    if live["duplicates"]:
        raise ValueError("Дубликаты в mods_order.txt: " + ", ".join(live["duplicates"]))
    new_p = parse_mods_order(new_canonical)
    if new_p["duplicates"]:
        raise ValueError("Дубликаты в эталоне mods_order.txt")
    old_keys = set()
    if old_canonical:
        old_p = parse_mods_order(old_canonical)
        old_keys = set(old_p["by_key"])

    state = detect_order_state(live_raw)
    kept_balance = state["balance"] if state["balance"] in BALANCE_MODES else "uwe"
    kept_voice = state["voice"] if state["voice"] in ("russian", "english") else None
    protected = {BALANCE_DAT, *VOICE_EN_MODS, *VOICE_RU_MODS}

    removed_from_canon = (old_keys - set(new_p["by_key"])) - protected
    lines = []
    present_keys = set()
    removed = []
    for line in live["lines"]:
        kind, key, name, _ = _parse_order_line(line)
        if kind == "entry" and key in removed_from_canon:
            removed.append(name)
            continue
        lines.append(line)
        if kind == "entry":
            present_keys.add(key)

    def find_index(target_key):
        for i, ln in enumerate(lines):
            k, key, _, _ = _parse_order_line(ln)
            if k == "entry" and key == target_key:
                return i
        return None

    new_entries = new_p["entries"]
    added = []
    for pos, (_, key, name, commented) in enumerate(new_entries):
        if key in present_keys:
            continue
        insert_line = f"; {name}" if commented else name
        insert_at = None
        for back in range(pos - 1, -1, -1):
            anchor = find_index(new_entries[back][1])
            if anchor is not None:
                insert_at = anchor + 1
                break
        if insert_at is None:
            for fwd in range(pos + 1, len(new_entries)):
                anchor = find_index(new_entries[fwd][1])
                if anchor is not None:
                    insert_at = anchor
                    break
        if insert_at is None:
            insert_at = len(lines)
        lines.insert(insert_at, insert_line)
        present_keys.add(key)
        added.append(name)

    merged = _join_order_bytes(live["bom"], live["nl"], live["trailing_nl"], lines)
    merged = render_mods_order(merged, voice=kept_voice, balance=kept_balance, available_files=available_files)
    return merged, {"added": added, "removed": removed, "voice": kept_voice, "balance": kept_balance}


def read_ini_key_bytes(raw: bytes, section: str, key: str, default=None):
    """Read a single INI key value (case-insensitive) from raw bytes."""
    body = raw.removeprefix(b"\xef\xbb\xbf")
    sec_lo = section.strip().lower().encode("ascii")
    key_lo = key.strip().lower().encode("ascii")
    cur_sec = None
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith((b";", b"#")):
            continue
        if stripped.startswith(b"[") and b"]" in stripped:
            cur_sec = stripped[1:].split(b"]", 1)[0].strip().lower()
        elif cur_sec == sec_lo and b"=" in stripped:
            left, right = stripped.split(b"=", 1)
            if left.strip().lower() == key_lo:
                return right.split(b";", 1)[0].strip().decode("latin1")
    return default


def patch_ini_key_bytes(raw: bytes, section: str, key: str, value: str) -> bytes:
    """Atomically set one key inside one INI section while preserving formatting and comments."""
    bom = b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b""
    body = raw[len(bom):]
    if b"\x00" in body:
        raise ValueError("Invalid INI bytes (NUL)")
    nl = b"\r\n" if b"\r\n" in body else b"\n"
    lines = body.splitlines(keepends=True)
    sec_lo = section.strip().lower().encode("ascii")
    key_lo = key.strip().lower().encode("ascii")
    val_b = str(value).encode("ascii")
    key_b = key.strip().encode("ascii")

    cur_sec = None
    sec_end = None
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith((b";", b"#")):
            continue
        if stripped.startswith(b"[") and b"]" in stripped:
            if cur_sec == sec_lo and sec_end is None:
                sec_end = idx
            cur_sec = stripped[1:].split(b"]", 1)[0].strip().lower()
        elif cur_sec == sec_lo and b"=" in stripped:
            left = stripped.split(b"=", 1)[0].strip().lower()
            if left == key_lo:
                ending = b"\r\n" if line.endswith(b"\r\n") else (b"\n" if line.endswith(b"\n") else b"")
                lines[idx] = key_b + b"=" + val_b + ending
                return bom + b"".join(lines)

    if cur_sec == sec_lo and sec_end is None:
        sec_end = len(lines)
    if sec_end is not None:
        ins = key_b + b"=" + val_b + nl
        if sec_end > 0 and not lines[sec_end - 1].endswith((b"\n", b"\r")):
            ins = nl + ins
        lines.insert(sec_end, ins)
    else:
        if lines and lines[-1].strip():
            lines.append(nl)
        if lines and not lines[-1].endswith((b"\n", b"\r")):
            lines.append(nl)
        lines.append(b"[" + section.strip().encode("ascii") + b"]" + nl + key_b + b"=" + val_b + nl)
    return bom + b"".join(lines)


def matching_order_variant(expected: dict, actual_sha: str, actual_size: int) -> bool:
    """Validate checksums.json entry against legacy sha256, voice_variants, and order_variants."""
    digest_lo = actual_sha.lower()
    if digest_lo == expected.get("sha256", "").lower() and actual_size == expected.get("size", actual_size):
        return True
    if digest_lo in [v.lower() for v in expected.get("voice_variants", [])]:
        return True
    for var in expected.get("order_variants", []):
        if isinstance(var, dict) and digest_lo == str(var.get("sha256", "")).lower():
            if "size" not in var or int(var["size"]) == actual_size:
                return True
    return False
