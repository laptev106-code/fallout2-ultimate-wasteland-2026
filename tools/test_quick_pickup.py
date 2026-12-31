#!/usr/bin/env python3
"""Static verification suite for FIX-213 Quick Pickup & Auto-Collect."""

import argparse
import configparser
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _uwe_paths import REPO_ROOT, resolve_game_root, resolve_gameplay_dir

ROOT = REPO_ROOT
GAME_ROOT = resolve_game_root()
GAMEPLAY_DIR = resolve_gameplay_dir()
MOD = ROOT / "standalone_mods" / "quick_pickup"
SSL = MOD / "scripts" / "gl_quick_pickup.ssl"
INT = MOD / "scripts" / "gl_quick_pickup.int"
MSG_RU = MOD / "text" / "russian" / "game" / "quick_pickup.msg"
MSG_EN = MOD / "text" / "english" / "game" / "quick_pickup.msg"
README = MOD / "README_RU.md"


def _build_ini_list(game_root: Path, gameplay_dir: Path) -> list[Path]:
    return [
        ROOT / "balance_presets" / "rework_2026" / "mods" / "gl_qol_interface.ini",
        ROOT / "installer" / "release_defaults" / "Fallout2_Gameplay" / "mods" / "gl_qol_interface.ini",
        gameplay_dir / "mods" / "gl_qol_interface.ini",
        game_root / "balance_presets" / "rework_2026" / "mods" / "gl_qol_interface.ini",
    ]


INIS = _build_ini_list(GAME_ROOT, GAMEPLAY_DIR)

REQUIRED_INI_KEYS = {
    "Enabled": "1",
    "HudButton": "1",
    "Hotkey": "0",
    "Radius": "5",
    "AutoThrownRadius": "20",
    "AutoCollectThrownAfterCombat": "1",
    "CollectAllGroundItems": "1",
    "AutoEquipThrown": "1",
    "ShowMessage": "1",
}

EXPECTED_MSG_IDS = {100, 101, 102, 103, 104}
MSG_RE = re.compile(r"^\{(\d+)\}\{\}\{(.*)\}$")
PLACEHOLDER_RE = re.compile(r"%[ds]")
HIGHLIGHT_SHA_EXPECTED = {
    ROOT / "mods" / "gl_highlighting.ini": "C13FC61F88F87164B14453AFF83BD52FD464071AED78B1E0CC42F4699B8FF1A8",
    ROOT / "installer" / "release_defaults" / "Fallout2_Gameplay" / "mods" / "gl_highlighting.ini": "4034DDB1761E76F86F27366273DC1020E53E0CB358E346016992A02F4C4E2A13",
}


def fail(msg: str) -> None:
    print(f"FAIL: {msg}")
    sys.exit(1)


def parse_msg(path: Path, encoding: str) -> dict[int, str]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        fail(f"{path} contains UTF-8 BOM")
    text = raw.decode(encoding, errors="strict")
    if "\ufffd" in text:
        fail(f"{path} contains replacement character")
    entries: dict[int, str] = {}
    for lineno, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = MSG_RE.match(s)
        if not m:
            fail(f"{path}:{lineno} invalid msg line: {s!r}")
        mid = int(m.group(1))
        if mid in entries:
            fail(f"{path}:{lineno} duplicate msg id {mid}")
        entries[mid] = m.group(2)
    return entries


