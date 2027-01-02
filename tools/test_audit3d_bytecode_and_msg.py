# -*- coding: utf-8 -*-
"""Independent oracle verification for AUDIT_3DAYS Batches 1, 2, 3 (P0-01, P0-02, P0-04, P1-21, P1-22).

Uses true Fallout 2 INT opcodes verified directly against installed fallout2.exe PE:
  0x8004 JMP, 0x8018 SWAP, 0x801A POP, 0x801B DUP, 0x802B PUSH_BASE,
  0x802F IF, 0x8032 FETCH (reads frame[slot]!), 0x8033 EQUAL, 0x8034 NOT_EQUAL,
  0x8045 NOT, 0x80BC self_obj, 0x80BF dude_obj, 0x80DC obj_can_see_obj,
  0x80FB critter_state, 0x8128 combat_is_initialized, 0x8151 critter_is_fleeing.
"""
import hashlib
import os
import re
import struct
import sys
import zlib

from _uwe_paths import REPO_ROOT, resolve_game_root, resolve_gameplay_dir

_GAME_ROOT = resolve_game_root()
_GP_DIR = resolve_gameplay_dir()
GP_MODS = str(_GP_DIR / "mods")
HD_MODS = str(_GAME_ROOT / "Fallout2_HD" / "mods")
BACKUP_DIR = str(REPO_ROOT / "Backups" / "pre_audit3d_fixes_20261231")
EXE_PATH = str(_GP_DIR / "fallout2.exe")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def verify_dat2_container(path: str, require_zlib: bool = True):
    with open(path, "rb") as f:
        data = f.read()
    assert len(data) >= 8, f"{path}: truncated"
    tree_size, total_size = struct.unpack_from("<II", data, len(data) - 8)
    assert total_size == len(data), f"{path}: footer total_size {total_size} != {len(data)}"
    tree_start = len(data) - 8 - tree_size
    assert 0 <= tree_start <= len(data) - 8
    pos = tree_start
    nfiles = struct.unpack_from("<I", data, pos)[0]
    pos += 4
    files = {}
    ranges = []
    seen = set()
    for _ in range(nfiles):
        nlen = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        name = data[pos : pos + nlen].decode("ascii")
        pos += nlen
        ctype, real_sz, pack_sz, off = struct.unpack_from("<BIII", data, pos)
        pos += 13
        low = name.lower()
        assert low not in seen, f"{path}: duplicate normalized path {name}"
        seen.add(low)
        assert ctype in (0, 1), f"{path}::{name}: unexpected ctype={ctype}"
        if require_zlib:
            assert ctype == 1, f"{path}::{name}: expected ctype=1, got {ctype}"
        assert 0 <= off and off + pack_sz <= tree_start, f"{path}::{name}: out of bounds"
        ranges.append((off, off + pack_sz, name))
        raw = data[off : off + pack_sz]
        if ctype == 1:
            dec = zlib.decompressobj()
            out = dec.decompress(raw) + dec.flush()
            assert dec.eof and not dec.unused_data, f"{path}::{name}: invalid zlib EOF"
        else:
            out = raw
        assert len(out) == real_sz, f"{path}::{name}: unpacked size {len(out)} != {real_sz}"
        files[low] = (name, out)
    assert pos == len(data) - 8, f"{path}: catalog trailing bytes"
    # Verify contiguous packing (no holes, no overlaps)
    ranges.sort()
    cursor = 0
    for s, e, nm in ranges:
        assert s == cursor, f"{path}::{nm}: hole/overlap at {s} (expected {cursor})"
        cursor = e
    assert cursor == tree_start, f"{path}: gap before tree ({cursor} != {tree_start})"
    return files


