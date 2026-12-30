# -*- coding: utf-8 -*-
"""Audit MAP script assignments and PRO script IDs across Fallout2_Gameplay and Fallout2_HD.

Verified binary layout (comparative fallout2-ce proto.cc:1665-1731, map.cc:952-968,1761-1773):
  - PRO SID (big-endian int32):
      item(0), critter(1), scenery(2), wall(3): offset 0x1C
      tile(4): offset 0x14
      misc(5): no SID field
    Positive SID lower 24 bits (sid & 0xFFFFFF) is 1-based index into scripts/scripts.lst.
  - MAP script blocks: 5 groups (system, spatial, time, item, critter), blocks of 16 entries.
    Each entry stores scriptIndex at +0x24 (1-based index into scripts/scripts.lst).
"""
from __future__ import annotations

import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from engine_full_audit import build_profile_vfs, extract_dat2_file, read_vfs_text

GAME_ROOT = r"E:\Games\Fallout2_Ultimate"
SCRIPT_ENTRY_BYTES = (64, 72, 68, 64, 64)  # groups 0..4 (system, spatial, time, item, critter)


def read_vfs_bytes(info: dict) -> bytes:
    if info.get("is_disk"):
        with open(info["disk_path"], "rb") as f:
            return f.read()
    return extract_dat2_file(info)


def parse_scripts_lst(txt: str) -> list[str]:
    out = []
    for line in txt.splitlines():
        s = line.strip()
        if not s or s.startswith(";"):
            continue
        name = s.split()[0].lower()
        if not name.endswith(".int"):
            name += ".int"
        out.append(name)
    return out


def pro_sid_offset(pro_pid_type: int) -> int | None:
    if pro_pid_type in (0, 1, 2, 3):
        return 0x1C
    if pro_pid_type == 4:
        return 0x14
    return None


def check_pro_bytes(data: bytes, scripts_lst: list[str], int_names: set[str]) -> tuple[str, int]:
    """Return (status, sid): status in {'none', 'ok', 'invalid_len', 'oob_sid', 'missing_int'}."""
    if len(data) < 4:
        return "invalid_len", -1
    pid = struct.unpack(">I", data[0:4])[0]
    ptype = (pid >> 24) & 0xFF
    off = pro_sid_offset(ptype)
    if off is None:
        return "none", -1
    if len(data) < off + 4:
        return "invalid_len", -1
    sid = struct.unpack(">i", data[off:off + 4])[0]
    if sid <= 0:
        return "none", sid
    idx1 = sid & 0xFFFFFF
    if idx1 < 1 or idx1 > len(scripts_lst):
        return "oob_sid", sid
    sname = scripts_lst[idx1 - 1]
    if sname not in int_names:
        return "missing_int", sid
    return "ok", sid


def check_map_bytes(data: bytes, scripts_lst: list[str], int_names: set[str]) -> tuple[bool, int, int, list[str]]:
    """Validate MAP header version (19/20) and header scriptIndex at +0x24 (1-based into scripts.lst)."""
    if len(data) < 0xEC:
        return False, 0, 1, ["map smaller than 236-byte header"]
    ver, = struct.unpack(">I", data[0:4])
    if ver not in (19, 20):
        return False, 0, 1, [f"unexpected map version {ver}"]
    sidx1, = struct.unpack(">i", data[0x24:0x28])
    if sidx1 < 0:
        return False, 0, 1, [f"negative map scriptIndex {sidx1}"]
    if sidx1 == 0:
        return True, 0, 0, []
    if sidx1 > len(scripts_lst):
        return False, 1, 1, [f"OOB map scriptIndex {sidx1} > {len(scripts_lst)}"]
    sname = scripts_lst[sidx1 - 1]
    if sname not in int_names:
        return False, 1, 1, [f"missing map script {sname} (index {sidx1})"]
    return True, 1, 0, []