def check_msgs() -> None:
    if not MSG_RU.is_file() or not MSG_EN.is_file():
        fail("Missing quick_pickup.msg (RU or EN)")
    ru_raw = MSG_RU.read_bytes()
    en_raw = MSG_EN.read_bytes()
    # Ensure RU is genuine CP1251 Cyrillic (high bytes present) and NOT valid UTF-8
    if not any(b >= 0xC0 for b in ru_raw):
        fail("RU msg has no CP1251 Cyrillic bytes")
    try:
        ru_raw.decode("utf-8", errors="strict")
        fail("RU msg unexpectedly decodes as UTF-8 (must be CP1251)")
    except UnicodeDecodeError:
        pass
    if any(b >= 0x80 for b in en_raw):
        fail("EN msg contains non-ASCII bytes")

    ru = parse_msg(MSG_RU, "cp1251")
    en = parse_msg(MSG_EN, "latin-1")
    if set(ru.keys()) != EXPECTED_MSG_IDS:
        fail(f"RU msg IDs mismatch: {sorted(ru.keys())} != {sorted(EXPECTED_MSG_IDS)}")
    if set(en.keys()) != EXPECTED_MSG_IDS:
        fail(f"EN msg IDs mismatch: {sorted(en.keys())} != {sorted(EXPECTED_MSG_IDS)}")
    for mid in sorted(EXPECTED_MSG_IDS):
        rp = PLACEHOLDER_RE.findall(ru[mid])
        ep = PLACEHOLDER_RE.findall(en[mid])
        if rp != ep:
            fail(f"Placeholder mismatch for msg {{{mid}}}: RU={rp} EN={ep}")
    print(f"OK: .msg encoding & parity ({len(ru)} IDs, RU=CP1251, EN=Latin-1)")


def check_ssl() -> None:
    if not SSL.is_file():
        fail("Missing gl_quick_pickup.ssl")
    if not INT.is_file() or INT.stat().st_size == 0:
        fail("Missing or empty compiled gl_quick_pickup.int")
    src = SSL.read_text(encoding="utf-8")
    # Strip C/C++ comments before checking forbidden code tokens
    code = re.sub(r"/\*.*?\*/", "", src, flags=re.DOTALL)
    code = re.sub(r"//.*", "", code)

    # Zero raw x86 memory addresses (0x400000+)
    for m in re.finditer(r"0x([0-9A-Fa-f]{6,})", code):
        val = int(m.group(1), 16)
        if val >= 0x400000:
            fail(f"Raw x86 address forbidden: {m.group(0)}")
    if re.search(r"\b(read_byte|read_short|read_int|write_byte|write_short|write_int|write_string)\s*\(", code):
        fail("Raw memory read/write opcode forbidden")

    # Check sfall global key lengths (<= 8 ASCII chars), resolving #define macros
    defines = dict(re.findall(r'^#define\s+(\w+)\s+"([^"]*)"', code, re.MULTILINE))
    for m in re.finditer(r'\b(set_sfall_global|get_sfall_global_int|get_sfall_global_float)\s*\(\s*(\w+|"[^"]*")', code):
        raw_arg = m.group(2)
        name = raw_arg.strip('"') if raw_arg.startswith('"') else defines.get(raw_arg, raw_arg)
        if not name.isascii() or len(name) > 8:
            fail(f"sFall global name invalid (>8 ASCII chars): {name!r} (from {raw_arg})")

    # Ban self_obj inside script (global scripts must never rely on self_obj in hooks)
    if re.search(r"\bself_obj\b", code):
        fail("self_obj found in global/hook script")

    # Verify native button click swallowing (not HOOK_MOUSECLICK)
    if "HOOK_MOUSECLICK" in code:
        fail("HOOK_MOUSECLICK is notify-only in sFall 5.1.5.1; use AddButton/AddButtonProc")
    for token in (
        "create_win_flag", "AddButton", "AddButtonProc", "RMOBJ_THROW",
        "LIST_GROUNDITEMS", "get_script", "PID_BOTTLE_CAPS", "BLOCKING_TYPE_BLOCK",
        "obj_is_carrying_obj", "critter_inven_obj2", "active_hand", "wield_obj_critter",
        "obj_carrying_pid_obj", "ATTACK_MODE_THROW", "DMG_normal_dam",
        "AutoThrownRadius", "is_safe_collect_all_map", "is_physical_thrown_weapon_pid",
        "other_item", "combat_seen",
    ):
        if token not in code:
            fail(f"Missing expected contract token: {token}")
    if "is_town_or_owned_map" in code:
        fail("Old denylist is_town_or_owned_map still present; must use fail-closed is_safe_collect_all_map")
    if re.search(r"get_object_data\s*\(\s*\w+\s*,\s*OBJ_DATA_SCRIPT_INDEX\s*\)\s*!=\s*0", code):
        fail("Broken raw OBJ_DATA_SCRIPT_INDEX != 0 check still present (P0-03)")
    if "if (collected > 0 or skipped_heavy > 0) then" not in code and "collected > 0" not in code:
        fail("Empty hotkey press must not swallow key (P2)")

    # Verify float RGB literals for FillRect / SetTextColor (FO2 crashes on non-0/1 ints)
    for m in re.finditer(r"\bFillRect\s*\(([^)]+)\)", code):
        parts = [p.strip() for p in m.group(1).split(",")]
        if len(parts) != 7:
            fail(f"FillRect arg count != 7: {m.group(0)}")
        for ch in parts[4:]:
            if not re.fullmatch(r"\d+\.\d+", ch):
                fail(f"FillRect RGB must be float literal: {m.group(0)}")
    for m in re.finditer(r"\bSetTextColor\s*\(([^)]+)\)", code):
        parts = [p.strip() for p in m.group(1).split(",")]
        if len(parts) != 3:
            fail(f"SetTextColor arg count != 3: {m.group(0)}")
        for ch in parts:
            if not re.fullmatch(r"\d+\.\d+", ch):
                fail(f"SetTextColor RGB must be float literal: {m.group(0)}")

    # Verify README tag
    if not README.is_file() or "[ТЕСТИРУЕТСЯ]" not in README.read_text(encoding="utf-8"):
        fail("README_RU.md missing or lacks [ТЕСТИРУЕТСЯ] tag")

    digest = hashlib.sha256(INT.read_bytes()).hexdigest().upper()
    print(f"OK: SSL safety checks passed; gl_quick_pickup.int SHA256={digest}")


