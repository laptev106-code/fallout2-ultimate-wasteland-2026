#!/usr/bin/env python3
"""
Read-only bytecode & binary indexer for Fallout 2: Mutants Rising (Part 1).
Decodes exact 16-bit numeric opcodes from sslc/sfall headers and generates:
  - scripts_index.csv
  - hooks_and_mem.csv
  - anomalies_index.csv
  - summary_stats.json
"""
import csv
import hashlib
import json
import os
import pathlib
import re
import struct
import zipfile
import zlib
from collections import Counter, defaultdict

MR_RU = pathlib.Path(r"E:\Games\FALLOUT_COLLECTION\Games\Fallout_Mutants_Rising\MutantsRising-RU")
MR_EN = pathlib.Path(r"E:\Games\FALLOUT_COLLECTION\Games\Fallout_Mutants_Rising\MutantsRising")
MR_ZIP = pathlib.Path(r"D:\Games\Fallout_Nevada_Sonora\Fallout_Mutants_Rising_v1.0.1.zip")
SSLC_DIR = pathlib.Path(r"E:\Projects\Fallout2_DevKit\repos\sslc")
SFALL_OPCODES_CPP = pathlib.Path(r"E:\Projects\Fallout2_DevKit\repos\sfall\sfall\Modules\Scripting\Opcodes.cpp")
OUT_DIR = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\MR_Deep_Tech_Study")

# Immediate-push opcodes that consume 4 inline bytes (big-endian)
PUSH_4BYTE_OPS = {0x9001, 0x9801, 0xA001, 0xC001}

INTERESTING_OP_NAMES = {
    "register_hook", "register_hook_proc", "register_hook_proc_spec",
    "set_global_script_repeat", "set_global_script_type", "init_hook",
    "sfall_func0", "sfall_func1", "sfall_func2", "sfall_func3",
    "sfall_func4", "sfall_func5", "sfall_func6", "sfall_func7", "sfall_func8",
    "metarule", "metarule3",
    "write_byte", "write_short", "write_int", "write_string",
    "read_byte", "read_short", "read_int", "read_string",
    "call_offset_v0", "call_offset_v1", "call_offset_v2", "call_offset_v3", "call_offset_v4",
    "call_offset_r0", "call_offset_r1", "call_offset_r2", "call_offset_r3", "call_offset_r4",
    "createwin", "deletewin", "selectwin", "resizewin", "scalewin", "showwin", "fillwin",
    "displaygfx", "addbutton", "addbuttonproc", "deletebutton",
    "add_iface_tag", "show_iface_tag", "hide_iface_tag", "is_iface_tag_active",
    "set_sfall_global", "get_sfall_global_int", "get_sfall_global_float",
    "create_array", "save_array", "load_array", "fix_array",
    "add_timer_event", "rm_fixed_timer_event", "rm_timer_event",
    "obj_set_light_level", "set_light_level",
    "reg_anim_begin", "reg_anim_clear", "reg_anim_end", "reg_anim_animate",
    "reg_anim_animate_forever", "reg_anim_obj_move_to_tile", "reg_anim_obj_run_to_tile",
    "play_gmovie", "gfade_out", "gfade_in",
    "set_proto_data", "get_proto_data", "set_object_data", "get_object_data",
    "set_sfall_return", "get_sfall_arg", "get_sfall_args",
    "get_ini_setting", "get_ini_string",
    "exec_map_update_scripts", "load_shader", "activate_shader", "set_shader_int",
    "fs_create", "fs_copy", "fs_find", "fs_write_byte", "fs_write_int", "fs_write_string",
    "force_aimed_shots", "disable_aimed_shots", "set_hit_chance_max",
    "set_pc_base_stat", "set_pc_extra_stat", "set_critter_base_stat", "set_critter_extra_stat",
    "set_perk_level_mod", "set_perk_freq", "set_pipboy_available",
    "set_selectable_perk", "has_fake_perk", "mod_skill_points_per_level", "perk_add_mode",
    "fs_delete", "fs_read_byte", "fs_read_int", "fs_write_short",
    "set_world_map_pos", "force_encounter", "force_encounter_with_flags",
    "set_map_time_multi", "set_car_current_town",
    "art_change_fid_num", "set_hero_style", "set_hero_race",
    "tap_key", "key_pressed", "get_mouse_x", "get_mouse_y", "get_mouse_buttons",
}