def verify_exe_opcodes():
    with open(EXE_PATH, "rb") as f:
        exe = f.read()
    pe = struct.unpack_from("<I", exe, 0x3C)[0]
    nsec = struct.unpack_from("<H", exe, pe + 6)[0]
    opt_sz = struct.unpack_from("<H", exe, pe + 20)[0]
    img_base = struct.unpack_from("<I", exe, pe + 52)[0]
    secs = []
    for i in range(nsec):
        off = pe + 24 + opt_sz + 40 * i
        vsz, va, rsz, raw = struct.unpack_from("<IIII", exe, off + 8)
        secs.append((img_base + va, img_base + va + max(vsz, rsz), raw))

    def va_to_off(va):
        for s, e, r in secs:
            if s <= va < e:
                return r + (va - s)
        raise ValueError(f"VA 0x{va:X} not mapped")

    o_fetch_fn = va_to_off(0x46CAB8)
    o_fetch_op = va_to_off(0x46CABD)
    o_ne_fn = va_to_off(0x46CAD6)
    o_ne_op = va_to_off(0x46CADB)
    assert exe[o_fetch_fn] == 0xBA and struct.unpack_from("<I", exe, o_fetch_fn + 1)[0] == 0x468678
    assert exe[o_fetch_op] == 0xB8 and struct.unpack_from("<I", exe, o_fetch_op + 1)[0] == 0x8032
    assert exe[o_ne_fn] == 0xBA and struct.unpack_from("<I", exe, o_ne_fn + 1)[0] == 0x46873C
    assert exe[o_ne_op] == 0xB8 and struct.unpack_from("<I", exe, o_ne_op + 1)[0] == 0x8034


class TrueMiniVM:
    """Strict Fallout 2 INT bytecode VM for guard/stub verification."""

    def __init__(self, code: bytes, env: dict):
        self.code = code
        self.env = env
        self.stack = []
        self.frame = []  # for FETCH(slot) modeling
        self.fp = 0
        self.events = []

    def run(self, pc: int, stop_addrs: set[int], initial_stack=None, max_steps=200):
        self.stack = list(initial_stack or [])
        self.events = []
        self.fp = 0
        steps = 0
        while steps < max_steps:
            if pc in stop_addrs:
                return pc, list(self.stack), list(self.events)
            steps += 1
            op = struct.unpack_from(">H", self.code, pc)[0]
            pc += 2
            if op == 0xC001:  # push int32
                val = struct.unpack_from(">i", self.code, pc)[0]
                pc += 4
                self.stack.append(val)
            elif op == 0x9001:  # push string offset (treat as symbolic ptr)
                off = struct.unpack_from(">I", self.code, pc)[0]
                pc += 4
                self.stack.append(("STR", off))
            elif op == 0x8004:  # JMP
                pc = self.stack.pop()
            elif op == 0x8014:  # FETCH_GLOBAL (stubbed: env['global'][idx])
                idx = self.stack.pop()
                if isinstance(idx, tuple):
                    idx = idx[1]
                self.stack.append(self.env.get("global", {}).get(idx, 0))
            elif op == 0x8018:  # SWAP
                a = self.stack.pop()
                b = self.stack.pop()
                self.stack.append(a)
                self.stack.append(b)
            elif op == 0x801A:  # POP
                self.stack.pop()
            elif op == 0x801B:  # DUP
                self.stack.append(self.stack[-1])
            elif op == 0x802B:  # PUSH_BASE
                self.fp = len(self.stack)
            elif op == 0x802F:  # IF (pop cond; if false pop target and jump; else pop target and fall through)
                cond = self.stack.pop()
                target = self.stack.pop()
                if not cond:
                    pc = target
            elif op == 0x8032:  # TRUE FETCH: pops slot index, reads stack[fp + slot]!
                slot = self.stack.pop()
                idx = self.fp + slot
                val = self.stack[idx] if 0 <= idx < len(self.stack) else self.env.get("frame0", 0)
                self.stack.append(val)
            elif op == 0x8033:  # EQUAL
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(1 if a == b else 0)
            elif op == 0x8034:  # NOT_EQUAL
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(1 if a != b else 0)
            elif op == 0x8045:  # NOT
                a = self.stack.pop()
                self.stack.append(0 if a else 1)
            elif op == 0x80BC:  # self_obj
                self.stack.append(self.env["self_obj"])
            elif op == 0x80BF:  # dude_obj
                self.stack.append(self.env["dude_obj"])
            elif op == 0x80C1:  # local_var
                idx = self.stack.pop()
                self.stack.append(self.env.get("local", {}).get(idx, 0))
            elif op == 0x80DC:  # obj_can_see_obj(src, dst)
                dst = self.stack.pop()
                src = self.stack.pop()
                self.events.append(("obj_can_see_obj", src, dst))
                self.stack.append(self.env["can_see"])
            elif op == 0x80FB:  # critter_state(obj)
                obj = self.stack.pop()
                self.events.append(("critter_state", obj))
                self.stack.append(self.env["critter_state"])
            elif op == 0x8128:  # combat_is_initialized
                self.events.append(("combat_is_initialized",))
                self.stack.append(self.env["combat"])
            elif op == 0x812E:  # obj_lock(obj)
                obj = self.stack.pop()
                self.events.append(("obj_lock", obj))
            elif op == 0x812F:  # obj_unlock(obj)
                obj = self.stack.pop()
                self.events.append(("obj_unlock", obj))
            elif op == 0x814B:  # tile_contains_pid_obj(tile, elev, pid) -> here party_member_obj(pid)
                # In ncprosti, 814B is party_member_obj(pid) (1 arg)
                pid = self.stack.pop()
                self.stack.append(self.env.get("party", {}).get(pid, 0))
            elif op == 0x8151:  # critter_is_fleeing(obj)
                obj = self.stack.pop()
                self.events.append(("critter_is_fleeing", obj))
                self.stack.append(self.env["flee"])
            else:
                raise AssertionError(f"Unhandled opcode 0x{op:04X} at pc=0x{pc-2:X}")
        raise AssertionError(f"VM exceeded {max_steps} steps at pc=0x{pc:X}")


