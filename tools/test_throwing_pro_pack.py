#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for FIX-211 / FIX-212 UWE throwing .pro overlays.

Verifies:
  1. Active VFS winners and items.lst PID->filename mapping in Fallout2_Gameplay.
  2. Exact 122-byte weapon .pro size, PID header, and item type == weapon (3).
  3. Exact before->after field values for all 7 overlays (PIDs 320, 7, 280, 4, 236, 319, 383).
  4. Strict byte-level diff check: ZERO non-targeted bytes changed relative to the active VFS winner.
  5. Projectile MISC prototypes (05000006 -> knife.frm, 05000007 -> spear.frm) and art FRMs exist in VFS.
  6. Existing standalone_mods/combat_ballistics/proto/items/00000045.pro (Throwing Knife 8-12) intact.
  7. Active VFS winner for PID 522 (Wakizashi Blade) intact at DMG 8-24, AP 3/4.
  8. No stray/unexpected modified files among target PIDs in loose data/.
"""
import argparse
import hashlib
import pathlib
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _uwe_paths import REPO_ROOT, resolve_gameplay_dir
import engine_full_audit as efa

GP = resolve_gameplay_dir()
MODS_DIR = GP / "mods"
PRO_DIR = REPO_ROOT / "standalone_mods" / "combat_ballistics" / "proto" / "items"

# Field byte offsets (big-endian u32, except sound byte @ 0x38 / 0x79)
OFF_PID = 0x00
OFF_FLAGS = 0x14
OFF_FLAGS_EXT = 0x18
OFF_TYPE = 0x20
OFF_DMG_MIN = 0x3D
OFF_DMG_MAX = 0x41
OFF_DMG_TYPE = 0x45
OFF_R1 = 0x49
OFF_R2 = 0x4D
OFF_PROJ = 0x51
OFF_MIN_ST = 0x55
OFF_AP1 = 0x59
OFF_AP2 = 0x5D
OFF_PERK = 0x65

# Expected exact contract for each of the 7 overlays
# (pid, filename, expected_winner, before_fields, after_fields, allowed_u32_offsets)
EXPECTATIONS = [
    (
        320, "00000320.pro", "master.dat",
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 2, OFF_R2: 8,  OFF_PROJ: 0x05000007, OFF_MIN_ST: 4, OFF_AP1: 4, OFF_AP2: 6, OFF_DMG_MIN: 2, OFF_DMG_MAX: 4},
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 2, OFF_R2: 14, OFF_PROJ: 0x05000007, OFF_MIN_ST: 4, OFF_AP1: 4, OFF_AP2: 6, OFF_DMG_MIN: 2, OFF_DMG_MAX: 4},
        {OFF_R2},
    ),
    (
        7, "00000013.pro", "rpu_y_ecco.dat",
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 2, OFF_R2: 8,  OFF_PROJ: 0x05000007, OFF_MIN_ST: 4, OFF_AP1: 4, OFF_AP2: 5, OFF_DMG_MIN: 3, OFF_DMG_MAX: 10},
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 2, OFF_R2: 16, OFF_PROJ: 0x05000007, OFF_MIN_ST: 4, OFF_AP1: 4, OFF_AP2: 5, OFF_DMG_MIN: 3, OFF_DMG_MAX: 10},
        {OFF_R2},
    ),
    (
        280, "00000280.pro", "rpu_y_ecco.dat",
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 2, OFF_R2: 8,  OFF_PROJ: 0x05000007, OFF_MIN_ST: 4, OFF_AP1: 4, OFF_AP2: 5, OFF_DMG_MIN: 6, OFF_DMG_MAX: 12},
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 2, OFF_R2: 16, OFF_PROJ: 0x05000007, OFF_MIN_ST: 4, OFF_AP1: 4, OFF_AP2: 5, OFF_DMG_MIN: 6, OFF_DMG_MAX: 12},
        {OFF_R2},
    ),
    (
        4, "00000012.pro", "rpu_y_ecco.dat",
        {OFF_FLAGS_EXT: 0x00000043, OFF_R1: 1, OFF_R2: 1,  OFF_PROJ: 0xFFFFFFFF, OFF_MIN_ST: 2, OFF_AP1: 3, OFF_AP2: 4, OFF_DMG_MIN: 2, OFF_DMG_MAX: 6},
        {OFF_FLAGS_EXT: 0x00000054, OFF_R1: 1, OFF_R2: 10, OFF_PROJ: 0x05000006, OFF_MIN_ST: 2, OFF_AP1: 3, OFF_AP2: 5, OFF_DMG_MIN: 2, OFF_DMG_MAX: 6},
        {OFF_FLAGS_EXT, OFF_R2, OFF_PROJ, OFF_AP2},
    ),
    (
        236, "00000236.pro", "rpu_y_ecco.dat",
        {OFF_FLAGS_EXT: 0x0000A043, OFF_R1: 1, OFF_R2: 1,  OFF_PROJ: 0xFFFFFFFF, OFF_MIN_ST: 2, OFF_AP1: 3, OFF_AP2: 4, OFF_DMG_MIN: 5, OFF_DMG_MAX: 12},
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 1, OFF_R2: 10, OFF_PROJ: 0x05000006, OFF_MIN_ST: 2, OFF_AP1: 3, OFF_AP2: 5, OFF_DMG_MIN: 5, OFF_DMG_MAX: 12},
        {OFF_FLAGS_EXT, OFF_R2, OFF_PROJ, OFF_AP2},
    ),
    (
        319, "00000319.pro", "master.dat",
        {OFF_FLAGS_EXT: 0x0000A043, OFF_R1: 1, OFF_R2: 1, OFF_PROJ: 0xFFFFFFFF, OFF_MIN_ST: 1, OFF_AP1: 3, OFF_AP2: 3, OFF_DMG_MIN: 2, OFF_DMG_MAX: 5},
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 1, OFF_R2: 8, OFF_PROJ: 0x05000006, OFF_MIN_ST: 1, OFF_AP1: 3, OFF_AP2: 4, OFF_DMG_MIN: 2, OFF_DMG_MAX: 5},
        {OFF_FLAGS_EXT, OFF_R2, OFF_PROJ, OFF_AP2},
    ),
    (
        383, "00000383.pro", "master.dat",
        {OFF_FLAGS_EXT: 0x0000A043, OFF_R1: 1, OFF_R2: 1, OFF_PROJ: 0xFFFFFFFF, OFF_MIN_ST: 1, OFF_AP1: 3, OFF_AP2: 3, OFF_DMG_MIN: 1, OFF_DMG_MAX: 4},
        {OFF_FLAGS_EXT: 0x0000A054, OFF_R1: 1, OFF_R2: 8, OFF_PROJ: 0x05000006, OFF_MIN_ST: 1, OFF_AP1: 3, OFF_AP2: 4, OFF_DMG_MIN: 1, OFF_DMG_MAX: 4},
        {OFF_FLAGS_EXT, OFF_R2, OFF_PROJ, OFF_AP2},
    ),
]


def u32(buf, off):
    return struct.unpack(">I", buf[off : off + 4])[0]


def load_vfs_layers():
    """Load real effective VFS order: base DATs -> patch*.dat -> mods_order.txt."""
    order_lines = (MODS_DIR / "mods_order.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    order = [l.strip() for l in order_lines if l.strip() and not l.strip().startswith(";")]
    layers = []
    # Base archives in FO2 load order (match case-insensitively on Windows).
    for fn in ["master.dat", "critter.dat", "sfall.dat"]:
        p = GP / fn
        if p.exists():
            layers.append((fn, efa.read_dat2_directory(str(p)), None))
    # Dynamically include all root patchNNN.dat archives in ascending order (never hardcode patch099 only).
    patches = sorted(
        (p for p in GP.iterdir() if p.is_file() and p.suffix.lower() == ".dat" and p.name.lower().startswith("patch")),
        key=lambda x: x.name.lower(),
    )
    for p in patches:
        layers.append((p.name, efa.read_dat2_directory(str(p)), None))
    for m in order:
        mp = MODS_DIR / m
        if mp.is_file() and mp.suffix.lower() == ".dat":
            layers.append((m, efa.read_dat2_directory(str(mp)), None))
        elif mp.is_dir():
            layers.append((m, None, mp))
    return layers, order


def get_vfs(layers, rel):
    key = rel.replace("/", "\\").lower()
    win = None
    for name, d, dp in layers:
        if d is not None:
            if key in d:
                win = (name, efa.extract_dat2_file(d[key]))
        else:
            fp = dp / rel
            if fp.is_file():
                win = (name, fp.read_bytes())
    return win


def main():
    global GP, MODS_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameplay", default=None, help="Explicit Fallout2_Gameplay path")
    args = parser.parse_args()
    GP = resolve_gameplay_dir(args.gameplay)
    MODS_DIR = GP / "mods"

    active_layers, order = load_vfs_layers()
    base_layers = [
        (name, d, dp)
        for (name, d, dp) in active_layers
        if name.lower() != "combat_ballistics.dat"
    ]
    cb_active = any(m.lower() == "combat_ballistics.dat" for m in order)
    print(f"[INFO] Gameplay={GP} combat_ballistics.dat={'ACTIVE' if cb_active else 'INACTIVE'}")

    # 1. items.lst
    lst_src, lst_bytes = get_vfs(active_layers, r"proto\items\items.lst")
    assert lst_src is not None, "items.lst missing from VFS"
    items_lst = lst_bytes.decode("ascii").splitlines()
    print(f"[PASS] items.lst winner={lst_src} ({len(items_lst)} entries)")

    # 2. Loose data/proto/items safety
    loose_dir = GP / "data" / "proto" / "items"
    if loose_dir.exists():
        loose = list(loose_dir.iterdir())
        assert len(loose) == 0, f"Unexpected loose files in {loose_dir}: {loose}"
    print("[PASS] data/proto/items has 0 loose files")

    # 3. Verify projectiles & art FRMs
    misc_lst_src, misc_lst_bytes = get_vfs(active_layers, r"art\misc\misc.lst")
    misc_lst = misc_lst_bytes.decode("ascii").splitlines()
    for proj_pid, proj_file, expected_frm in [
        (0x05000006, "00000006.pro", "knife.frm"),
        (0x05000007, "00000007.pro", "spear.frm"),
    ]:
        psrc, pdata = get_vfs(active_layers, rf"proto\misc\{proj_file}")
        assert pdata is not None, f"Missing projectile {proj_file}"
        assert u32(pdata, 0x00) == proj_pid, f"Bad projectile PID header in {proj_file}"
        fid = u32(pdata, 0x08)
        art_name = misc_lst[fid & 0x0FFF].strip()
        assert art_name.lower() == expected_frm, f"{proj_file}: expected {expected_frm}, got {art_name}"
        asrc, adata = get_vfs(active_layers, rf"art\misc\{art_name}")
        assert adata is not None and len(adata) > 0, f"Missing art\\misc\\{art_name}"
        print(f"[PASS] Projectile 0x{proj_pid:08X} ({proj_file}, {psrc}) -> {art_name} ({asrc}, {len(adata)}B)")

    # 4. Split prototype verification:
    #    4A: Base layer (excluding combat_ballistics.dat) -> strict before->after diff check
    #    4B: Actually loaded active VFS layer -> verifies overlay delivery in UWE or isolation in Classic
    for pid, fn, exp_win, exp_before, exp_after, allowed_fields in EXPECTATIONS:
        assert items_lst[pid - 1].strip().lower() == fn.lower(), (
            f"PID {pid} maps to {items_lst[pid-1]!r}, expected {fn!r}"
        )
        wsrc, orig = get_vfs(base_layers, rf"proto\items\{fn}")
        assert wsrc == exp_win, f"PID {pid} ({fn}): base winner {wsrc} != {exp_win}"
        assert len(orig) == 122, f"PID {pid} ({fn}): base winner size {len(orig)} != 122"
        assert u32(orig, OFF_PID) == pid, f"PID {pid}: header PID mismatch"
        assert u32(orig, OFF_TYPE) == 3, f"PID {pid}: item type != weapon (3)"
        assert u32(orig, OFF_DMG_TYPE) == 0, f"PID {pid}: dmg type != normal (0)"
        for off, val in exp_before.items():
            got = u32(orig, off)
            assert got == val, f"PID {pid} before[0x{off:02X}]={got:#x} != {val:#x}"

        out_path = PRO_DIR / fn
        assert out_path.is_file(), f"Missing overlay file: {out_path}"
        new = out_path.read_bytes()
        assert len(new) == 122, f"PID {pid} overlay size {len(new)} != 122"
        assert u32(new, OFF_PID) == pid, f"PID {pid} overlay header PID mismatch"
        assert u32(new, OFF_TYPE) == 3, f"PID {pid} overlay item type != weapon (3)"
        for off, val in exp_after.items():
            got = u32(new, off)
            assert got == val, f"PID {pid} after[0x{off:02X}]={got:#x} != {val:#x}"

        allowed_bytes = set()
        for off in allowed_fields:
            allowed_bytes.update(range(off, off + 4))
        changed_bytes = {i for i in range(122) if orig[i] != new[i]}
        unexpected = changed_bytes - allowed_bytes
        assert not unexpected, f"PID {pid} ({fn}): unexpected byte diffs at {sorted(unexpected)}"

        act_src, act_bytes = get_vfs(active_layers, rf"proto\items\{fn}")
        if cb_active:
            assert act_src.lower() == "combat_ballistics.dat", (
                f"PID {pid} ({fn}): active winner {act_src} != combat_ballistics.dat"
            )
            assert act_bytes == new, f"PID {pid} ({fn}): active loaded bytes differ from repo overlay"
        else:
            assert act_src == exp_win and act_bytes == orig, (
                f"PID {pid} ({fn}): Classic isolation broken (active={act_src})"
            )

        sha_before = hashlib.sha256(orig).hexdigest()[:12]
        sha_after = hashlib.sha256(new).hexdigest()[:12]
        print(
            f"[PASS] PID {pid:3d} ({fn}) base={wsrc} active={act_src} "
            f"fe=0x{u32(orig, OFF_FLAGS_EXT):08X}->0x{u32(new, OFF_FLAGS_EXT):08X} "
            f"r={u32(orig, OFF_R1)}/{u32(orig, OFF_R2)}->{u32(new, OFF_R1)}/{u32(new, OFF_R2)} "
            f"ap={u32(orig, OFF_AP1)}/{u32(orig, OFF_AP2)}->{u32(new, OFF_AP1)}/{u32(new, OFF_AP2)} "
            f"proj=0x{u32(orig, OFF_PROJ):08X}->0x{u32(new, OFF_PROJ):08X} "
            f"sha={sha_before}->{sha_after} diff_bytes={sorted(changed_bytes)}"
        )

    # 4B: Verify all 16 repo overlays match active layer when combat_ballistics.dat is active
    if cb_active:
        all_pros = sorted(PRO_DIR.glob("*.pro"))
        assert len(all_pros) == 16, f"Expected 16 .pro overlays in {PRO_DIR}, got {len(all_pros)}"
        for p in all_pros:
            asrc, abytes = get_vfs(active_layers, rf"proto\items\{p.name}")
            assert asrc and asrc.lower() == "combat_ballistics.dat", f"{p.name}: active winner {asrc}"
            assert abytes == p.read_bytes(), f"{p.name}: active DAT bytes differ from {p}"
        print(f"[PASS] Active layer: 16/16 combat_ballistics.dat .pro overlays match repo")

    layers = active_layers

    # 5. Verify PID 45 existing overlay intact (DMG 8-12, r1/r2=22/0, ap=5/0, proj=05000006)
    p45 = PRO_DIR / "00000045.pro"
    assert p45.is_file(), "Existing 00000045.pro missing!"
    b45 = p45.read_bytes()
    assert len(b45) == 122
    assert u32(b45, OFF_PID) == 45
    assert (u32(b45, OFF_DMG_MIN), u32(b45, OFF_DMG_MAX)) == (8, 12)
    assert (u32(b45, OFF_R1), u32(b45, OFF_R2)) == (22, 0)
    assert (u32(b45, OFF_AP1), u32(b45, OFF_AP2)) == (5, 0)
    assert u32(b45, OFF_PROJ) == 0x05000006
    sha45 = hashlib.sha256(b45).hexdigest()
    assert sha45 == "7614c704123109a3889398b4942f8adf4e63feaef26e25eafd2e0622b0631381", f"00000045.pro hash changed: {sha45}"
    print(f"[PASS] PID  45 (00000045.pro) intact: DMG 8-12, r=22/0, ap=5/0, sha={sha45[:12]}")

    # 6. Verify PID 522 Wakizashi Blade winner intact (8-24, AP 3/4)
    wsrc522, b522 = get_vfs(layers, r"proto\items\00000522.pro")
    assert wsrc522 == "rpu_y_ecco.dat" and len(b522) == 122
    assert (u32(b522, OFF_DMG_MIN), u32(b522, OFF_DMG_MAX)) == (8, 24)
    assert (u32(b522, OFF_AP1), u32(b522, OFF_AP2)) == (3, 4)
    print(f"[PASS] PID 522 (00000522.pro, {wsrc522}) intact: DMG 8-24, ap=3/4, perk={u32(b522, OFF_PERK)}")

    print("\nALL THROWING PRO PACK CHECKS PASSED (7 overlays + 2 projectiles + PID 45 + PID 522).")


if __name__ == "__main__":
    main()