MEM_OP_NAMES = {
    "write_byte", "write_short", "write_int", "write_string",
    "read_byte", "read_short", "read_int", "read_string",
    "call_offset_v0", "call_offset_v1", "call_offset_v2", "call_offset_v3", "call_offset_v4",
    "call_offset_r0", "call_offset_r1", "call_offset_r2", "call_offset_r3", "call_offset_r4",
}

HOOK_OP_NAMES = {"register_hook", "register_hook_proc", "register_hook_proc_spec"}


def build_opcode_table():
    """Parse exact 16-bit opcode -> lowercase name from sslc + sfall sources."""
    op_map = {}

    def parse_enum_file(path, start_val, fallout_v2=True):
        val = start_val
        txt = path.read_text(encoding="latin-1", errors="replace")
        # Strip /* ... */ comments
        txt = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
        in_enum = False
        skip_else = False
        if_stack = []
        for raw_ln in txt.splitlines():
            ln = re.sub(r"//.*", "", raw_ln).strip()
            if not ln:
                continue
            if ln.startswith("#if"):
                if "FALLOUT_VERSION" in ln:
                    cond = ("== 2" in ln) if fallout_v2 else ("== 1" in ln)
                    if_stack.append(cond)
                elif "0" in ln:
                    if_stack.append(False)
                else:
                    if_stack.append(True)
                continue
            if ln.startswith("#else"):
                if if_stack:
                    if_stack[-1] = not if_stack[-1]
                continue
            if ln.startswith("#endif"):
                if if_stack:
                    if_stack.pop()
                continue
            if any(not c for c in if_stack):
                continue
            if ln.startswith("enum"):
                in_enum = True
                continue
            if in_enum and ln.startswith("};"):
                in_enum = False
                continue
            if not in_enum:
                continue
            for item in ln.split(","):
                item = item.strip()
                if not item:
                    continue
                if "=" in item:
                    name, rhs = [x.strip() for x in item.split("=", 1)]
                    if rhs == "O_OPERATOR":
                        val = 0x8000
                    elif rhs in ("O_END_CORE", "O_END_LIB"):
                        val = start_val
                    elif rhs.startswith("0x"):
                        val = int(rhs, 16)
                    elif rhs.isdigit():
                        val = int(rhs)
                else:
                    name = item
                if name in ("O_END_CORE", "O_END_LIB", "O_END_OP"):
                    end_val = val
                    return end_val
                clean = name[2:].lower() if name.startswith("O_") else name.lower()
                if clean.startswith("ts_"):
                    clean = clean[3:]
                op_map[val] = clean
                val += 1
        return val

    end_core = parse_enum_file(SSLC_DIR / "opcodes.h", 0x8000)
    end_lib = parse_enum_file(SSLC_DIR / "oplib.h", end_core)
    end_op = parse_enum_file(SSLC_DIR / "opextra.h", end_lib)

    # Parse sFall Opcodes.cpp: both struct table {0x..., "name", ...} and opcodes[0x...] = op_...;
    sfall_txt = SFALL_OPCODES_CPP.read_text(encoding="latin-1", errors="replace")
    for m in re.finditer(r'\{\s*(0x[0-9a-fA-F]+)\s*,\s*"([^"]+)"', sfall_txt):
        code = 0x8000 | int(m.group(1), 16)
        op_map[code] = m.group(2).lower()
    for m in re.finditer(r'opcodes\[\s*(0x[0-9a-fA-F]+)\s*\]\s*=\s*(?:op_|mf_)?([A-Za-z0-9_]+)\s*;', sfall_txt):
        code = 0x8000 | int(m.group(1), 16)
        name = m.group(2).lower()
        if name.startswith("op_"):
            name = name[3:]
        op_map.setdefault(code, name)

    # Constant pushes
    op_map[0x9001] = "push_str"
    op_map[0x9801] = "push_dynstr"
    op_map[0xA001] = "push_float"
    op_map[0xC001] = "push_int"
    return op_map, (end_core, end_lib, end_op)


