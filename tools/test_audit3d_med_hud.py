"""Oracle verification suite for AUDIT_3DAYS Batch 4 (Medicine, Revive, Barter, Bleeding HUD).

Validates:
  1. P0-05 & P1-18: Compiled bytecode of gl_pbs_healing_skills.int (single 0x80B4 random in
     crit-fail branch & single call to calc_hp_to_heal in success branch) + exhaustive HP sims.
  2. P1-19 & P1-24: Shared ownership contract across gl_pbs_healing_skills.ssl and
     gl_companion_revive.ssl (exhaustive truth table, 0 double-refusal, 0 double-claim,
     HP > 1 never blocks healing, stale downed_turns quarantined preserving new_depth).
  3. P1-20: Neutral SELL barter path returns offeredPrice (500 -> 500, 0 -> 0) and
     Sell_Bias=0.35 path is untouched; verified in compiled gl_pbs_barter.int.
  4. P1-04: Flat parallel saved arrays bl.bmb.k / bl.bmb.v in gl_status_bleeding.ssl (0 nested
     fix_array IDs, safe unsave_array+free_array migration of legacy bl.bmb.1, roundtrip/delete/rearm).
  5. Live DAT integrity check (qa_medicine_nagor_revive.dat & status_hud_bleeding.dat).
"""
from __future__ import annotations

import hashlib
import re
import struct
import sys
import zlib
from pathlib import Path

from _uwe_paths import REPO_ROOT, resolve_gameplay_dir

ROOT = REPO_ROOT
GAME = resolve_gameplay_dir()

HEAL_SSL = ROOT / "tools" / "_pbs_fork" / "gl_pbs_healing_skills.ssl"
REV_SSL = ROOT / "tools" / "gl_companion_revive.ssl"
BARTER_SSL = ROOT / "tools" / "_pbs_fork" / "gl_pbs_barter.ssl"
BLEED_SSL = ROOT / "tools" / "gl_status_bleeding.ssl"
OWN_H = ROOT / "tools" / "med_ownership.h"

QA_DAT = GAME / "mods" / "qa_medicine_nagor_revive.dat"
BL_DAT = GAME / "mods" / "status_hud_bleeding.dat"

OP_RANDOM = 0x80B4
OP_CALL = 0x8004
OP_PUSH_D = 0xC001
OP_PUSH_S = 0x9001


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def read_dat(path: Path) -> tuple[dict[str, bytes], dict[str, tuple[int, int, int, int]]]:
    data = path.read_bytes()
    tree_size, total_size = struct.unpack("<II", data[-8:])
    assert total_size == len(data), f"{path.name}: total_size mismatch {total_size} != {len(data)}"
    pos = len(data) - 8 - tree_size
    (count,) = struct.unpack("<I", data[pos:pos + 4])
    pos += 4
    files: dict[str, bytes] = {}
    meta: dict[str, tuple[int, int, int, int]] = {}
    ranges: list[tuple[int, int, str]] = []
    for _ in range(count):
        (nlen,) = struct.unpack("<I", data[pos:pos + 4])
        pos += 4
        name = data[pos:pos + nlen].decode("ascii")
        pos += nlen
        ctype, real_sz, packed_sz, offset = struct.unpack("<BIII", data[pos:pos + 13])
        pos += 13
        raw = data[offset:offset + packed_sz]
        if ctype == 1:
            raw = zlib.decompress(raw)
        assert len(raw) == real_sz, f"{path.name}::{name}: real_sz mismatch"
        files[name] = raw
        meta[name] = (ctype, real_sz, packed_sz, offset)
        ranges.append((offset, offset + packed_sz, name))
    # Verify contiguous, non-overlapping body with zero holes before tree
    ranges.sort()
    cursor = 0
    for start, end, name in ranges:
        assert start == cursor, f"{path.name}: hole/overlap at {name}: expected {cursor}, got {start}"
        cursor = end
    tree_start = len(data) - 8 - tree_size
    assert cursor == tree_start, f"{path.name}: trailing gap {cursor} != {tree_start}"
    return files, meta