def run_self_test() -> None:
    dummy_lst = ["ok_scr.int", "miss_scr.int"]
    dummy_ints = {"ok_scr.int"}
    # Valid item PRO (type 0) with SID 0x04000001 -> ok_scr.int
    ok_pro = struct.pack(">I", 0x00000001) + b"\x00" * 0x18 + struct.pack(">i", 0x04000001) + b"\x00" * 16
    assert check_pro_bytes(ok_pro, dummy_lst, dummy_ints)[0] == "ok"
    # Out-of-bounds SID
    oob_pro = struct.pack(">I", 0x00000001) + b"\x00" * 0x18 + struct.pack(">i", 0x04000099) + b"\x00" * 16
    assert check_pro_bytes(oob_pro, dummy_lst, dummy_ints)[0] == "oob_sid"
    # Missing INT
    miss_pro = struct.pack(">I", 0x00000001) + b"\x00" * 0x18 + struct.pack(">i", 0x04000002) + b"\x00" * 16
    assert check_pro_bytes(miss_pro, dummy_lst, dummy_ints)[0] == "missing_int"
    # Tile PRO (type 4) uses 0x14
    tile_pro = struct.pack(">I", 0x04000001) + b"\x00" * 0x10 + struct.pack(">i", 0x03000001) + b"\x00" * 16
    assert check_pro_bytes(tile_pro, dummy_lst, dummy_ints)[0] == "ok"
    # Misc PRO (type 5) has no SID
    misc_pro = struct.pack(">I", 0x05000001) + b"\x00" * 40
    assert check_pro_bytes(misc_pro, dummy_lst, dummy_ints)[0] == "none"
    # MAP negative/positive tests (header version 20, scriptIndex at +0x24)
    assert not check_map_bytes(b"\x00" * 120, dummy_lst, dummy_ints)[0]
    ok_map = struct.pack(">I", 20) + b"\x00" * 0x20 + struct.pack(">i", 1) + b"\x00" * (0xEC - 0x28)
    assert check_map_bytes(ok_map, dummy_lst, dummy_ints)[:3] == (True, 1, 0)
    bad_map = struct.pack(">I", 20) + b"\x00" * 0x20 + struct.pack(">i", 99) + b"\x00" * (0xEC - 0x28)
    assert check_map_bytes(bad_map, dummy_lst, dummy_ints)[0] is False
    miss_map = struct.pack(">I", 20) + b"\x00" * 0x20 + struct.pack(">i", 2) + b"\x00" * (0xEC - 0x28)
    assert check_map_bytes(miss_map, dummy_lst, dummy_ints)[0] is False
    print("[SELF-TEST] PASS (9/9 positive+negative cases)")


def check_profile(pname: str, pdir: str) -> int:
    vfs, _, _, _ = build_profile_vfs(pdir)
    slst_txt, _ = read_vfs_text(vfs[r"scripts\scripts.lst"])
    scripts_lst = parse_scripts_lst(slst_txt)
    int_names = {os.path.basename(k).lower() for k in vfs if k.startswith("scripts\\") and k.endswith(".int")}

    pro_files = sorted(k for k in vfs if k.startswith("proto\\") and k.endswith(".pro"))
    pro_pos = 0
    pro_reserved = []
    pro_bad = []
    for pk in pro_files:
        st, sid = check_pro_bytes(read_vfs_bytes(vfs[pk]), scripts_lst, int_names)
        if st == "ok":
            pro_pos += 1
        elif st == "missing_int" and scripts_lst[(sid & 0xFFFFFF) - 1] == "reserved.int":
            pro_pos += 1
            pro_reserved.append((pk, sid & 0xFFFFFF))
        elif st != "none":
            pro_bad.append((pk, st, sid))

    map_files = sorted(k for k in vfs if k.startswith("maps\\") and k.endswith(".map"))
    maps_ok = 0
    maps_with_refs = 0
    map_bad = []
    for mk in map_files:
        ok, refs, bad, samples = check_map_bytes(read_vfs_bytes(vfs[mk]), scripts_lst, int_names)
        if ok and bad == 0:
            maps_ok += 1
        else:
            map_bad.append((mk, bad, samples))
        if refs > 0:
            maps_with_refs += 1

    print(
        f"[{pname}] scripts.lst={len(scripts_lst)} ints={len(int_names)} | "
        f"PRO total={len(pro_files)} positive_SID={pro_pos} reserved_slot={len(pro_reserved)} bad={len(pro_bad)} | "
        f"MAP total={len(map_files)} valid={maps_ok} with_script_refs={maps_with_refs} bad={len(map_bad)}"
    )
    if pro_reserved:
        print("  NOTE reserved.int PRO slot(s):", pro_reserved)
    for row in pro_bad[:10]:
        print("  PRO BAD:", row)
    for row in map_bad[:10]:
        print("  MAP BAD:", row)
    return len(pro_bad) + len(map_bad)


def main() -> int:
    run_self_test()
    if "--self-test" in sys.argv:
        return 0
    errs = 0
    for pname in ("Fallout2_Gameplay", "Fallout2_HD"):
        pdir = os.path.join(GAME_ROOT, pname)
        if os.path.isdir(pdir):
            errs += check_profile(pname, pdir)
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