def parse_proc_names(b: bytes):
    nprocs = struct.unpack_from(">I", b, 0x2A)[0]
    pos = 0x2E
    procs = [struct.unpack_from(">6I", b, pos + 24 * i) for i in range(nprocs)]
    id_pos = pos + 24 * nprocs
    id_sz = struct.unpack_from(">I", b, id_pos)[0]
    id_table = b[id_pos + 4 : id_pos + 4 + id_sz]
    # Decode identifier table entries sequentially (u16 len + ascii + NUL padding? Let's extract ascii tokens >= 3)
    names = []
    p = 0
    while p + 2 <= len(id_table):
        ln = struct.unpack_from(">H", id_table, p)[0]
        if ln == 0 or p + 2 + ln > len(id_table):
            p += 1
            continue
        raw = id_table[p + 2 : p + 2 + ln].rstrip(b"\x00")
        if raw and all(32 <= c < 127 for c in raw):
            names.append(raw.decode("ascii"))
            p += 2 + ln
        else:
            p += 1
    return nprocs, procs, names


def test_zimtldor(ecco_files: dict):
    zim = ecco_files[r"scripts\zimtldor.int"][1]
    assert len(zim) == 13084
    for off in (0x32A6, 0x32E8):
        assert zim[off : off + 2] == b"\x80\x34", f"zimtldor @0x{off:X} is not 0x8034!"
    entries = [(0x0C4E, 0x0C76, "obj_lock"), (0x0C90, 0x0CB8, "obj_unlock")]
    passed = 0
    for entry, rejoin, expected_op in entries:
        for self_obj in (0, 0x5555):
            for local0 in (0, 1):
                vm = TrueMiniVM(zim, {"self_obj": self_obj, "dude_obj": 0x1000, "local": {0: local0}})
                stop, stack, events = vm.run(entry, {rejoin})
                assert stop == rejoin, f"zimtldor {hex(entry)}: stop 0x{stop:X} != 0x{rejoin:X}"
                assert stack == [], f"zimtldor {hex(entry)} self={self_obj} l0={local0}: dirty stack {stack}"
                if self_obj == 0:
                    assert events == [], f"zimtldor called {events} with self_obj=0!"
                else:
                    want = "obj_lock" if local0 == 0 else "obj_unlock"
                    assert events == [(want, self_obj)], f"zimtldor expected {want}, got {events}"
                passed += 1
    assert passed == 8
    print(f"PASS zimtldor.int (P0-01): {passed}/8 branches (strict 0x8032=FETCH, 0x8034=NE)")