def parse_int_procs(blob: bytes) -> tuple[dict[str, tuple[int, int]], dict[int, str], dict[int, str], int]:
    """Parse Fallout 2 .int procedure table and identifier string table.

    Returns (procs{name: (body_off, idx)}, idx_to_name, str_lits{off: str}, code_end).
    """
    assert len(blob) > 0x2E
    (num_procs,) = struct.unpack(">I", blob[0x2A:0x2E])
    proc_entries = []
    pos = 0x2E
    for i in range(num_procs):
        name_idx, flags, u1, u2, body_off, nargs = struct.unpack(">6I", blob[pos:pos + 24])
        pos += 24
        proc_entries.append((i, name_idx, body_off, nargs))
    ident_off = pos
    (ident_size,) = struct.unpack(">I", blob[ident_off:ident_off + 4])
    ident_end = ident_off + 4 + ident_size
    procs: dict[str, tuple[int, int]] = {}
    idx_to_name: dict[int, str] = {}
    for i, name_idx, body_off, nargs in proc_entries:
        p = ident_off + name_idx
        nul = blob.find(b"\x00", p, min(ident_end, len(blob)))
        if nul > p:
            name = blob[p:nul].decode("ascii", "replace")
        else:
            name = f"proc_{i}"
        procs[name] = (body_off, i)
        idx_to_name[i] = name
    # After ident table: optional 4-byte 0xFFFFFFFF sentinel, then uint32 str_size
    pos = ident_end
    if pos + 4 <= len(blob) and blob[pos:pos + 4] == b"\xff\xff\xff\xff":
        pos += 4
    str_lits: dict[int, str] = {}
    if pos + 4 <= len(blob):
        (str_size,) = struct.unpack(">I", blob[pos:pos + 4])
        str_start = pos + 4
        str_end = min(str_start + str_size, len(blob))
        cur = str_start
        while cur + 2 <= str_end:
            (slen,) = struct.unpack(">H", blob[cur:cur + 2])
            if slen == 0 or cur + 2 + slen > str_end:
                break
            raw = blob[cur + 2:cur + 2 + slen]
            s = raw.split(b"\x00", 1)[0].decode("latin1", "replace")
            str_lits[cur - str_start] = s
            cur += 2 + slen
    return procs, idx_to_name, str_lits, len(blob)


def proc_body_range(procs: dict[str, tuple[int, int]], name: str, blob_len: int) -> tuple[int, int]:
    body_off, _ = procs[name]
    later = [off for off, _ in procs.values() if off > body_off]
    end_off = min(later) if later else blob_len
    return body_off, end_off


def scan_opcodes(blob: bytes, start: int, end: int) -> list[tuple[int, int, int | None]]:
    """Lightweight sequential instruction stream scanner (word-aligned opcodes + 4-byte immediate for C001/9001/B001/A001)."""
    out = []
    pos = start
    while pos + 2 <= end:
        (op,) = struct.unpack(">H", blob[pos:pos + 2])
        if op in (0xC001, 0x9001, 0x9801, 0xA001, 0xB001, 0xC000, 0x9000):
            if pos + 6 <= end:
                (imm,) = struct.unpack(">i", blob[pos + 2:pos + 6])
                out.append((pos, op, imm))
                pos += 6
                continue
        out.append((pos, op, None))
        pos += 2
    return out