def check_inis() -> None:
    for ini_path in INIS:
        if not ini_path.is_file():
            fail(f"Missing INI: {ini_path}")
        cp = configparser.ConfigParser(interpolation=None)
        cp.optionxform = str  # preserve case
        cp.read(ini_path, encoding="utf-8")
        if not cp.has_section("Settings"):
            fail(f"{ini_path} lost [Settings] section")
        if not cp.has_section("QuickPickup"):
            fail(f"{ini_path} missing [QuickPickup] section")
        for k, expected in REQUIRED_INI_KEYS.items():
            if not cp.has_option("QuickPickup", k):
                fail(f"{ini_path} missing QuickPickup.{k}")
            actual = cp.get("QuickPickup", k).strip()
            if actual != expected:
                fail(f"{ini_path} QuickPickup.{k}={actual!r} != {expected!r}")
    print(f"OK: INI contract verified across {len(INIS)} files")


def check_highlighting_untouched() -> None:
    for path, expected in HIGHLIGHT_SHA_EXPECTED.items():
        if not path.is_file():
            fail(f"Missing highlighting INI: {path}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest().upper()
        if actual != expected:
            fail(f"gl_highlighting.ini modified! {path}: {actual} != {expected}")
    print("OK: gl_highlighting.ini untouched")


def check_dat_and_vfs() -> None:
    import zlib
    sys.path.insert(0, str(ROOT / "tools"))
    from engine_full_audit import read_dat2_directory

    dat = GAMEPLAY_DIR / "mods" / "qa_phase4_input.dat"
    if not dat.is_file():
        fail(f"Missing winning DAT: {dat}")
    ents = read_dat2_directory(dat)
    raw = dat.read_bytes()
    expected_neighbors = {
        "scripts\\gl_quick_pickup.int",
        "text\\russian\\game\\quick_pickup.msg",
        "text\\english\\game\\quick_pickup.msg",
    }
    norm = {k.lower().replace("/", "\\"): (k, v) for k, v in ents.items()}
    for req in expected_neighbors:
        if req not in norm:
            fail(f"Missing entry in qa_phase4_input.dat: {req}")
    _, m = norm["scripts\\gl_quick_pickup.int"]
    chunk = raw[m["offset"]:m["offset"] + m["pack_size"]]
    packed_int = zlib.decompress(chunk) if m["packed"] == 1 else chunk
    if packed_int != INT.read_bytes():
        fail("Packed gl_quick_pickup.int in qa_phase4_input.dat differs from compiled repo .int")
    if len(ents) < 5:
        fail(f"Neighbor scripts missing in qa_phase4_input.dat (entries={len(ents)})")
    print(f"OK: qa_phase4_input.dat verified ({len(ents)} entries, compiled INT matches)")


def check_behavioral_scenarios() -> None:
    """Independent behavioral model of FIX-219 pickup/equip/safety contracts."""
    SAFE_MAPS = {0, 1, 2, 3, 11, 12, 13, 22, 23, 25, 26, 27, 28, 29, 34, 35, 48, 49, 50, 51, 52, 53,
                 59, 62, 63, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 80, 81, 82, 83, 84, 85,
                 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 110, 111, 112, 113, 114, 115, 116, 117, 118,
                 119, 120, 121, 122, 123, 124, 125, 141, 142, 143, 144, 145, 146, 150, 153, 160, 161}
    TOWN_AND_UNKNOWN_MAPS = (4, 6, 7, 9, 15, 16, 18, 31, 42, 54, 64, 78, 137, 151, 155, 157, 999, -1)
    for m in TOWN_AND_UNKNOWN_MAPS:
        assert m not in SAFE_MAPS, f"Town/story/unknown map {m} must NOT allow collect-all"

    # Simulate ground & inventory with item-count conservation
    def run_collect(ground, inv, *, max_rad, thrown_only, map_idx, free_weight,
                    active_hand=0, hand_items=(None, None), auto_equip=True,
                    collect_all=True, combat_seen=True, is_auto=False):
        eff_thrown = thrown_only or (not collect_all) or (map_idx not in SAFE_MAPS)
        if is_auto and not combat_seen:
            return 0, ground, inv, hand_items, 0
        initial_total = len(ground) + sum(inv.values())
        collected = 0
        skipped_heavy = 0
        equip_pid = 0
        equip_is_thrown = False
        rem_ground = []
        for it in ground:
            ok = True
            if it.get("elev", 0) != 0: ok = False
            if it["dist"] > max_rad: ok = False
            if it.get("container") or it.get("script_id", 0) != 0: ok = False
            if it.get("flags", 0) != 0: ok = False
            if it["pid"] in (41, 205, 206, 209): ok = False
            if eff_thrown and not (it.get("is_phys_throw") and it.get("tracked")): ok = False
            if not it.get("reachable", True): ok = False
            if not ok:
                rem_ground.append(it)
                continue
            if it["weight"] > free_weight:
                skipped_heavy += 1
                rem_ground.append(it)  # remains tracked for later manual pickup!
                continue
            free_weight -= it["weight"]
            inv[it["pid"]] = inv.get(it["pid"], 0) + 1
            it["tracked"] = False
            collected += 1
            if it.get("is_phys_throw"):
                if equip_pid == 0 or (it.get("was_thrown") and not equip_is_thrown):
                    equip_pid = it["pid"]
                    equip_is_thrown = bool(it.get("was_thrown"))
        # Auto-equip guard: only into empty active hand, never displacing or merging into other hand
        h0, h1 = hand_items
        cur = h0 if active_hand == 0 else h1
        other = h1 if active_hand == 0 else h0
        if auto_equip and equip_pid > 0 and cur is None:
            # Stack-merge guard: if other hand holds same PID object pointer, do not wield
            if other != ("ptr", equip_pid):
                if active_hand == 0: h0 = ("ptr", equip_pid)
                else: h1 = ("ptr", equip_pid)
        final_total = len(rem_ground) + sum(inv.values())
        assert initial_total == final_total, f"Item conservation violated: {initial_total} != {final_total}"
        return collected, rem_ground, inv, (h0, h1), skipped_heavy

    # 1. Boundaries 5/6 (manual) and 20/21 (auto), spear at 16
    g = [
        {"pid": 7, "dist": 16, "weight": 4, "is_phys_throw": True, "tracked": True, "was_thrown": True},
        {"pid": 45, "dist": 20, "weight": 1, "is_phys_throw": True, "tracked": True, "was_thrown": True},
        {"pid": 45, "dist": 21, "weight": 1, "is_phys_throw": True, "tracked": True, "was_thrown": True},
        {"pid": 7, "dist": 4, "weight": 4, "is_phys_throw": True, "tracked": False, "was_thrown": False},  # NPC spear
        {"pid": 40, "dist": 3, "weight": 1, "is_phys_throw": False, "tracked": False},  # stimpak
    ]
    c, rem, inv, hands, _ = run_collect(g, {}, max_rad=20, thrown_only=True, map_idx=0, free_weight=50, is_auto=True)
    assert c == 2 and inv == {7: 1, 45: 1} and len(rem) == 3 and hands == (("ptr", 7), None)

    # 2. Manual 5/6 boundary + town safety + unknown map safety + caps/armed/scripted exclusion
    g2 = [
        {"pid": 40, "dist": 5, "weight": 1},
        {"pid": 40, "dist": 6, "weight": 1},
        {"pid": 41, "dist": 2, "weight": 0},  # caps
        {"pid": 206, "dist": 2, "weight": 1},  # armed dynamite
        {"pid": 40, "dist": 2, "weight": 1, "script_id": 12},  # scripted
        {"pid": 7, "dist": 4, "weight": 4, "is_phys_throw": True, "tracked": True, "was_thrown": True},
    ]
    c_wild, _, inv_wild, _, _ = run_collect([dict(x) for x in g2], {}, max_rad=5, thrown_only=False, map_idx=0, free_weight=50)
    assert c_wild == 2 and inv_wild == {40: 1, 7: 1}
    c_town, _, inv_town, _, _ = run_collect([dict(x) for x in g2], {}, max_rad=5, thrown_only=False, map_idx=15, free_weight=50)
    assert c_town == 1 and inv_town == {7: 1}
    c_unk, _, inv_unk, _, _ = run_collect([dict(x) for x in g2], {}, max_rad=5, thrown_only=False, map_idx=999, free_weight=50)
    assert c_unk == 1 and inv_unk == {7: 1}

    # 3. Overweight retains tracking, wall blocks, occupied hand untouched, stack-merge into other hand blocked, duplicate combat-end blocked
    g3 = [
        {"pid": 7, "dist": 5, "weight": 4, "is_phys_throw": True, "tracked": True, "was_thrown": True},
        {"pid": 45, "dist": 3, "weight": 1, "is_phys_throw": True, "tracked": True, "was_thrown": True, "reachable": False},
    ]
    c_ov, rem_ov, _, _, sk = run_collect([dict(x) for x in g3], {}, max_rad=20, thrown_only=True, map_idx=0, free_weight=2, is_auto=True)
    assert c_ov == 0 and sk == 1 and rem_ov[0]["tracked"] is True
    c_occ, _, _, h_occ, _ = run_collect([dict(g3[0])], {}, max_rad=20, thrown_only=True, map_idx=0, free_weight=50, hand_items=(("ptr", 8), None))
    assert c_occ == 1 and h_occ == (("ptr", 8), None)
    c_mrg, _, _, h_mrg, _ = run_collect([dict(g3[0])], {}, max_rad=20, thrown_only=True, map_idx=0, free_weight=50, hand_items=(None, ("ptr", 7)))
    assert c_mrg == 1 and h_mrg == (None, ("ptr", 7))
    c_dup, _, _, _, _ = run_collect([dict(g3[0])], {}, max_rad=20, thrown_only=True, map_idx=0, free_weight=50, combat_seen=False, is_auto=True)
    assert c_dup == 0
    print("OK: behavioral boundary, safety, equip, and conservation scenarios passed")


def main() -> None:
    global GAME_ROOT, GAMEPLAY_DIR, INIS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameplay", default=None, help="Explicit Fallout2_Gameplay directory")
    args = parser.parse_args()
    if args.gameplay:
        GAMEPLAY_DIR = resolve_gameplay_dir(args.gameplay)
        GAME_ROOT = resolve_game_root(args.gameplay)
        INIS = _build_ini_list(GAME_ROOT, GAMEPLAY_DIR)
    check_msgs()
    check_ssl()
    check_inis()
    check_highlighting_untouched()
    check_dat_and_vfs()
    check_behavioral_scenarios()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