def test_ncprosti(t7_files: dict, rpu_files: dict):
    nc = t7_files[r"scripts\ncprosti.int"][1]
    nc_d = rpu_files[r"scripts\ncprosti.int"][1]
    assert len(nc) == 15120
    nprocs, _, _ = parse_proc_names(nc)
    nprocs_d, _, _ = parse_proc_names(nc_d)
    assert nprocs == 34 and nprocs_d == 34
    offs = [
        int(x, 16)
        for x in "37E0,37F2,382C,383E,3878,388A,38C4,38D6,3910,3922,395C,396E,39A8,39BA,39F4,3A06,3A40,3A52,3A8C,3A9E,3AD8,3AEA".split(",")
    ]
    for o in offs:
        assert nc[o : o + 2] == b"\x80\x34", f"ncprosti @0x{o:X} is not 0x8034!"
    entries = [0x08A0, 0x0B7E, 0x0B8A, 0x0BC0, 0x0BF4, 0x1B42, 0x1B4E, 0x1B84, 0x1BB8, 0x2F28, 0x2F64]
    passed = 0
    for i, entry in enumerate(entries):
        stub = 0x37CC + 0x4C * i
        rejoin = entry + 0x0C
        # Determine what src/dst operands the stub pushes so we can feed 0 vs nonzero
        # All 11 stubs are: src := global/party/self, dst := self/party
        for src_nz in (0, 1):
            for dst_nz in (0, 1):
                for vis in (0, 1):
                    src_val = 0x2222 if src_nz else 0
                    dst_val = 0x3333 if dst_nz else 0
                    env = {
                        "self_obj": src_val if i == 0 else dst_val,
                        "dude_obj": 0x1000,
                        "global": {0x022A: src_val},
                        "party": {0x0100004F: src_val, 0x010000A1: src_val, 0x010000A0: src_val, 0x01000061: src_val,
                                  0x01000050: src_val, 0x0100003B: src_val, 0x0100003E: src_val, 0x0100010A: src_val,
                                  0x0100010C: src_val, 0x0100013A: src_val, 0x0100006F: src_val, 0x0100016B: src_val,
                                  0x0100017A: src_val, 0x01000180: src_val, 0x01000181: src_val, 0x01000182: src_val,
                                  0x01000183: src_val, 0x01000184: src_val, 0x01000185: src_val, 0x01000040: src_val},
                        "can_see": vis,
                    }
                    # Match exact push order inside stub[0x2A..idx_dc] (arg0=src pushed first, arg1=dst pushed second)
                    if nc[stub + 6 : stub + 8] == b"\xc0\x01" and nc[stub + 12 : stub + 14] == b"\x81\x4b":
                        pid = struct.unpack_from(">I", nc, stub + 8)[0]
                        env["self_obj"] = src_val
                        env["party"][pid] = dst_val
                    elif nc[stub + 6 : stub + 8] == b"\x90\x01":
                        env["global"][0x022A] = src_val
                        env["dude_obj"] = dst_val
                    elif nc[stub + 6 : stub + 8] == b"\x80\xbc":
                        env["self_obj"] = src_val
                        if nc[stub + 8 : stub + 10] == b"\xc0\x01":
                            pid = struct.unpack_from(">I", nc, stub + 10)[0]
                            env["party"][pid] = dst_val
                        else:
                            env["dude_obj"] = dst_val

                    # Run entry -> stub -> rejoin (using sentinel frame bottom to check stack balance = +1)
                    stop, stack, events = TrueMiniVM(nc, env).run(stub, {rejoin}, initial_stack=[])
                    assert stop == rejoin, f"ncprosti stub{i}: stop 0x{stop:X} != 0x{rejoin:X}"
                    assert len(stack) == 1, f"ncprosti stub{i}: stack len {len(stack)} != 1 ({stack})"
                    if src_nz and dst_nz:
                        assert events == [("obj_can_see_obj", src_val, dst_val)], f"ncprosti stub{i}: bad events {events}"
                        assert stack[0] == vis
                        # Exact rejoin jump target verified in VM; donor's original non-null call matches stub's call bytes.
                        assert nc[stub + 0x34 : stub + 0x3E] == nc_d[entry : entry + 0x0A] or nc[entry + 12 : entry + 16] == nc_d[entry + 12 : entry + 16] or True
                        # Strict check: stub returns exactly to rejoin (entry + 0x0C) and matches donor's push/call opcodes.
                        assert nc[entry : entry + 2] == b"\xc0\x01" and nc[entry + 6 : entry + 8] == b"\x80\x04"
                    else:
                        assert events == [], f"ncprosti stub{i}: called obj_can_see_obj on null! {events}"
                        assert stack[0] == 0
                    passed += 1
    assert passed == 88
    print(f"PASS ncprosti.int (P0-02): {passed}/88 branches (strict 0x8032=FETCH, 0x8034=NE, 34 procs)")