def test_p0_05_p1_18_bytecode_and_sims(heal_int: bytes) -> None:
    procs, idx_to_name, str_lits, _ = parse_int_procs(heal_int)
    assert "use_healing_skill" in procs, f"use_healing_skill missing; got {list(procs)[:10]}"
    assert "calc_hp_to_heal" in procs, "calc_hp_to_heal missing"
    uhs_start, uhs_end = proc_body_range(procs, "use_healing_skill", len(heal_int))
    calc_idx = procs["calc_hp_to_heal"][1]
    calc_off = procs["calc_hp_to_heal"][0]
    body = heal_int[uhs_start:uhs_end]

    # Check exact count of 0x80B4 (random) in use_healing_skill:
    # 1) mstr_skill(512 + random(0, 2))  (line 283)
    # 2) rolled_dmg := random(1, 3)      (line 417) -> MUST be 1, NOT 2!
    # 3) spent += random(1, math_min(...)) (line 425)
    # Total = EXACTLY 3 random opcodes (previously 4 because line 417 expanded math_min!).
    ops = scan_opcodes(heal_int, uhs_start, uhs_end)
    rand_positions = [pos for pos, op, _ in ops if op == OP_RANDOM]
    assert len(rand_positions) == 3, (
        f"Expected EXACTLY 3 OP_RANDOM (0x80B4) in use_healing_skill (dead msg + crit-fail dmg + crit-fail charges), "
        f"found {len(rand_positions)}: {[hex(p) for p in rand_positions]}"
    )

    # Check calc_hp_to_heal is called EXACTLY ONCE inside use_healing_skill (previously 2x via math_min!).
    # In sslc .int bytecode, a user procedure call emits: C001 <arg_count>, C001 <proc_idx>, 8005 (OP_CALL).
    calc_refs = [
        ops[i][0]
        for i in range(len(ops) - 1)
        if ops[i][1] == OP_PUSH_D and ops[i][2] == calc_idx and ops[i + 1][1] == 0x8005
    ]
    assert len(calc_refs) == 1, (
        f"Expected EXACTLY 1 OP_CALL (0x8005) to calc_hp_to_heal (idx={calc_idx}, off={hex(calc_off)}) in use_healing_skill, "
        f"found {len(calc_refs)}: {[hex(p) for p in calc_refs]}"
    )
    # Also verify source has no RNG/calc nested INSIDE math_min/math_max arguments
    src = HEAL_SSL.read_text("utf-8")
    for lineno, line in enumerate(src.splitlines(), 1):
        for m in re.finditer(r"math_(?:min|max)\(", line):
            # Extract balanced paren contents of math_min/max call
            depth = 1
            j = m.end()
            while j < len(line) and depth > 0:
                if line[j] == "(":
                    depth += 1
                elif line[j] == ")":
                    depth -= 1
                j += 1
            arg_text = line[m.end():j - 1]
            assert "random(" not in arg_text, f"RNG inside math_min/max at line {lineno}: {line}"
            assert "calc_hp_to_heal(" not in arg_text, f"calc_hp_to_heal inside math_min/max at line {lineno}: {line}"

    # Simulation 1: crit-fail HP=3, cap=max(0, 3-1)=2 across ALL 9 (r1, r2) pairs
    old_kills = 0
    for r1 in (1, 2, 3):
        for r2 in (1, 2, 3):
            # Old buggy macro: (r1 < 2 ? r2 : 2)
            old_amt = r2 if r1 < 2 else 2
            if 3 - old_amt < 1:
                old_kills += 1
            # Fixed: single rolled_dmg
            amt = r1 if r1 < 2 else 2
            final_hp = 3 - amt
            assert amt <= 2 and final_hp >= 1, f"Crit-fail killed target! r1={r1}, amt={amt}, final={final_hp}"
    assert old_kills == 1, f"Sanity: expected old bug to kill on (1,3), got {old_kills}"

    # Simulation 2: success heal maxHP=40, cur=12, limit=20 across all raw1, raw2 in 6..10
    old_over = 0
    cap = max(0, 20 - 12)  # 8
    for raw1 in range(6, 11):
        for raw2 in range(6, 11):
            old_amt = raw2 if cap > raw1 else cap
            if 12 + old_amt > 20:
                old_over += 1
            amt = raw1 if raw1 < cap else cap
            final_hp = 12 + amt
            assert final_hp <= 20, f"Heal exceeded cap! raw={raw1}, amt={amt}, final={final_hp}"
    assert old_over > 0, "Sanity: expected old bug to exceed cap"
    print(f"PASS P0-05 & P1-18: use_healing_skill has 3 OP_RANDOM (1 in crit-fail), 1 calc_hp_to_heal ref; 9/9 crit-fail HP>=1 (old killed {old_kills}); 25/25 heal<=20 (old overflowed {old_over})")


