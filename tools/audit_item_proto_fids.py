# -*- coding: utf-8 -*-
"""Audit item prototype ground FID (type 0 = items.lst) and inventory FID (type 7 = inven.lst).

Fixed from legacy check that erroneously checked g_type == 2 (scenery) instead of 0 (items).
"""
from __future__ import annotations

import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import engine_full_audit as efa

GAME_ROOT = r"E:\Games\Fallout2_Ultimate"
OBJ_TYPE_ITEM = 0
OBJ_TYPE_INVEN = 7


def check_item_pro(data: bytes, items_len: int, inven_len: int) -> tuple[bool, bool, str]:
    """Return (ground_ok, inven_ok, detail)."""
    if not data or len(data) < 0x38:
        return False, False, "proto too short"
    ground_fid = struct.unpack(">I", data[0x08:0x0C])[0]
    g_type = (ground_fid >> 24) & 0xFF
    g_id = ground_fid & 0x0FFF

    inven_fid = struct.unpack(">I", data[0x34:0x38])[0]
    i_type = (inven_fid >> 24) & 0xFF
    i_id = inven_fid & 0x0FFF

    g_ok = (g_type != OBJ_TYPE_ITEM) or (g_id < items_len)
    i_ok = (inven_fid == 0xFFFFFFFF) or (i_type != OBJ_TYPE_INVEN) or (i_id < inven_len)
    detail = ""
    if not g_ok:
        detail += f"ground FID=0x{ground_fid:08X} (id={g_id} >= {items_len}) "
    if not i_ok:
        detail += f"inven FID=0x{inven_fid:08X} (id={i_id} >= {inven_len})"
    return g_ok, i_ok, detail.strip()


def run_self_test() -> None:
    ok_pro = b"\x00" * 8 + struct.pack(">I", (OBJ_TYPE_ITEM << 24) | 5) + b"\x00" * 40 + struct.pack(">I", (OBJ_TYPE_INVEN << 24) | 3) + b"\x00" * 8
    assert check_item_pro(ok_pro, 10, 10) == (True, True, "")
    bad_g = b"\x00" * 8 + struct.pack(">I", (OBJ_TYPE_ITEM << 24) | 12) + b"\x00" * 40 + struct.pack(">I", (OBJ_TYPE_INVEN << 24) | 3) + b"\x00" * 8
    assert check_item_pro(bad_g, 10, 10)[0] is False
    bad_i = b"\x00" * 8 + struct.pack(">I", (OBJ_TYPE_ITEM << 24) | 5) + b"\x00" * 40 + struct.pack(">I", (OBJ_TYPE_INVEN << 24) | 15) + b"\x00" * 8
    assert check_item_pro(bad_i, 10, 10)[1] is False
    # Scenery type 2 must NOT be misclassified as item ground FID
    scen = b"\x00" * 8 + struct.pack(">I", (2 << 24) | 999) + b"\x00" * 40 + struct.pack(">I", 0xFFFFFFFF) + b"\x00" * 8
    assert check_item_pro(scen, 10, 10) == (True, True, "")
    print("[SELF-TEST] PASS (4/4 positive+negative cases)")


def check_profile(pname: str, pdir: str) -> int:
    vfs, _, _, _ = efa.build_profile_vfs(pdir)
    items_lst = [l for l in efa.read_vfs_text(vfs[r"art\items\items.lst"])[0].splitlines() if l.strip()]
    inven_lst = [l for l in efa.read_vfs_text(vfs[r"art\inven\inven.lst"])[0].splitlines() if l.strip()]
    item_protos = sorted(k for k in vfs if k.startswith("proto\\items\\") and k.endswith(".pro"))

    oob_ground, oob_inven = [], []
    for ip in item_protos:
        info = vfs[ip]
        data = open(info["disk_path"], "rb").read() if info.get("is_disk") else efa.extract_dat2_file(info)
        g_ok, i_ok, detail = check_item_pro(data, len(items_lst), len(inven_lst))
        if not g_ok:
            oob_ground.append((ip, detail))
        if not i_ok:
            oob_inven.append((ip, detail))

    print(
        f"[{pname}] items.lst={len(items_lst)} inven.lst={len(inven_lst)} "
        f"protos={len(item_protos)} oob_ground={len(oob_ground)} oob_inven={len(oob_inven)}"
    )
    for row in (oob_ground + oob_inven)[:10]:
        print("  OOB:", row)
    return len(oob_ground) + len(oob_inven)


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