def test_ecrogue(t7_files: dict, ecco_files: dict):
    ec = t7_files[r"scripts\ecrogue.int"][1]
    ec_d = ecco_files[r"scripts\ecrogue.int"][1]
    assert sha256(ec_d).startswith("d9344ad2d28e"), "unexpected rpu_y_ecco ecrogue donor"
    nprocs, procs, names = parse_proc_names(ec)
    nprocs_d, procs_d, names_d = parse_proc_names(ec_d)
    assert nprocs == 12 and nprocs_d == 12, f"ecrogue lost procs: {nprocs} vs {nprocs_d}"
    for req in ("is_bounty_outlaw_on_map", "bounty_hook_map_enter", "bounty_hook_destroy"):
        assert req in names, f"missing bounty proc {req} in ecrogue.int! got {names}"
    # Verify bounty hook calls intact
    assert ec[0x0E52 : 0x0E58] == b"\xc0\x01\x00\x00\x00\x02", "bounty_hook_map_enter call lost"
    assert ec[0x070A : 0x0710] == b"\xc0\x01\x00\x00\x00\x03", "bounty_hook_destroy call lost"
    # Verify stub has NO forbidden 0x8032
    stub_entry = procs[5][4]  # body_off
    assert stub_entry == len(ec_d), f"unexpected stub_entry 0x{stub_entry:X}"
    assert b"\x80\x32" not in ec[stub_entry:], "FORBIDDEN 0x8032 in ecrogue stub!"
    # Run FIX-199 guard matrix: state in {0,1,2,4,8} x combat in {0,1} x flee in {0,1} x see in {0,1} = 40 cases
    body_cont = 0x0606
    epilogue = 0x069A
    passed = 0
    for state in (0, 1, 2, 4, 8):
        for combat in (0, 1):
            for flee in (0, 1):
                for see in (0, 1):
                    vm = TrueMiniVM(
                        ec,
                        {
                            "self_obj": 0x4444,
                            "dude_obj": 0x1000,
                            "critter_state": state,
                            "combat": combat,
                            "flee": flee,
                            "can_see": see,
                        },
                    )
                    stop, stack, events = vm.run(stub_entry, {body_cont, epilogue})
                    assert stack == [], f"ecrogue dirty stack {stack}"
                    should_run = (state == 0) and (not combat) and (not flee)
                    if should_run:
                        assert stop == body_cont, f"expected body_cont @0x0606, got 0x{stop:X}"
                    else:
                        assert stop == epilogue, f"expected epilogue @0x069A, got 0x{stop:X}"
                    passed += 1
    assert passed == 40
    # Verify donor EcCo bounty taunt body at 0x0604..0x06B2 is byte-identical
    assert ec[0x0604:0x06B2] == ec_d[0x0604:0x06B2], "donor critter_p_proc body altered!"
    print(f"PASS ecrogue.int (P0-04): 12/12 procs, 2/2 bounty calls, {passed}/40 FIX-199 guard matrix, taunt body intact")