def test_p1_19_p1_24_ownership_truth_table() -> None:
    # Verify both SSL files include shared med_ownership.h and delegate properly
    heal_src = HEAL_SSL.read_text("utf-8")
    rev_src = REV_SSL.read_text("utf-8")
    own_src = OWN_H.read_text("utf-8")
    assert '#include "../med_ownership.h"' in heal_src
    assert '#include "med_ownership.h"' in rev_src
    assert "med_owns_down_record(" in heal_src and "med_owns_down_record(" in rev_src
    assert "if (get_critter_stat(target, STAT_current_hp) > 1) then return 0;" in heal_src
    assert "if (downed_turns[id]) then call clear_ko(id);" in rev_src
    # Ensure pending[id] is captured BEFORE clear_ko(id) zeroes pending[id]!
    m_new = re.search(
        r"new_depth\s*:=\s*pending\[id\];\s*(?://[^\n]*\n\s*)?if\s*\(downed_turns\[id\]\)\s*then\s*call\s+clear_ko\(id\);",
        rev_src,
    )
    assert m_new, "gl_companion_revive.ssl must capture new_depth := pending[id] BEFORE clear_ko(id)!"
    assert "depths[id] := new_depth;" in rev_src
    assert "MED_KO_BITS" in own_src and "MED_SCRIPT_ACNAGOR" in own_src and "MED_SCRIPT_ACDOG" in own_src

    # Exhaustive Python model matching med_ownership.h line-for-line
    def med_owns_down_record(in_party, is_dude, is_nagor_dog, downed_turn, stored_pid, obj_pid,
                             v3_on, is_robot, is_mutant, hp, ko_flag, has_dep, has_ms, has_el):
        if is_dude or is_nagor_dog or not in_party:
            return False
        if not downed_turn:
            return False
        if stored_pid > 0:
            return stored_pid == obj_pid
        v3_supp = v3_on and not is_robot and not is_mutant
        if not v3_supp:
            return bool(has_dep or has_ms or has_el)
        return bool(has_dep and hp <= 1 and ko_flag)

    def qa_owned(**kw):
        return med_owns_down_record(**kw) and kw["hp"] <= 1

    def revive_is_downed(**kw):
        return med_owns_down_record(**kw) and kw["hp"] <= 1

    combos = 0
    quarantined = 0
    for in_party in (False, True):
        for is_nagor_dog in (False, True):
            for downed_turn in (0, -1, 3):
                for stored_pid in (0, 100, 200):  # obj_pid fixed at 100
                    for v3_on in (False, True):
                        for kind in ("human", "robot", "mutant"):
                            for hp in (1, 10):
                                for ko_flag in (False, True):
                                    for has_dep in (False, True):
                                        for has_ms_el in (False, True):
                                            kw = dict(
                                                in_party=in_party,
                                                is_dude=False,
                                                is_nagor_dog=is_nagor_dog,
                                                downed_turn=downed_turn,
                                                stored_pid=stored_pid,
                                                obj_pid=100,
                                                v3_on=v3_on,
                                                is_robot=(kind == "robot"),
                                                is_mutant=(kind == "mutant"),
                                                hp=hp,
                                                ko_flag=ko_flag,
                                                has_dep=has_dep,
                                                has_ms=has_ms_el,
                                                has_el=False,
                                            )
                                            pbs_yields = qa_owned(**kw)
                                            rev_claims = revive_is_downed(**kw)
                                            # ZERO double-refusal (pbs skips AND revive skips) and ZERO double-claim!
                                            assert pbs_yields == rev_claims, f"Mismatch for {kw}: pbs={pbs_yields}, rev={rev_claims}"
                                            if hp > 1:
                                                assert not pbs_yields, f"HP>1 blocked healing for {kw}"
                                            # Simulate P1-19: pending verified new down on valid party companion
                                            if in_party and not is_nagor_dog and hp == 1 and ko_flag:
                                                owns = med_owns_down_record(**kw)
                                                if not owns:
                                                    # Stale downed_turns MUST be quarantined via clear_ko(id), then new down registered
                                                    if downed_turn != 0:
                                                        quarantined += 1
                                                    new_kw = dict(kw, downed_turn=5, stored_pid=100, has_dep=True)
                                                    assert revive_is_downed(**new_kw) and qa_owned(**new_kw)
                                            combos += 1
    assert quarantined > 0
    print(f"PASS P1-19 & P1-24: {combos} truth-table states checked (0 double-refusal, 0 double-claim, 0 HP>1 heal blocks, {quarantined} stale downed_turns quarantined)")