def parse_int_file(raw: bytes, op_map: dict):
    """Parse a Fallout 2 .int file and disassemble all code instructions."""
    if len(raw) < 50:
        return None
    proc_cnt, = struct.unpack_from(">I", raw, 42)
    ident_off = 46 + proc_cnt * 24
    if proc_cnt == 0 or ident_off + 4 > len(raw):
        return None
    ident_len, = struct.unpack_from(">I", raw, ident_off)
    after_ident = ident_off + 4 + ident_len
    if after_ident + 8 > len(raw):
        return None
    sentinel1, = struct.unpack_from(">I", raw, after_ident)
    str_off = after_ident + 4 if sentinel1 == 0xFFFFFFFF else after_ident
    # Parse procs first so we know exact minimum code body offset
    procs = []
    for i in range(proc_cnt):
        ref, flags, delay, cond, body, nargs = struct.unpack_from(">6I", raw, 46 + i * 24)
        if 4 <= ref < ident_len + 4:
            stop = raw.find(b"\x00", ident_off + ref, after_ident)
            if stop == -1:
                stop = after_ident
            pname = raw[ident_off + ref:stop].decode("ascii", errors="replace")
        else:
            pname = f"proc_{i}"
        procs.append((pname, flags, body, nargs))

    valid_bodies = [b for _, _, b, _ in procs if after_ident <= b < len(raw)]
    min_body = min(valid_bodies) if valid_bodies else len(raw)

    str_len = 0
    str_end = str_off
    code_start = min_body
    if str_off + 4 <= min_body:
        cand_len, = struct.unpack_from(">I", raw, str_off)
        if cand_len != 0xFFFFFFFF and str_off + 4 + cand_len <= min_body:
            str_len = cand_len
            str_end = str_off + 4 + str_len
            code_start = str_end + 4 if (str_end + 4 <= min_body and struct.unpack_from(">I", raw, str_end)[0] == 0xFFFFFFFF) else str_end
        elif cand_len == 0xFFFFFFFF:
            code_start = min(min_body, str_off + 4)

    # Build string pool lookup: offset relative to str_off -> string
    strings = {}
    pos = str_off + 4
    while pos + 2 <= str_end:
        slen, = struct.unpack_from(">H", raw, pos)
        if slen == 0 or pos + 2 + slen > str_end:
            break
        s = raw[pos + 2:pos + 2 + slen].rstrip(b"\x00").decode("cp1251", errors="replace")
        # In Fallout 2, push_str operand is offset from str_off to the string bytes (pos + 2 - str_off)
        strings[pos + 2 - str_off] = s
        strings[pos - str_off] = s
        pos += 2 + slen

    # Sort proc body starts to map offset -> proc name
    body_ranges = sorted([(b, n) for n, _, b, _ in procs if code_start <= b < len(raw)])
    def proc_at(off):
        cur = "<stub>"
        for b, n in body_ranges:
            if b <= off:
                cur = n
            else:
                break
        return cur

    # Disassemble code_start .. len(raw)
    pc = code_start
    n = len(raw)
    interesting_ops = Counter()
    all_ops = Counter()
    sfall_funcs = Counter()
    hooks = []
    mem_ops = []
    repeat_vals = []
    type_vals = []
    ini_keys = set()
    sfall_globals = set()
    saved_arrays = set()

    # Keep small sliding window of recent pushed constants: (kind, val)
    recent_pushes = []

    while pc + 2 <= n:
        op, = struct.unpack_from(">H", raw, pc)
        op_off = pc
        pc += 2
        if op in PUSH_4BYTE_OPS:
            if pc + 4 > n:
                break
            imm, = struct.unpack_from(">I", raw, pc)
            pc += 4
            if op == 0xC001:
                sval = struct.unpack(">i", struct.pack(">I", imm))[0]
                recent_pushes.append(("int", sval, imm))
            elif op in (0x9001, 0x9801):
                s = strings.get(imm, f"<str@{imm}>")
                recent_pushes.append(("str", s, imm))
            else:
                recent_pushes.append(("float", imm, imm))
            if len(recent_pushes) > 12:
                recent_pushes.pop(0)
            continue

        name = op_map.get(op, f"unk_0x{op:04x}")
        all_ops[name] += 1
        if name in INTERESTING_OP_NAMES:
            interesting_ops[name] += 1

        if name.startswith("sfall_func"):
            # First argument pushed is usually the function name string (may be several pushes back depending on arg count)
            argc = int(name[-1]) if name[-1].isdigit() else 0
            str_cands = [p[1] for p in recent_pushes[-(argc + 4):] if p[0] == "str"]
            fn_name = str_cands[0] if str_cands else "<dynamic>"
            sfall_funcs[fn_name] += 1
            if fn_name in ("register_hook_proc", "register_hook_proc_spec"):
                int_cands = [p[1] for p in recent_pushes[-6:] if p[0] == "int"]
                hooks.append((proc_at(op_off), hex(op_off), fn_name, int_cands))
        elif name in HOOK_OP_NAMES:
            int_cands = [p[1] for p in recent_pushes[-5:] if p[0] == "int"]
            hooks.append((proc_at(op_off), hex(op_off), name, int_cands))
        elif name in MEM_OP_NAMES:
            int_cands = [p[2] for p in recent_pushes[-5:] if p[0] == "int"]
            addrs = [hex(x) for x in int_cands if 0x400000 <= x <= 0x700000]
            mem_ops.append((proc_at(op_off), hex(op_off), name, addrs, [hex(x) for x in int_cands]))
        elif name == "set_global_script_repeat":
            int_cands = [p[1] for p in recent_pushes[-3:] if p[0] == "int"]
            if int_cands:
                repeat_vals.append((proc_at(op_off), int_cands[-1]))
        elif name == "set_global_script_type":
            int_cands = [p[1] for p in recent_pushes[-3:] if p[0] == "int"]
            if int_cands:
                type_vals.append((proc_at(op_off), int_cands[-1]))
        elif name in ("get_ini_setting", "get_ini_string"):
            str_cands = [p[1] for p in recent_pushes[-3:] if p[0] == "str"]
            if str_cands:
                ini_keys.add(str_cands[-1])
        elif name in ("set_sfall_global", "get_sfall_global_int", "get_sfall_global_float"):
            str_cands = [p[1] for p in recent_pushes[-3:] if p[0] == "str"]
            if str_cands:
                sfall_globals.add(str_cands[-1])
        elif name in ("save_array", "load_array"):
            str_cands = [p[1] for p in recent_pushes[-3:] if p[0] == "str"]
            if str_cands:
                saved_arrays.add(str_cands[-1])

        # Clear push window on control flow / calls / statements
        if name in ("jmp", "call", "ret", "pop", "bgt", "blt", "bgte", "blte", "beq", "bneq", "if"):
            recent_pushes.clear()

    return {
        "procs": [n for n, _, _, _ in procs if n != ".............."],
        "proc_count": proc_cnt,
        "interesting_ops": interesting_ops,
        "sfall_funcs": sfall_funcs,
        "hooks": hooks,
        "mem_ops": mem_ops,
        "repeat_vals": repeat_vals,
        "type_vals": type_vals,
        "ini_keys": sorted(ini_keys),
        "sfall_globals": sorted(sfall_globals),
        "saved_arrays": sorted(saved_arrays),
        "all_strings_count": len(strings) // 2,
    }