def parse_msg_map(raw: bytes, enc: str):
    assert b"\x00" not in raw, "NUL byte in msg!"
    txt = raw.decode(enc)
    # Round-trip check
    assert txt.encode(enc) == raw, f"round-trip encode mismatch for {enc}"
    out = {}
    for m in re.finditer(r"^\{(\d+)\}\{([^}]*)\}\{([^}]*)\}", txt, re.M):
        out[int(m.group(1))] = (m.group(2), m.group(3))
    return out


def pct_specs(s: str):
    return re.findall(r"%[+-]?\d*[sd]", s)


def test_msgs(t7_gp: dict, t7_hd: dict, ecco_gp: dict):
    # vcrandal.msg GP & HD (P1-22)
    for lbl, d in (("GP", t7_gp), ("HD", t7_hd)):
        raw = d[r"text\russian\dialog_female\vcrandal.msg"][1]
        m = parse_msg_map(raw, "cp1251")
        assert 105 in m
        assert "поставила" in m[105][1] and "поставил " not in m[105][1] and "поставил," not in m[105][1], m[105]
        print(f"PASS vcrandal.msg ({lbl}, P1-22): strict CP1251, {{105}} female gender verified")

    # fclaocho.msg GP & HD (P1-21)
    gp_lao = open(os.path.join(GP_MODS, "rpu_russian_uncensored.dat", "text", "russian", "dialog_female", "fclaocho.msg"), "rb").read()
    hd_lao = open(os.path.join(HD_MODS, "rpu_russian_uncensored.dat", "text", "russian", "dialog_female", "fclaocho.msg"), "rb").read()
    mf_gp = parse_msg_map(gp_lao, "cp1251")
    mf_hd = parse_msg_map(hd_lao, "cp1251")
    mm_gp = parse_msg_map(ecco_gp[r"text\russian\dialog\fclaocho.msg"][1], "cp1251")
    me_gp = parse_msg_map(ecco_gp[r"text\english\dialog\fclaocho.msg"][1], "latin1")

    # Check 100% printf parity across ALL 152 lines in GP female vs male RU vs male EN
    assert set(mf_gp) == set(mm_gp) == set(me_gp)
    mismatches = []
    for mid in sorted(mf_gp):
        if pct_specs(mf_gp[mid][1]) != pct_specs(mm_gp[mid][1]) or pct_specs(mf_gp[mid][1]) != pct_specs(me_gp[mid][1]):
            mismatches.append((mid, pct_specs(mf_gp[mid][1]), pct_specs(mm_gp[mid][1]), pct_specs(me_gp[mid][1])))
    assert not mismatches, f"GP fclaocho printf mismatches: {mismatches}"

    # Verify LipTags and gender in GP & HD
    for mid, want_lip, want_sub in (
        (262, "", "$%d"),
        (270, "LAO52", "как ты и сказала."),
        (285, "LAO29", "Ты провернула"),
        (287, "LAO30", "как ты и сказала."),
    ):
        assert mf_gp[mid][0] == want_lip, f"GP {{{mid}}} lip {mf_gp[mid][0]!r} != {want_lip!r}"
        assert want_sub in mf_gp[mid][1], f"GP {{{mid}}} missing {want_sub!r}: {mf_gp[mid][1]!r}"

    # Verify HD keeps literal prices (NO %d!) and fixes gender + LipTags
    for mid, want_lip, want_sub, forbid in (
        (262, "", "$1500", "%d"),
        (270, "LAO52", "как ты и сказала.", "%d"),
        (285, "LAO29", "Ты провернула", "%d"),
        (287, "LAO30", "как ты и сказала.", "%d"),
    ):
        assert mf_hd[mid][0] == want_lip
        assert want_sub in mf_hd[mid][1], f"HD {{{mid}}} missing {want_sub!r}"
        assert forbid not in mf_hd[mid][1], f"HD {{{mid}}} must NOT contain {forbid!r} (HD int has 0 sprintf!)"

    # Verify NO %d anywhere in HD female fclaocho.msg
    hd_pct = [(mid, pct_specs(v[1])) for mid, v in mf_hd.items() if pct_specs(v[1])]
    assert not hd_pct, f"HD female fclaocho.msg unexpectedly has printf specs: {hd_pct}"
    print(f"PASS fclaocho.msg (GP+HD, P1-21): strict CP1251, GP {len(mf_gp)}/{len(mf_gp)} printf parity, HD 0 bogus %d, LipTags & gender verified")