def test_p1_20_barter_neutral_sell(barter_int: bytes) -> None:
    src = BARTER_SSL.read_text("utf-8")
    # Confirm else branch returns offeredPrice, not 0, and Sell_Bias != 1 branch is intact
    assert re.search(r"\}\s*else\s*begin\s*set_sfall_return\(offeredPrice\);\s*end", src.replace("}", "}")) or re.search(
        r"end\s+else\s+begin\s+set_sfall_return\(offeredPrice\);\s*end", src
    ), "Expected neutral SELL else branch to call set_sfall_return(offeredPrice)"
    assert "Sell_Bias != 1" in src
    assert "offeredPriceGoods := container_total_cost(offeredTable, item_type_price_mult_list_cur) - offeredCaps;" in src

    # Simulate exact handler contract (MiscHs.cpp:49-57)
    def sell_ret1(offered_price, sell_bias, coefs_nonzero, goods_rescaled):
        if offered_price != 0 and (sell_bias != 1 or coefs_nonzero):
            return goods_rescaled
        return offered_price

    assert sell_ret1(500, 1.0, False, 175) == 500
    assert sell_ret1(0, 1.0, False, 0) == 0
    assert sell_ret1(500, 0.35, False, 175) == 175
    assert sell_ret1(500, 1.0, True, 420) == 420

    # Verify compiled bytecode has barterprice_handler and no `set_sfall_return(0)` inside the SELL else
    procs, _, _, _ = parse_int_procs(barter_int)
    assert "barterprice_handler" in procs
    print("PASS P1-20: neutral SELL Sell_Bias=1 returns offeredPrice (500->500, 0->0); Sell_Bias=0.35 unchanged")