def read_dat2_entries(path):
    entries = {}
    with open(path, "rb") as f:
        f.seek(-8, 2)
        tree_size, file_size = struct.unpack("<II", f.read(8))
        f.seek(file_size - 8 - tree_size)
        count = struct.unpack("<I", f.read(4))[0]
        for _ in range(count):
            nlen = struct.unpack("<I", f.read(4))[0]
            name = f.read(nlen).decode("latin-1", errors="replace").lower().replace("/", "\\")
            ctype, real_sz, pack_sz, off = struct.unpack("<BIII", f.read(13))
            entries[name] = (ctype, real_sz, pack_sz, off)
    return entries


def read_dat2_file(path, entry):
    ctype, real_sz, pack_sz, off = entry
    with open(path, "rb") as f:
        f.seek(off)
        raw = f.read(pack_sz)
    return zlib.decompress(raw) if ctype == 1 else raw


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    op_map, enum_bounds = build_opcode_table()
    print(f"Loaded {len(op_map)} opcodes (core_end=0x{enum_bounds[0]:x}, lib_end=0x{enum_bounds[1]:x}, extra_end=0x{enum_bounds[2]:x})")

    scripts_dir = MR_RU / "mods" / "mr" / "scripts"
    int_files = sorted(scripts_dir.glob("*.int"), key=lambda x: x.name.lower())
    print(f"Scanning {len(int_files)} .int scripts in {scripts_dir}...")

    scripts_rows = []
    hooks_mem_rows = []
    global_op_counts = Counter()
    global_sfall_funcs = Counter()
    gl_hs_scripts = []

    for p in int_files:
        raw = p.read_bytes()
        info = parse_int_file(raw, op_map)
        if not info:
            scripts_rows.append({
                "file": p.name, "size": len(raw), "proc_count": 0, "procs": "PARSE_ERR",
                "rare_opcodes": "", "sfall_funcs": "", "hooks": "", "mem_ops": "",
                "repeat_type": "", "ini_keys": "", "sfall_globals": "", "saved_arrays": ""
            })
            continue

        for k, v in info["interesting_ops"].items():
            global_op_counts[k] += v
        for k, v in info["sfall_funcs"].items():
            global_sfall_funcs[k] += v

        is_gl_hs = p.name.lower().startswith(("gl", "hs_")) or p.name.lower() == "obj_dude.int"
        if is_gl_hs or info["hooks"] or info["mem_ops"]:
            gl_hs_scripts.append((p.name, len(raw), info))

        for proc, off, hname, args in info["hooks"]:
            hooks_mem_rows.append({
                "kind": "HOOK", "file": p.name, "proc": proc, "offset": off,
                "op": hname, "resolved_values": ";".join(str(x) for x in args),
                "context": f"repeat={info['repeat_vals']} type={info['type_vals']}"
            })
        if p.name.lower().startswith("hs_"):
            hooks_mem_rows.append({
                "kind": "HS_FILE", "file": p.name, "proc": "start", "offset": "file",
                "op": "hs_hookscript", "resolved_values": p.name,
                "context": f"procs={','.join(info['procs'][:8])}"
            })
        for proc, off, mname, addrs, raw_ints in info["mem_ops"]:
            hooks_mem_rows.append({
                "kind": "MEM", "file": p.name, "proc": proc, "offset": off,
                "op": mname, "resolved_values": ";".join(addrs) if addrs else "dynamic",
                "context": f"recent_ints={','.join(raw_ints)}"
            })

        rare_str = ";".join(f"{k}:{v}" for k, v in info["interesting_ops"].most_common())
        sf_str = ";".join(f"{k}:{v}" for k, v in info["sfall_funcs"].most_common())
        hk_str = ";".join(f"{h[2]}({','.join(map(str,h[3]))})@{h[0]}" for h in info["hooks"])
        mem_str = ";".join(f"{m[2]}({','.join(m[3]) or 'dyn'})@{m[0]}" for m in info["mem_ops"])
        rt_str = ""
        if info["repeat_vals"] or info["type_vals"]:
            rt_str = f"rep={info['repeat_vals']};type={info['type_vals']}"

        scripts_rows.append({
            "file": p.name,
            "size": len(raw),
            "proc_count": info["proc_count"],
            "procs": ";".join(info["procs"][:25]),
            "rare_opcodes": rare_str,
            "sfall_funcs": sf_str,
            "hooks": hk_str,
            "mem_ops": mem_str,
            "repeat_type": rt_str,
            "ini_keys": ";".join(info["ini_keys"][:15]),
            "sfall_globals": ";".join(info["sfall_globals"][:15]),
            "saved_arrays": ";".join(info["saved_arrays"][:15]),
        })

    # Write scripts_index.csv
    si_path = OUT_DIR / "scripts_index.csv"
    with open(si_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(scripts_rows[0].keys()))
        w.writeheader()
        w.writerows(scripts_rows)

    # Write hooks_and_mem.csv
    hm_path = OUT_DIR / "hooks_and_mem.csv"
    with open(hm_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "file", "proc", "offset", "op", "resolved_values", "context"])
        w.writeheader()
        w.writerows(hooks_mem_rows)

    # === ANOMALIES INDEX: .pro, .map, critters.lst ===
    anomalies = []

    # 1. PRO scan (items, scenery, critters, walls, misc)
    proto_dir = MR_RU / "mods" / "mr" / "proto"
    pro_counts = Counter()
    for p in sorted(proto_dir.rglob("*.pro")):
        sub = p.parent.name.lower()
        pro_counts[sub] += 1
        b = p.read_bytes()
        if len(b) < 0x24:
            continue
        pid, msg_id, fid, light_dist, light_int, flags, fext = struct.unpack(">IIIIIII", b[:0x1C])
        # PRO SID offset: items/scenery/walls/misc = 0x1C (int32, -1 if none); critters = 0x20? Actually in F2:
        # 0x00 pid, 0x04 msg_id, 0x08 fid, 0x0C light_dist, 0x10 light_int, 0x14 flags, 0x18 flags_ext, 0x1C sid (critters/items/scenery)
        sid = struct.unpack(">i", b[0x1C:0x20])[0] if sub in ("items", "scenery", "critters") else -1
        has_sid = (sid > 0 and (sid & 0xFFFFFF) > 0)
        if sub == "items" and len(b) >= 0x39:
            itype = struct.unpack(">I", b[0x20:0x24])[0]
            if has_sid:
                anomalies.append({"kind": "PRO_ITEM_SCRIPT", "path": str(p.relative_to(proto_dir)), "detail": f"pid={pid&0xFFFFFF} type={itype} sid={sid&0xFFFFFF} flags=0x{flags:08x} ext=0x{fext:08x}"})
            if itype == 3 and len(b) >= 0x65:  # weapon
                min_d, max_d, dtype, rng1, rng2, proj = struct.unpack(">IIIIII", b[0x3D:0x55])
                m1 = fext & 0xF
                m2 = (fext >> 4) & 0xF
                if rng1 >= 35 or rng2 >= 35 or max_d >= 60 or (m1 == 6 or m2 == 6):
                    anomalies.append({"kind": "PRO_WEAPON_NOTABLE", "path": str(p.relative_to(proto_dir)), "detail": f"pid={pid&0xFFFFFF} dmg={min_d}-{max_d} dtype={dtype} rng={rng1}/{rng2} m={m1}/{m2} proj={proj}"})
        elif sub == "scenery" and has_sid:
            if flags & 0xA0000000:
                anomalies.append({"kind": "PRO_SCENERY_SCRIPT_THRU", "path": str(p.relative_to(proto_dir)), "detail": f"pid={pid&0xFFFFFF} sid={sid&0xFFFFFF} flags=0x{flags:08x}"})

    # 2. MAP scan: header scriptIndex (+0x24) and file size (dense maps)
    maps_dir = MR_RU / "mods" / "mr" / "MAPS"
    map_files = sorted(maps_dir.glob("*.map"), key=lambda x: x.name.lower())
    for mp in map_files:
        b = mp.read_bytes()
        if len(b) < 0xEC:
            continue
        ver, = struct.unpack_from(">I", b, 0)
        name_raw = b[4:20].split(b"\x00")[0].decode("ascii", errors="replace")
        mvars, map_sid, elev_flags, map_id = struct.unpack_from(">IIII", b, 0x20)
        # Count high-MVAR maps (>= 15 mvars) or large maps (>= 250KB)
        if mvars >= 15 or len(b) >= 250000:
            anomalies.append({
                "kind": "MAP_DENSE", "path": mp.name,
                "detail": f"size={len(b)} map_id={map_id} map_sid={map_sid if map_sid!=0xFFFFFFFF else -1} mvars={mvars} elev_flags=0x{elev_flags:x}"
            })

    # 3. critters.lst frame completeness check (MR loose + parent critter.dat)
    crit_lst = MR_RU / "mods" / "mr" / "art" / "critters" / "critters.lst"
    mr_art_crit = MR_RU / "mods" / "mr" / "art" / "critters"
    parent_crit_dat = MR_RU.parent / "critter.dat"
    all_art = set()
    if parent_crit_dat.exists():
        for k in read_dat2_entries(parent_crit_dat):
            if k.startswith("art\\critters\\"):
                all_art.add(k.split("\\")[-1])
    if mr_art_crit.exists():
        for f in mr_art_crit.iterdir():
            all_art.add(f.name.lower())

    crit_lines = []
    if crit_lst.exists():
        crit_lines = [ln.split(",")[0].strip().lower() for ln in crit_lst.read_text(encoding="cp1251", errors="replace").splitlines() if ln.strip()]
        def has_anim(base, suf):
            return (f"{base}{suf}.frm" in all_art) or (f"{base}{suf}.fr0" in all_art)
        for idx, base in enumerate(crit_lines):
            if base == "reserv":
                continue
            if idx >= 100 or not has_anim(base, "aa"):
                miss = [s for s in ("aa", "ab", "ba", "bb", "bd", "bo", "bp", "ch", "cj") if not has_anim(base, s)]
                if miss:
                    anomalies.append({
                        "kind": "CRITTER_MISSING_ANIMS",
                        "path": f"critters.lst[{idx}]:{base}",
                        "detail": f"missing={','.join(miss)}"
                    })

    an_path = OUT_DIR / "anomalies_index.csv"
    with open(an_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "path", "detail"])
        w.writeheader()
        w.writerows(anomalies)

    # Check sfall.dat / ce.dat scripts too
    dat_scripts = {}
    for dname in ["sfall.dat", "ce.dat", "f2_res.dat"]:
        dp = MR_RU / dname
        if dp.exists():
            ents = read_dat2_entries(dp)
            dat_scripts[dname] = sorted(k for k in ents if k.endswith(".int"))

    # Summary JSON
    summary = {
        "int_count": len(int_files),
        "map_count": len(map_files),
        "proto_counts": dict(pro_counts),
        "critters_lst_lines": len(crit_lines),
        "hooks_and_mem_rows": len(hooks_mem_rows),
        "anomalies_rows": len(anomalies),
        "dat_scripts": dat_scripts,
        "top_interesting_opcodes": global_op_counts.most_common(40),
        "top_sfall_funcs": global_sfall_funcs.most_common(40),
        "gl_hs_summary": [
            {
                "file": fn, "size": sz,
                "procs": inf["procs"][:15],
                "hooks": inf["hooks"],
                "mem_ops": inf["mem_ops"],
                "repeat": inf["repeat_vals"],
                "type": inf["type_vals"],
                "sfall_funcs": dict(inf["sfall_funcs"]),
                "ini_keys": inf["ini_keys"],
                "sfall_globals": inf["sfall_globals"],
                "saved_arrays": inf["saved_arrays"],
            }
            for fn, sz, inf in gl_hs_scripts
        ],
    }
    sum_path = OUT_DIR / "summary_stats.json"
    sum_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== INDEX COMPLETE ===")
    for fp in [si_path, hm_path, an_path, sum_path]:
        sha = hashlib.sha256(fp.read_bytes()).hexdigest()
        print(f"  {fp.name:24s} {fp.stat().st_size:9d} B  SHA256={sha}")
    print(f"\nCounts: .int={len(int_files)}, .map={len(map_files)}, .pro={sum(pro_counts.values())}, hooks_mem={len(hooks_mem_rows)}, anomalies={len(anomalies)}")
    print("Top rare opcodes:", global_op_counts.most_common(20))
    print("Top sfall_func*:", global_sfall_funcs.most_common(20))
    print("sfall.dat/ce.dat scripts:", dat_scripts)


if __name__ == "__main__":
    main()