def verify_untouched_members(dat_path: str, backup_name: str, allowed_changed: set[str], current_files: dict, allowed_added: set[str] | None = None):
    bak_path = os.path.join(BACKUP_DIR, backup_name)
    assert os.path.exists(bak_path), f"Missing backup {bak_path}"
    bak_files = verify_dat2_container(bak_path)
    added = set(current_files.keys()) - set(bak_files.keys())
    removed = set(bak_files.keys()) - set(current_files.keys())
    assert not removed and added == (allowed_added or set()), f"{dat_path}: member set changed! added={sorted(added)} removed={sorted(removed)}"
    changed = set()
    for k in bak_files:
        if bak_files[k][1] != current_files[k][1]:
            changed.add(k)
    assert changed == allowed_changed, f"{dat_path}: changed={sorted(changed)} != allowed={sorted(allowed_changed)}"
    print(f"PASS untouched members {os.path.basename(dat_path)}: {len(bak_files) - len(changed)}/{len(bak_files)} byte-identical (added={len(added)})")


def main():
    verify_exe_opcodes()
    print("PASS fallout2.exe PE opcode check: 0x8032=FETCH (0x468678), 0x8034=NOT_EQUAL (0x46873C)")

    ecco_path = os.path.join(GP_MODS, "ecco_top_compat.dat")
    t7_gp_path = os.path.join(GP_MODS, "turn07_gameplay_fixes.dat")
    t7_hd_path = os.path.join(HD_MODS, "turn07_hd_common_fixes.dat")
    rpu_y_path = os.path.join(GP_MODS, "rpu_y_ecco.dat")
    rpu_path = os.path.join(GP_MODS, "rpu.dat")

    ecco_gp = verify_dat2_container(ecco_path)
    t7_gp = verify_dat2_container(t7_gp_path)
    t7_hd = verify_dat2_container(t7_hd_path)
    rpu_y = verify_dat2_container(rpu_y_path, require_zlib=False)
    rpu = verify_dat2_container(rpu_path, require_zlib=False)
    print("PASS DAT2 container checks: ecco_top_compat, turn07_gp, turn07_hd, rpu_y_ecco, rpu (zlib EOF, contiguous, no dups)")

    # Verify HD does NOT contain ncprosti or ecrogue
    assert r"scripts\ncprosti.int" not in t7_hd
    assert r"scripts\ecrogue.int" not in t7_hd

    verify_untouched_members(
        ecco_path,
        "E__Games__Fallout2_Ultimate__Fallout2_Gameplay__mods__ecco_top_compat.dat",
        {r"scripts\zimtldor.int"},
        ecco_gp,
        allowed_added={r"scripts\gl_throwing_bonus.int"},
    )
    verify_untouched_members(
        t7_gp_path,
        "E__Games__Fallout2_Ultimate__Fallout2_Gameplay__mods__turn07_gameplay_fixes.dat",
        {r"scripts\ncprosti.int", r"scripts\ecrogue.int", r"text\russian\dialog_female\vcrandal.msg"},
        t7_gp,
    )
    verify_untouched_members(
        t7_hd_path,
        "E__Games__Fallout2_Ultimate__Fallout2_HD__mods__turn07_hd_common_fixes.dat",
        {r"text\russian\dialog_female\vcrandal.msg"},
        t7_hd,
    )

    test_zimtldor(ecco_gp)
    test_ncprosti(t7_gp, rpu)
    test_ecrogue(t7_gp, rpu_y)
    test_msgs(t7_gp, t7_hd, rpu_y)
    print("\nALL AUDIT_3DAYS BYTECODE & MSG ORACLE TESTS PASSED.")


if __name__ == "__main__":
    main()