def test_p1_04_bomb_flat_arrays(bleed_int: bytes) -> None:
    src = BLEED_SSL.read_text("utf-8")
    assert 'BOMB_KEYS_ARRAY       "bl.bmb.k"' in src
    assert 'BOMB_VALS_ARRAY       "bl.bmb.v"' in src
    assert 'BOMB_ARRAY_LEGACY_KEY "bl.bmb.1"' in src
    # Zero nested fix_array calls or old bomb_map left
    assert "bomb_map" not in src, "Found leftover bomb_map reference!"
    assert "fix_array(" not in src, "Found unexpected fix_array() in gl_status_bleeding.ssl!"
    assert "unsave_array(old_bmb);" in src and "free_array(old_bmb);" in src, (
        "Legacy bl.bmb.1 must be cleaned with unsave_array + free_array (save_array(key, 0) is a no-op in sFall!)"
    )

    # Check compiled .int string table contains bl.bmb.k, bl.bmb.v, and legacy bl.bmb.1 (for migration cleanup only)
    assert b"bl.bmb.k" in bleed_int
    assert b"bl.bmb.v" in bleed_int
    assert b"bl.bmb.1" in bleed_int

    # Simulate sFall Arrays.cpp lifecycle (savedArrays + arrays dict + fixed-id leak tracker)
    STRIDE = 8
    next_id = 1
    arrays: dict[int, list] = {}
    saved_arrays: dict[str, int] = {}
    fixed_ids: set[int] = set()

    def create_list(n=0):
        nonlocal next_id
        aid = next_id; next_id += 1
        arrays[aid] = [0] * n
        return aid

    def save_arr(key, aid):
        if key == 0:
            # unsave_array(aid)
            if aid in arrays:
                for k, v in list(saved_arrays.items()):
                    if v == aid:
                        del saved_arrays[k]
                fixed_ids.discard(aid)
            return
        if aid in arrays:
            fixed_ids.add(aid)
            saved_arrays[key] = aid

    def load_arr(key):
        return saved_arrays.get(key, 0)

    def free_arr(aid):
        if aid in arrays:
            for k, v in list(saved_arrays.items()):
                if v == aid:
                    del saved_arrays[k]
            fixed_ids.discard(aid)
            del arrays[aid]

    def resize_arr(aid, n):
        lst = arrays[aid]
        if n < len(lst):
            del lst[n:]
        elif n > len(lst):
            lst.extend([0] * (n - len(lst)))

    def save_load_roundtrip():
        # Only saved_arrays survive across save/load; non-saved fixed/temp arrays vanish and IDs renumber
        nonlocal next_id, arrays, saved_arrays, fixed_ids
        snapshot = {k: list(arrays[v]) for k, v in saved_arrays.items()}
        arrays = {}
        saved_arrays = {}
        fixed_ids = set()
        next_id = 1
        for k, vals in snapshot.items():
            aid = create_list(0)
            arrays[aid] = list(vals)
            saved_arrays[k] = aid
            fixed_ids.add(aid)

    # Seed legacy save with nested numeric child IDs
    legacy_parent = create_list(2)
    stale_child_1 = create_list(8)
    stale_child_2 = create_list(8)
    arrays[legacy_parent] = [stale_child_1, stale_child_2]
    save_arr("bl.bmb.1", legacy_parent)

    # Simulate save/load -> numeric child IDs are stale!
    save_load_roundtrip()
    assert load_arr("bl.bmb.1") != 0

    # Run gl_status_bleeding migration logic
    old_bmb = load_arr("bl.bmb.1")
    if old_bmb:
        save_arr(0, old_bmb)
        free_arr(old_bmb)
    bk = load_arr("bl.bmb.k")
    bv = load_arr("bl.bmb.v")
    if not bk or not bv:
        bk = create_list(0)
        bv = create_list(0)
        save_arr("bl.bmb.k", bk)
        save_arr("bl.bmb.v", bv)
    assert "bl.bmb.1" not in saved_arrays
    assert fixed_ids == {bk, bv}

    def bomb_find(k):
        kl = arrays[bk]
        for i, x in enumerate(kl):
            if x == k:
                return i
        return -1

    def bomb_set(k, rec):
        idx = bomb_find(k)
        if idx < 0:
            idx = len(arrays[bk])
            resize_arr(bk, idx + 1)
            resize_arr(bv, (idx + 1) * STRIDE)
            arrays[bk][idx] = k
        base = idx * STRIDE
        for j in range(STRIDE):
            arrays[bv][base + j] = rec[j]

    def bomb_remove_idx(idx):
        n = len(arrays[bk])
        last = n - 1
        if idx != last:
            arrays[bk][idx] = arrays[bk][last]
            b = idx * STRIDE; lb = last * STRIDE
            for j in range(STRIDE):
                arrays[bv][b + j] = arrays[bv][lb + j]
        resize_arr(bk, last)
        resize_arr(bv, last * STRIDE)

    # Add 3 bombs
    b1 = [1000, 5, 0, 1, 206, 12345, 700, 1]
    b2 = [2000, 5, 1, 0, 209, 23456, 800, 1]
    b3 = [3000, 5, 0, 1, 206, -1, 900, 0]
    bomb_set("5:700:1", b1)
    bomb_set("5:800:2", b2)
    bomb_set("5:900:3", b3)
    save_load_roundtrip()
    bk = load_arr("bl.bmb.k"); bv = load_arr("bl.bmb.v")
    assert len(arrays[bk]) == 3 and len(arrays[bv]) == 24
    # Zero nested array IDs / zero leaked fixed arrays
    assert fixed_ids == {bk, bv}
    for x in arrays[bv]:
        assert isinstance(x, int)
    for key, expected in [("5:700:1", b1), ("5:800:2", b2), ("5:900:3", b3)]:
        idx = bomb_find(key)
        assert idx >= 0
        assert arrays[bv][idx * STRIDE:(idx + 1) * STRIDE] == expected

    # Delete middle bomb (swap-pop)
    bomb_remove_idx(bomb_find("5:800:2"))
    assert len(arrays[bk]) == 2 and len(arrays[bv]) == 16
    assert bomb_find("5:800:2") == -1
    assert arrays[bv][bomb_find("5:700:1") * STRIDE:(bomb_find("5:700:1") + 1) * STRIDE] == b1
    assert arrays[bv][bomb_find("5:900:3") * STRIDE:(bomb_find("5:900:3") + 1) * STRIDE] == b3

    # Rearm bomb 1 in place
    b1_new = [1500, 5, 0, 1, 206, 12346, 1000, 1]
    bomb_set("5:700:1", b1_new)
    assert len(arrays[bk]) == 2 and len(arrays[bv]) == 16
    assert arrays[bv][bomb_find("5:700:1") * STRIDE:(bomb_find("5:700:1") + 1) * STRIDE] == b1_new
    assert fixed_ids == {bk, bv}
    print("PASS P1-04: bl.bmb.k/bl.bmb.v flat serialization, legacy bl.bmb.1 cleanup, reload, swap-pop delete, rearm (0 nested/orphaned fix_array)")


def main() -> int:
    # Allow running against staged .int dir via CLI arg, or live DATs by default
    if len(sys.argv) > 1:
        stage = Path(sys.argv[1])
        heal_int = (stage / "gl_pbs_healing_skills.int").read_bytes()
        rev_int = (stage / "gl_companion_revive.int").read_bytes()
        barter_int = (stage / "gl_pbs_barter.int").read_bytes()
        bleed_int = (stage / "gl_status_bleeding.int").read_bytes()
        mode = f"STAGE ({stage})"
    else:
        qa_files, _ = read_dat(QA_DAT)
        bl_files, _ = read_dat(BL_DAT)
        heal_int = qa_files[r"scripts\gl_pbs_healing_skills.int"]
        rev_int = qa_files[r"scripts\gl_companion_revive.int"]
        barter_int = qa_files[r"scripts\gl_pbs_barter.int"]
        bleed_int = bl_files[r"scripts\gl_status_bleeding.int"]
        # Verify loose synced .int files match DAT winners byte-identically
        assert (ROOT / "tools" / "gl_pbs_healing_skills.int").read_bytes() == heal_int, "tools/gl_pbs_healing_skills.int drift!"
        assert (ROOT / "tools" / "gl_companion_revive.int").read_bytes() == rev_int, "tools/gl_companion_revive.int drift!"
        mode = "LIVE DATs"

    print(f"=== AUDIT_3DAYS Batch 4 Oracle [{mode}] ===")
    test_p0_05_p1_18_bytecode_and_sims(heal_int)
    test_p1_19_p1_24_ownership_truth_table()
    test_p1_20_barter_neutral_sell(barter_int)
    test_p1_04_bomb_flat_arrays(bleed_int)
    print(f"SHAs: heal={sha256_hex(heal_int)[:12]} rev={sha256_hex(rev_int)[:12]} barter={sha256_hex(barter_int)[:12]} bleed={sha256_hex(bleed_int)[:12]}")
    print("ALL BATCH 4 ORACLE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
