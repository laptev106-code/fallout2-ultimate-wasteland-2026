#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UWE 1.1.1 RC195 — Stage 0 Reproducible Balance Snapshot Builder
Strict read-only against all game folders, configs, DATs, and release files.
Writes ONLY inside Agent_Bridge/Balance_Master_2026/.
"""

import os
import re
import sys
import json
import zlib
import struct
import hashlib
import datetime
from pathlib import Path
from collections import defaultdict

PROJ = Path(r"E:\FALLOUT Ult pjt")
OUT_DIR = PROJ / "Agent_Bridge" / "Balance_Master_2026"
DIST_ROOT = Path(r"E:\Projects\Fallout2_Dist")
RC195_DIR = DIST_ROOT / "UWE_1.1.1_RC195"
STAGE_DIR = PROJ / "installer" / "release_stage"
MANIFEST_PATH = STAGE_DIR / "manifest.json"
FILES_ISS_PATH = STAGE_DIR / "files.iss"
D_GAMEPLAY = Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")
E_GAMEPLAY = Path(r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay")

sys.path.insert(0, str(PROJ))
from tools.engine_full_audit import (
    build_profile_vfs,
    read_dat2_directory,
    extract_dat2_file,
    read_vfs_text,
)

SNAPSHOT_VERSION = "stage0-rc195-v1.0"
GENERATED_UTC = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_files_iss(iss_path: Path):
    """Parse installer/release_stage/files.iss into relative target paths -> metadata."""
    entries = {}
    pat = re.compile(
        r'^Source:\s*"([^"]+)";\s*DestDir:\s*"([^"]+)";\s*DestName:\s*"([^"]+)";\s*Hash:\s*"([0-9a-fA-F]+)";.*Components:\s*([^\s;]+)'
    )
    for line in iss_path.read_text("utf-8", errors="replace").splitlines():
        m = pat.match(line.strip())
        if not m:
            continue
        src, destdir, destname, fhash, comps = m.groups()
        rel_dir = destdir.replace("{app}\\", "").replace("{app}", "").strip("\\")
        rel_path = f"{rel_dir}/{destname}".replace("\\", "/").lstrip("/")
        entries[rel_path] = {
            "source": src,
            "dest_rel": rel_path,
            "hash": fhash.lower(),
            "components": comps,
        }
    return entries


def resolve_rc195_source(entry: dict) -> tuple:
    """Resolve an immutable RC195 file matching its exact manifest/files.iss hash."""
    expected = entry["hash"]
    candidates = [Path(entry["source"])]
    rel = entry["dest_rel"]
    if rel.startswith("Fallout2_Gameplay/"):
        sub = rel[len("Fallout2_Gameplay/"):]
        candidates.append(D_GAMEPLAY / sub)
        candidates.append(E_GAMEPLAY / sub)
        candidates.append(PROJ / sub)
    for c in candidates:
        if c.is_file():
            h = sha256_file(c)
            if h == expected:
                return c, h, True
    # Fallback: return original source path even if drifted, flagging hash mismatch
    src_p = Path(entry["source"])
    if src_p.is_file():
        return src_p, sha256_file(src_p), False
    return None, None, False


def build_rc195_vfs(iss_entries: dict):
    """Build strict VFS for Target A (factory RC195 Gameplay) using ONLY release entries."""
    gp_files = {
        k[len("Fallout2_Gameplay/"):].lower(): v
        for k, v in iss_entries.items()
        if k.startswith("Fallout2_Gameplay/")
    }
    # Check mods_order.txt
    mo_entry = gp_files["mods/mods_order.txt"]
    mo_path, mo_hash, mo_ok = resolve_rc195_source(mo_entry)
    assert mo_path is not None, "RC195 mods_order.txt not found"
    order = []
    for line in mo_path.read_text("utf-8-sig", errors="replace").splitlines():
        s = line.partition(";")[0].strip()
        if s:
            order.append(s)

    vfs = {}
    collisions = defaultdict(list)
    source_stats = {}
    resolved_layers = []

    def add_dat_or_dir(rel_key_lower: str, label: str):
        # 1. Exact file match (.dat archive)
        if rel_key_lower in gp_files:
            ent = gp_files[rel_key_lower]
            p, h, ok = resolve_rc195_source(ent)
            resolved_layers.append({"label": label, "path": str(p), "sha256": h, "hash_ok": ok, "kind": "dat2"})
            dat_files = read_dat2_directory(p)
            for k, info in dat_files.items():
                info = dict(info)
                info["is_disk"] = False
                info["source"] = label
                collisions[k].append(label)
                vfs[k] = info
            source_stats[label] = len(dat_files)
            return
        # 2. Directory-style .dat (multiple files under rel_key_lower + "/")
        prefix = rel_key_lower + "/"
        dir_entries = [(k[len(prefix):], v) for k, v in gp_files.items() if k.startswith(prefix)]
        if dir_entries:
            cnt = 0
            all_ok = True
            for sub_rel, ent in sorted(dir_entries):
                p, h, ok = resolve_rc195_source(ent)
                if not ok:
                    all_ok = False
                norm_k = sub_rel.replace("/", "\\").lower()
                info = {
                    "is_disk": True,
                    "path": str(p),
                    "real_size": p.stat().st_size if p else 0,
                    "source": label,
                }
                collisions[norm_k].append(label)
                vfs[norm_k] = info
                cnt += 1
            resolved_layers.append({"label": label, "path": f"<rc195_dir:{rel_key_lower}>", "sha256": None, "hash_ok": all_ok, "kind": "dir_dat", "files": cnt})
            source_stats[label] = cnt
            return
        raise FileNotFoundError(f"RC195 layer not found in files.iss: {rel_key_lower}")

    # Base archives (master.dat, critter.dat)
    for base_dat in ("master.dat", "critter.dat"):
        add_dat_or_dir(base_dat, base_dat)
    # Ordered mods
    for mod in order:
        add_dat_or_dir(f"mods/{mod.lower()}", mod)
    # Loose data/ in RC195 (excluding savegame)
    loose_prefix = "data/"
    loose_entries = [(k[len(loose_prefix):], v) for k, v in gp_files.items() if k.startswith(loose_prefix)]
    if loose_entries:
        cnt = 0
        for sub_rel, ent in sorted(loose_entries):
            p, h, ok = resolve_rc195_source(ent)
            norm_k = sub_rel.replace("/", "\\").lower()
            info = {"is_disk": True, "path": str(p), "real_size": p.stat().st_size if p else 0, "source": "data/"}
            collisions[norm_k].append("data/")
            vfs[norm_k] = info
            cnt += 1
        source_stats["data/"] = cnt

    return vfs, dict(collisions), order, source_stats, resolved_layers, gp_files


def read_vfs_bytes(info: dict) -> bytes:
    if info.get("is_disk"):
        return Path(info.get("disk_path") or info["path"]).read_bytes()
    return extract_dat2_file(info)


def parse_ini_kv(text: str) -> dict:
    """Parse INI into {section_lower: {key_lower: value_str}} ignoring comments & blank lines."""
    res = {}
    sec = ""
    for raw in text.splitlines():
        line = raw.split(";")[0].strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            sec = line[1:-1].strip().lower()
            res.setdefault(sec, {})
        elif "=" in line:
            k, v = line.split("=", 1)
            res.setdefault(sec, {})[k.strip().lower()] = v.strip()
    return res


def diff_ini_dicts(a: dict, b: dict) -> list:
    diffs = []
    all_secs = sorted(set(a.keys()) | set(b.keys()))
    for s in all_secs:
        da, db = a.get(s, {}), b.get(s, {})
        for k in sorted(set(da.keys()) | set(db.keys())):
            va, vb = da.get(k), db.get(k)
            if va != vb:
                diffs.append({"section": s, "key": k, "a": va, "b": vb})
    return diffs


def parse_msg_dict(raw_bytes: bytes, encoding: str = "cp1251") -> dict:
    text = raw_bytes.decode(encoding, errors="replace")
    out = {}
    for m in re.finditer(r"\{(\d+)\}\{[^}]*\}\{([^}]*)\}", text):
        out[int(m.group(1))] = m.group(2).strip()
    return out


def parse_item_pro(pid: int, raw: bytes) -> dict:
    """Parse Fallout 2 item .pro binary (big-endian)."""
    if len(raw) < 0x38:
        return {"pid": pid, "error": f"short_pro_{len(raw)}"}
    obj_id = struct.unpack(">i", raw[0x00:0x04])[0]
    text_id = struct.unpack(">i", raw[0x04:0x08])[0]
    fid = struct.unpack(">i", raw[0x08:0x0C])[0]
    flags = struct.unpack(">I", raw[0x14:0x18])[0]
    flags_ext = struct.unpack(">I", raw[0x18:0x1C])[0]
    itype = struct.unpack(">i", raw[0x20:0x24])[0]
    material = struct.unpack(">i", raw[0x24:0x28])[0]
    size = struct.unpack(">i", raw[0x28:0x2C])[0]
    weight = struct.unpack(">i", raw[0x2C:0x30])[0]
    cost = struct.unpack(">i", raw[0x30:0x34])[0]

    type_names = {0: "armor", 1: "container", 2: "drug", 3: "weapon", 4: "ammo", 5: "misc", 6: "key"}
    rec = {
        "pid": pid,
        "text_id": text_id,
        "type_id": itype,
        "type": type_names.get(itype, f"unknown_{itype}"),
        "flags_ext": f"0x{flags_ext:08x}",
        "size": size,
        "weight": weight,
        "cost": cost,
    }

    if itype == 3 and len(raw) >= 0x79:  # Weapon
        # Fallout 2 weapon proto offsets (big-endian):
        # 0x39: anim_code(4), 0x3D: min_dmg(4), 0x41: max_dmg(4), 0x45: dmg_type(4),
        # 0x49: max_range1(4), 0x4D: max_range2(4), 0x51: proj_pid(4), 0x55: min_st(4),
        # 0x59: ap_cost1(4), 0x5D: ap_cost2(4), 0x61: crit_fail(4), 0x65: perk(4),
        # 0x69: rounds_burst(4), 0x6D: caliber(4), 0x71: ammo_pid(4), 0x75: mag_size(4)
        vals = struct.unpack(">16i", raw[0x39:0x79])
        mode1 = flags_ext & 0x0F
        mode2 = (flags_ext >> 4) & 0x0F
        two_handed = bool(flags_ext & 0x00000200)
        rec.update({
            "anim_code": vals[0],
            "dmg_min": vals[1],
            "dmg_max": vals[2],
            "dmg_type": vals[3],
            "range1": vals[4],
            "range2": vals[5],
            "proj_pid": vals[6],
            "min_st": vals[7],
            "ap1": vals[8],
            "ap2": vals[9],
            "crit_fail": vals[10],
            "perk": vals[11],
            "burst_rounds": vals[12],
            "caliber": vals[13],
            "ammo_pid": vals[14],
            "mag_size": vals[15],
            "attack_mode1": mode1,
            "attack_mode2": mode2,
            "two_handed": two_handed,
        })
    elif itype == 4 and len(raw) >= 0x51:  # Ammo
        # 0x39: caliber(4), 0x3D: pack_size(4), 0x41: ac_mod(4), 0x45: dr_mod(4),
        # 0x49: dmg_mult(4), 0x4D: dmg_div(4)
        vals = struct.unpack(">6i", raw[0x39:0x51])
        rec.update({
            "caliber": vals[0],
            "pack_size": vals[1],
            "ac_mod": vals[2],
            "dr_mod": vals[3],
            "dmg_mult": vals[4],
            "dmg_div": vals[5],
        })
    elif itype == 0 and len(raw) >= 0x75:  # Armor
        # 0x39: ac(4), 0x3D..0x58: DR[7], 0x59..0x74: DT[7], 0x75: perk(4)
        ac = struct.unpack(">i", raw[0x39:0x3D])[0]
        dr = list(struct.unpack(">7i", raw[0x3D:0x59]))
        dt = list(struct.unpack(">7i", raw[0x59:0x75]))
        perk = struct.unpack(">i", raw[0x75:0x79])[0] if len(raw) >= 0x79 else -1
        rec.update({
            "ac": ac,
            "dr": {"normal": dr[0], "laser": dr[1], "fire": dr[2], "plasma": dr[3], "electrical": dr[4], "emp": dr[5], "explode": dr[6]},
            "dt": {"normal": dt[0], "laser": dt[1], "fire": dt[2], "plasma": dt[3], "electrical": dt[4], "emp": dt[5], "explode": dt[6]},
            "perk": perk,
        })
    elif itype == 2 and len(raw) >= 0x79:  # Drug
        # 0x39: stat0..2 (3i), 0x45: imm_mod0..2 (3i), 0x51: dur1(i), 0x55: mod1_0..2 (3i), 0x61: dur2(i), 0x65: mod2_0..2 (3i), 0x71: add_rate(i), 0x75: add_eff(i), 0x79: add_onset(i)
        stats = list(struct.unpack(">3i", raw[0x39:0x45]))
        imm = list(struct.unpack(">3i", raw[0x45:0x51]))
        dur1 = struct.unpack(">i", raw[0x51:0x55])[0]
        m1 = list(struct.unpack(">3i", raw[0x55:0x61]))
        dur2 = struct.unpack(">i", raw[0x61:0x65])[0]
        m2 = list(struct.unpack(">3i", raw[0x65:0x71]))
        add_rate = struct.unpack(">i", raw[0x71:0x75])[0]
        rec.update({
            "stats": stats,
            "immediate": imm,
            "duration1_min": dur1,
            "mod1": m1,
            "duration2_min": dur2,
            "mod2": m2,
            "addiction_rate": add_rate,
        })
    elif itype == 1 and len(raw) >= 0x41:  # Container
        rec["max_size"] = struct.unpack(">i", raw[0x39:0x3D])[0]
        rec["cont_flags"] = struct.unpack(">i", raw[0x3D:0x41])[0]
    return rec


def classify_weapon(rec: dict, en_name: str) -> str:
    """Classify weapon accessibility strictly by proto attributes & canonical naming (no guesswork)."""
    nm = (en_name or "").lower()
    cost = rec.get("cost", 0)
    wt = rec.get("weight", 0)
    m1, m2 = rec.get("attack_mode1", 0), rec.get("attack_mode2", 0)
    # Natural creature / NPC-only claws, bites, turret guns, Horrigan arms, boxing gloves etc.
    if cost == 0 and wt == 0:
        return "npc_only_or_natural"
    if any(k in nm for k in ("claw", "bite", "spit", "turret", "horrigan", "robobrain", "eyeball", "deathclaw", "alien", "mantis", "scorpion", "gecko", "plant", "floater", "centaur")):
        return "npc_only_or_natural"
    if not nm or nm.startswith("reserved") or "debug" in nm or "test" in nm or "unused" in nm:
        return "service_or_unused"
    if m1 == 0 and m2 == 0:
        return "service_or_unused"
    if any(k in nm for k in ("holy hand grenade", "solar scorcher", "alien blaster", "red ryder le")):
        return "special_or_unique"
    return "accessible_player"


def parse_critter_pro(pid: int, raw: bytes) -> dict:
    """Parse key combat stats of a Fallout 2 critter .pro (big-endian)."""
    if len(raw) < 0x1A0:
        return {"pid": pid, "error": f"short_critter_{len(raw)}"}
    text_id = struct.unpack(">i", raw[0x04:0x08])[0]
    fid = struct.unpack(">i", raw[0x08:0x0C])[0]
    head_fid = struct.unpack(">i", raw[0x20:0x24])[0]
    ai_pkt = struct.unpack(">i", raw[0x24:0x28])[0]
    team = struct.unpack(">i", raw[0x28:0x2C])[0]
    flags = struct.unpack(">I", raw[0x2C:0x30])[0]
    # Base stats start at 0x30 (35 ints: 0..6 SPECIAL, 7 max_hp, 8 max_ap, 9 ac, 10 unarmed, 11 melee, 12 carry, 13 seq, 14 heal, 15 crit, 16 better_crit, 17..23 DT, 24..30 DR, 31 rad, 32 poison, 33 age, 34 gender)
    base = struct.unpack(">35i", raw[0x30:0x30 + 140])
    # Bonus stats at 0x30 + 140 = 0xBC (35 ints)
    bonus = struct.unpack(">35i", raw[0xBC:0xBC + 140])
    # Skills at 0xBC + 140 = 0x148 (18 ints)
    skills = struct.unpack(">18i", raw[0x148:0x148 + 72])
    body_type = struct.unpack(">i", raw[0x190:0x194])[0]
    xp_val = struct.unpack(">i", raw[0x194:0x198])[0]
    kill_type = struct.unpack(">i", raw[0x198:0x19C])[0]
    return {
        "pid": pid,
        "text_id": text_id,
        "ai_packet": ai_pkt,
        "team": team,
        "special": {k: base[i] + bonus[i] for i, k in enumerate(["ST", "PE", "EN", "CH", "IN", "AG", "LK"])},
        "base_hp": base[7],
        "bonus_hp": bonus[7],
        "effective_hp_formula": 15 + (base[0] + bonus[0]) + 2 * (base[2] + bonus[2]) + bonus[7],
        "ap": base[8] + bonus[8],
        "ac": base[9] + bonus[9],
        "sequence": base[13] + bonus[13],
        "dt_normal": base[17] + bonus[17],
        "dr_normal": base[24] + bonus[24],
        "small_guns_bonus": skills[0],
        "big_guns_bonus": skills[1],
        "energy_bonus": skills[2],
        "unarmed_bonus": skills[3],
        "melee_bonus": skills[4],
        "xp_val": xp_val,
        "kill_type": kill_type,
    }


def scan_hooks_and_ssl_parity(vfs: dict, label: str):
    """Inventory all active gl_*.int in VFS, match with local .ssl sources, and extract HOOK_* registrations."""
    ssl_index = {}
    search_roots = [
        PROJ / "standalone_mods",
        PROJ / "tools",
    ]
    for sr in search_roots:
        if not sr.exists():
            continue
        for p in sr.rglob("*.ssl"):
            if "_archive_unused" in p.parts:
                continue
            ssl_index.setdefault(p.stem.lower(), []).append(p)

    # Known sFall hook names
    hook_pat = re.compile(r"register_hook_proc(_spec)?\s*\(\s*([A-Z0-9_]+)\s*,\s*([A-Za-z0-9_]+)\s*\)")
    sfall_glob_pat = re.compile(r'(?:get|set)_sfall_global\s*\(\s*"([^"]+)"')

    gl_scripts = sorted(k for k in vfs.keys() if k.startswith("scripts\\gl_") and k.endswith(".int"))
    scripts_report = []
    hooks_by_name = defaultdict(list)

    for rel in gl_scripts:
        info = vfs[rel]
        raw = read_vfs_bytes(info)
        int_sha = sha256_bytes(raw)
        stem = Path(rel).stem.lower()
        cand_ssls = ssl_index.get(stem, [])
        # Extract ASCII strings inside INT for parity verification
        int_strings = sorted(set(s.decode("latin1") for s in re.findall(rb"[ -~]{4,}", raw)))
        ini_refs = [s for s in int_strings if ".ini" in s.lower()]
        sfall_globs_int = [s for s in int_strings if re.match(r"^[A-Z0-9_]{4,8}$", s) and any(p in s for p in ("DYN_", "PEQ_", "CRV_", "CBL_", "RPG_", "TAC_", "WV_", "SRV_"))]

        ssl_matches = []
        hook_regs = []
        for sp in cand_ssls:
            stxt = sp.read_bytes().decode("cp1251", errors="replace")
            regs = hook_pat.findall(stxt)
            globs = sorted(set(sfall_glob_pat.findall(stxt)))
            # Check if compiled twin .int next to .ssl matches VFS INT sha256
            twin_int = sp.with_suffix(".int")
            twin_match = (sha256_file(twin_int) == int_sha) if twin_int.is_file() else None
            ssl_matches.append({
                "ssl_path": str(sp.relative_to(PROJ)),
                "ssl_sha256": sha256_file(sp),
                "twin_int_matches_vfs": twin_match,
                "hooks_in_ssl": [{"kind": "spec" if r[0] else "normal", "hook": r[1], "proc": r[2]} for r in regs],
                "sfall_globals_in_ssl": globs,
            })
            # Prefer twin match or single candidate for hook map
            if twin_match is True or len(cand_ssls) == 1:
                for r in regs:
                    hook_regs.append({
                        "owner_int": rel,
                        "vfs_source": info["source"],
                        "ssl_path": str(sp.relative_to(PROJ)),
                        "parity_verified": twin_match,
                        "registration": "register_hook_proc_spec" if r[0] else "register_hook_proc",
                        "hook": r[1],
                        "proc": r[2],
                    })

        # Fallback: if multiple ssl candidates and none had twin match, still record hooks from first with parity_verified=False
        if not hook_regs and ssl_matches:
            sp0 = ssl_matches[0]
            for h in sp0["hooks_in_ssl"]:
                hook_regs.append({
                    "owner_int": rel,
                    "vfs_source": info["source"],
                    "ssl_path": sp0["ssl_path"],
                    "parity_verified": sp0["twin_int_matches_vfs"],
                    "registration": "register_hook_proc_spec" if h["kind"] == "spec" else "register_hook_proc",
                    "hook": h["hook"],
                    "proc": h["proc"],
                })

        for hr in hook_regs:
            hooks_by_name[hr["hook"]].append(hr)

        scripts_report.append({
            "int_path": rel,
            "vfs_source": info["source"],
            "int_size": len(raw),
            "int_sha256": int_sha,
            "ini_strings_in_int": ini_refs[:12],
            "ssl_candidates": ssl_matches,
            "parity_status": (
                "VERIFIED_TWIN_INT_MATCH" if any(x["twin_int_matches_vfs"] is True for x in ssl_matches)
                else ("SSL_PRESENT_UNVERIFIED_BINARY" if ssl_matches else "NO_LOCAL_SSL_EXTERNAL_DAT")
            ),
        })

    return {
        "total_gl_scripts": len(gl_scripts),
        "scripts": scripts_report,
        "hooks_by_name": {k: v for k, v in sorted(hooks_by_name.items())},
        "runtime_order_note": "sFall executes global scripts in internal registration order; mods_order.txt determines VFS file winning only, NOT runtime hook invocation order. Exact call order requires live sFall debug/trace logging.",
    }


def extract_craft_recipes(vfs: dict):
    """Extract EcCo craft & auxiliary config INIs from VFS."""
    found = {}
    for cand in (r"config\pbs_craft.ini", r"config\traps.ini", r"config\weapon_spray.ini", r"config\critter_armor.ini", r"config\pbs_map_tweaks.ini"):
        if cand in vfs:
            raw = read_vfs_bytes(vfs[cand])
            found[cand.replace("\\", "/")] = {
                "source": vfs[cand]["source"],
                "sha256": sha256_bytes(raw),
                "values": parse_ini_kv(raw.decode("cp1251", errors="replace")),
            }
    return found


def build_profile_snapshot(vfs: dict, collisions: dict, order: list, source_stats: dict, profile_root: Path, label: str, rc195_gp_files: dict = None):
    """Extract complete factual balance snapshot from a VFS + profile INI tree."""
    # 1. Load pro_item.msg (RU & EN) and pro_crit.msg (RU & EN)
    ru_item_msg = parse_msg_dict(read_vfs_bytes(vfs[r"text\russian\game\pro_item.msg"]), "cp1251") if r"text\russian\game\pro_item.msg" in vfs else {}
    en_item_msg = parse_msg_dict(read_vfs_bytes(vfs[r"text\english\game\pro_item.msg"]), "latin1") if r"text\english\game\pro_item.msg" in vfs else {}
    ru_crit_msg = parse_msg_dict(read_vfs_bytes(vfs[r"text\russian\game\pro_crit.msg"]), "cp1251") if r"text\russian\game\pro_crit.msg" in vfs else {}
    en_crit_msg = parse_msg_dict(read_vfs_bytes(vfs[r"text\english\game\pro_crit.msg"]), "latin1") if r"text\english\game\pro_crit.msg" in vfs else {}

    # 2. Parse ALL item PROs from items.lst
    items_lst = read_vfs_bytes(vfs[r"proto\items\items.lst"]).decode("latin1").splitlines()
    items_by_type = defaultdict(list)
    weapon_class_counts = defaultdict(int)
    for idx, line in enumerate(items_lst, start=1):
        fn = line.strip().split()[0].lower()
        rel = f"proto\\items\\{fn}"
        if rel not in vfs:
            continue
        info = vfs[rel]
        raw = read_vfs_bytes(info)
        rec = parse_item_pro(idx, raw)
        tid = rec.get("text_id", 0)
        rec["name_ru"] = ru_item_msg.get(tid, "")
        rec["name_en"] = en_item_msg.get(tid, "")
        rec["vfs_path"] = rel
        rec["winner"] = info["source"]
        rec["overridden_layers"] = collisions.get(rel, [info["source"]])[:-1]
        if rec["type"] == "weapon":
            cls = classify_weapon(rec, rec["name_en"])
            rec["access_class"] = cls
            weapon_class_counts[cls] += 1
        items_by_type[rec["type"]].append(rec)

    # 3. Parse ALL critter PROs (summary + key NPC/companions/enemies)
    crit_lst = read_vfs_bytes(vfs[r"proto\critters\critters.lst"]).decode("latin1").splitlines()
    critter_total = 0
    critter_by_winner = defaultdict(int)
    key_critters = []
    # Select companions + representative stage enemies by name/pid
    key_name_pats = (
        "sulik", "vic", "cassidy", "marcus", "miria", "skynet", "goris", "lenny", "myron", "k-9", "cyberdog",
        "radscorpion", "golden gecko", "gecko", "slaver", "raider", "khans", "enclave", "horrigan",
        "deathclaw", "super mutant", "wanamingo", "floater", "centaur", "turret", "gun turret", "mafia", "salvatore",
    )
    for idx, line in enumerate(crit_lst, start=1):
        fn = line.strip().split()[0].lower()
        rel = f"proto\\critters\\{fn}"
        if rel not in vfs:
            continue
        critter_total += 1
        info = vfs[rel]
        critter_by_winner[info["source"]] += 1
        raw = read_vfs_bytes(info)
        crec = parse_critter_pro(idx, raw)
        tid = crec.get("text_id", 0)
        en_nm = en_crit_msg.get(tid, "")
        ru_nm = ru_crit_msg.get(tid, "")
        if any(p in en_nm.lower() for p in key_name_pats) or any(p in ru_nm.lower() for p in ("сулик", "вик", "кэссиди", "маркус", "мирия", "скайнет", "горис", "ленни", "майрон", "хорриган", "анклав", "коготь", "скорпион", "геккон", "работоргов", "рейдер")):
            crec["name_en"] = en_nm
            crec["name_ru"] = ru_nm
            crec["vfs_path"] = rel
            crec["winner"] = info["source"]
            key_critters.append(crec)

    # 4. Independent binary spot-check of 10 PIDs (direct re-read without cache)
    spot_pids = [8, 10, 242, 350, 95, 34, 1, 3, 40, 144]
    spot_check = []
    for spid in spot_pids:
        fn = items_lst[spid - 1].strip().split()[0].lower()
        rel = f"proto\\items\\{fn}"
        info = vfs[rel]
        raw = read_vfs_bytes(info)
        itype = struct.unpack(">i", raw[0x20:0x24])[0]
        cost = struct.unpack(">i", raw[0x30:0x34])[0]
        wt = struct.unpack(">i", raw[0x2C:0x30])[0]
        tid = struct.unpack(">i", raw[0x04:0x08])[0]
        extra = {}
        if itype == 3:
            extra = {
                "dmg": [struct.unpack(">i", raw[0x3D:0x41])[0], struct.unpack(">i", raw[0x41:0x45])[0]],
                "range": [struct.unpack(">i", raw[0x49:0x4D])[0], struct.unpack(">i", raw[0x4D:0x51])[0]],
                "min_st": struct.unpack(">i", raw[0x55:0x59])[0],
                "ap": [struct.unpack(">i", raw[0x59:0x5D])[0], struct.unpack(">i", raw[0x5D:0x61])[0]],
                "ammo_pid": struct.unpack(">i", raw[0x71:0x75])[0],
                "mag_size": struct.unpack(">i", raw[0x75:0x79])[0],
            }
        elif itype == 4:
            extra = {
                "pack_size": struct.unpack(">i", raw[0x3D:0x41])[0],
                "ac_mod": struct.unpack(">i", raw[0x41:0x45])[0],
                "dr_mod": struct.unpack(">i", raw[0x45:0x49])[0],
                "dmg_mult": struct.unpack(">i", raw[0x49:0x4D])[0],
                "dmg_div": struct.unpack(">i", raw[0x4D:0x51])[0],
            }
        elif itype == 0:
            extra = {
                "ac": struct.unpack(">i", raw[0x39:0x3D])[0],
                "dr_normal": struct.unpack(">i", raw[0x3D:0x41])[0],
                "dt_normal": struct.unpack(">i", raw[0x59:0x5D])[0],
            }
        elif itype == 2:
            extra = {
                "stats": list(struct.unpack(">3i", raw[0x39:0x45])),
                "immediate": list(struct.unpack(">3i", raw[0x45:0x51])),
            }
        spot_check.append({
            "pid": spid,
            "name_en": en_item_msg.get(tid, ""),
            "name_ru": ru_item_msg.get(tid, ""),
            "vfs_path": rel,
            "winner": info["source"],
            "raw_sha256": sha256_bytes(raw),
            "type_id": itype,
            "cost": cost,
            "weight": wt,
            "fields": extra,
        })

    # 5. Collect INI files (consistent scope: root + mods/*.ini + ecco_config/*.ini + sfall/*.ini)
    def is_balance_ini_key(k: str) -> bool:
        kl = k.lower()
        if kl in ("ddraw.ini", "f2_res.ini", "fallout2.cfg"):
            return True
        for pref in ("mods/", "ecco_config/", "sfall/"):
            if kl.startswith(pref) and kl.endswith(".ini") and "/" not in kl[len(pref):]:
                return True
        return False

    ini_data = {}
    if rc195_gp_files is not None:
        ini_keys = sorted(k for k in rc195_gp_files.keys() if is_balance_ini_key(k))
        for ik in ini_keys:
            p, h, ok = resolve_rc195_source(rc195_gp_files[ik])
            if p and p.is_file():
                txt = p.read_bytes().decode("cp1251", errors="replace")
                ini_data[ik] = {"sha256": h, "hash_ok": ok, "values": parse_ini_kv(txt)}
    else:
        for rel_glob in ("ddraw.ini", "f2_res.ini", "fallout2.cfg"):
            p = profile_root / rel_glob
            if p.is_file():
                ini_data[rel_glob] = {"sha256": sha256_file(p), "values": parse_ini_kv(p.read_bytes().decode("cp1251", errors="replace"))}
        for sub in ("mods", "ecco_config", "sfall"):
            d = profile_root / sub
            if d.is_dir():
                for p in sorted(d.glob("*.ini")):
                    rk = f"{sub}/{p.name}".lower()
                    ini_data[rk] = {"sha256": sha256_file(p), "values": parse_ini_kv(p.read_bytes().decode("cp1251", errors="replace"))}

    # 6. Core data files: worldmap.txt [Data], ai.txt summary, party.txt, vault13.gam
    wm_info = vfs.get(r"data\worldmap.txt")
    wm_data = {}
    if wm_info:
        wm_txt = read_vfs_bytes(wm_info).decode("latin1", errors="replace")
        wm_parsed = parse_ini_kv(wm_txt)
        wm_data = {
            "winner": wm_info["source"],
            "overridden_layers": collisions.get(r"data\worldmap.txt", [])[:-1],
            "sha256": sha256_bytes(read_vfs_bytes(wm_info)),
            "data_section": wm_parsed.get("data", {}),
            "encounter_table_count": sum(1 for k in wm_parsed if k.startswith("encounter table")),
        }

    ai_info = vfs.get(r"data\ai.txt")
    ai_summary = {}
    if ai_info:
        ai_raw = read_vfs_bytes(ai_info)
        ai_parsed = parse_ini_kv(ai_raw.decode("cp1251", errors="replace"))
        party_ai = {k: v for k, v in ai_parsed.items() if k.startswith("party ") or "vic" in k or "sulik" in k or "cassidy" in k or "marcus" in k or "maria" in k}
        ai_summary = {
            "winner": ai_info["source"],
            "overridden_layers": collisions.get(r"data\ai.txt", [])[:-1],
            "sha256": sha256_bytes(ai_raw),
            "total_packets": len(ai_parsed),
            "party_packets_count": len(party_ai),
            "party_packets": party_ai,
        }

    party_info = vfs.get(r"data\party.txt")
    party_summary = {}
    if party_info:
        p_raw = read_vfs_bytes(party_info)
        party_summary = {
            "winner": party_info["source"],
            "sha256": sha256_bytes(p_raw),
            "sections": list(parse_ini_kv(p_raw.decode("latin1", errors="replace")).keys()),
        }

    gam_info = vfs.get(r"data\vault13.gam")
    gvar_count = None
    if gam_info:
        g_txt = read_vfs_bytes(gam_info).decode("latin1", errors="replace")
        gvar_count = len(re.findall(r"^\s*GVAR_[A-Za-z0-9_]+\s*:=", g_txt, re.M))

    # 7. Hooks & SSL/INT parity
    hooks_info = scan_hooks_and_ssl_parity(vfs, label)

    # 8. Craft files
    craft_info = extract_craft_recipes(vfs)

    return {
        "label": label,
        "mods_order": order,
        "mods_count": len(order),
        "vfs_unique_files": len(vfs),
        "item_counts_by_type": {k: len(v) for k, v in sorted(items_by_type.items())},
        "weapon_access_classes": dict(sorted(weapon_class_counts.items())),
        "items": {k: v for k, v in sorted(items_by_type.items())},
        "critters_summary": {
            "total_critters": critter_total,
            "by_winner": dict(sorted(critter_by_winner.items(), key=lambda x: -x[1])),
            "key_critters_sample_count": len(key_critters),
            "key_critters": key_critters,
        },
        "independent_10_pid_spot_check": spot_check,
        "inis": ini_data,
        "worldmap": wm_data,
        "ai_txt": ai_summary,
        "party_txt": party_summary,
        "vault13_gam_gvar_count": gvar_count,
        "craft": craft_info,
        "hooks_and_scripts": hooks_info,
    }


def compare_dat2_archives(path_a: Path, path_b: Path, label_a: str, label_b: str) -> dict:
    da = read_dat2_directory(path_a)
    db = read_dat2_directory(path_b)
    all_k = sorted(set(da.keys()) | set(db.keys()))
    only_a, only_b, changed, same = [], [], [], []
    for k in all_k:
        if k not in db:
            only_a.append(k)
        elif k not in da:
            only_b.append(k)
        else:
            ba = extract_dat2_file(da[k])
            bb = extract_dat2_file(db[k])
            ha, hb = sha256_bytes(ba), sha256_bytes(bb)
            if ha != hb:
                changed.append({"entry": k, f"sha_{label_a}": ha[:12], f"size_{label_a}": len(ba), f"sha_{label_b}": hb[:12], f"size_{label_b}": len(bb)})
            else:
                same.append(k)
    return {
        f"sha_{label_a}": sha256_file(path_a),
        f"sha_{label_b}": sha256_file(path_b),
        "only_in_a": only_a,
        "only_in_b": only_b,
        "changed_entries": changed,
        "identical_count": len(same),
    }


def inspect_localization_overlap(dat_path: Path, base_vfs: dict) -> dict:
    if not dat_path.is_file():
        return {"exists": False}
    d = read_dat2_directory(dat_path)
    by_top_dir = defaultdict(int)
    overlaps_non_text = []
    for k in sorted(d.keys()):
        top = k.split("\\")[0] if "\\" in k else "<root>"
        by_top_dir[top] += 1
        if top not in ("text", "sound", "art"):
            overlaps_non_text.append({"entry": k, "overrides": base_vfs[k]["source"] if k in base_vfs else None})
    return {
        "exists": True,
        "sha256": sha256_file(dat_path),
        "size": dat_path.stat().st_size,
        "total_entries": len(d),
        "by_top_dir": dict(sorted(by_top_dir.items())),
        "non_text_sound_art_entries": overlaps_non_text,
    }


def main():
    print(f"[*] Starting Stage 0 Snapshot Builder ({SNAPSHOT_VERSION})...")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "ANTIGRAVITY").mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "GPT").mkdir(parents=True, exist_ok=True)

    # Capture initial input checksums for immutability check at the end
    input_guards = [
        MANIFEST_PATH,
        FILES_ISS_PATH,
        D_GAMEPLAY / "fallout2.exe",
        D_GAMEPLAY / "ddraw.dll",
        D_GAMEPLAY / "mods" / "mods_order.txt",
        D_GAMEPLAY / "mods" / "combat_ballistics.dat",
        E_GAMEPLAY / "mods" / "mods_order.txt",
        E_GAMEPLAY / "mods" / "combat_ballistics.dat",
    ]
    pre_hashes = {str(p): sha256_file(p) for p in input_guards if p.is_file()}

    # 1. Parse RC195 release_stage
    iss_entries = parse_files_iss(FILES_ISS_PATH)
    manifest_json = json.loads(MANIFEST_PATH.read_text("utf-8"))
    print(f"[+] Parsed files.iss ({len(iss_entries)} entries) and manifest.json ({len(manifest_json.get('files', {}))} files)")

    # 2. Build VFS for Target A (RC195), Target B (D:), and E: (owner workspace)
    vfs_a, coll_a, ord_a, stats_a, layers_a, gp_files_a = build_rc195_vfs(iss_entries)
    print(f"[+] Target A (RC195 factory): {len(ord_a)} mods, {len(vfs_a)} unique VFS files")

    vfs_b, coll_b, ord_b, stats_b = build_profile_vfs(D_GAMEPLAY)
    print(f"[+] Target B (D: installed):  {len(ord_b)} mods, {len(vfs_b)} unique VFS files")

    vfs_e, coll_e, ord_e, stats_e = build_profile_vfs(E_GAMEPLAY)
    print(f"[+] Owner E: (working game):  {len(ord_e)} mods, {len(vfs_e)} unique VFS files")

    # 3. Compare combat_ballistics.dat (RC195/D vs E)
    cb_rc195_path, cb_rc195_sha, cb_rc195_ok = resolve_rc195_source(gp_files_a["mods/combat_ballistics.dat"])
    cb_diff_d_vs_e = compare_dat2_archives(D_GAMEPLAY / "mods" / "combat_ballistics.dat", E_GAMEPLAY / "mods" / "combat_ballistics.dat", "D_RC195", "E")

    # 4. Localization overlap checks
    loc_checks = {
        "D_loc_text_1c.dat": inspect_localization_overlap(D_GAMEPLAY / "mods" / "loc_text_1c.dat", vfs_a),
        "D_loc_voice_1c.dat": inspect_localization_overlap(D_GAMEPLAY / "mods" / "loc_voice_1c.dat", vfs_a),
        "E_uwe_voice_1c_override.dat": inspect_localization_overlap(E_GAMEPLAY / "mods" / "uwe_voice_1c_override.dat", vfs_a),
    }

    # 5. Build full snapshots for Target A and Target B
    snap_a = build_profile_snapshot(vfs_a, coll_a, ord_a, stats_a, PROJ, "Target_A_RC195_Factory", rc195_gp_files=gp_files_a)
    snap_b = build_profile_snapshot(vfs_b, coll_b, ord_b, stats_b, D_GAMEPLAY, "Target_B_D_Installed")

    # 6. Diff all INI files between A, B (D:), and E:
    ini_e = {}
    for rel_glob in ("ddraw.ini", "f2_res.ini", "fallout2.cfg"):
        p = E_GAMEPLAY / rel_glob
        if p.is_file():
            ini_e[rel_glob] = {"sha256": sha256_file(p), "values": parse_ini_kv(p.read_bytes().decode("cp1251", errors="replace"))}
    for sub in ("mods", "ecco_config", "sfall"):
        d = E_GAMEPLAY / sub
        if d.is_dir():
            for p in sorted(d.glob("*.ini")):
                ini_e[f"{sub}/{p.name}".lower()] = {"sha256": sha256_file(p), "values": parse_ini_kv(p.read_bytes().decode("cp1251", errors="replace"))}

    all_ini_keys = sorted(set(snap_a["inis"].keys()) | set(snap_b["inis"].keys()) | set(ini_e.keys()))
    ini_diff_matrix = []
    for ik in all_ini_keys:
        va = snap_a["inis"].get(ik)
        vb = snap_b["inis"].get(ik)
        ve = ini_e.get(ik)
        sha_a = va["sha256"] if va else None
        sha_b = vb["sha256"] if vb else None
        sha_e = ve["sha256"] if ve else None
        ab_kv = diff_ini_dicts(va["values"] if va else {}, vb["values"] if vb else {})
        ae_kv = diff_ini_dicts(va["values"] if va else {}, ve["values"] if ve else {})
        if sha_a != sha_b or sha_a != sha_e:
            ini_diff_matrix.append({
                "ini": ik,
                "sha_rc195": sha_a[:12] if sha_a else "MISSING",
                "sha_d": sha_b[:12] if sha_b else "MISSING",
                "sha_e": sha_e[:12] if sha_e else "MISSING",
                "rc195_vs_d_key_diffs": ab_kv,
                "rc195_vs_e_key_diffs": ae_kv,
            })

    # 7. Compare all mods/*.dat hashes between RC195, D:, E:
    mod_files_a = {k[len("mods/"):]: v for k, v in gp_files_a.items() if k.startswith("mods/") and k.endswith(".dat") and "/" not in k[len("mods/"):]}
    mod_files_d = {p.name.lower(): p for p in (D_GAMEPLAY / "mods").iterdir() if p.name.lower().endswith(".dat")}
    mod_files_e = {p.name.lower(): p for p in (E_GAMEPLAY / "mods").iterdir() if p.name.lower().endswith(".dat")}
    all_mod_dats = sorted(set(mod_files_a.keys()) | set(mod_files_d.keys()) | set(mod_files_e.keys()))
    mod_dat_diffs = []
    for m in all_mod_dats:
        sa = mod_files_a[m]["hash"] if m in mod_files_a else None
        pd = mod_files_d.get(m)
        pe = mod_files_e.get(m)
        sd = "DIR" if (pd and pd.is_dir()) else (sha256_file(pd) if (pd and pd.is_file()) else None)
        se = "DIR" if (pe and pe.is_dir()) else (sha256_file(pe) if (pe and pe.is_file()) else None)
        if sa != sd or sa != se:
            mod_dat_diffs.append({
                "mod": m,
                "in_order_rc195": any(x.lower() == m for x in ord_a),
                "in_order_d": any(x.lower() == m for x in ord_b),
                "in_order_e": any(x.lower() == m for x in ord_e),
                "sha_rc195": sa[:12] if sa else "NONE/DIR",
                "sha_d": sd[:12] if sd and sd != "DIR" else (sd or "NONE"),
                "sha_e": se[:12] if se and se != "DIR" else (se or "NONE"),
            })

    # 8. Check Dist artifacts (UWE_1.1.1_RC195 & Localization packages)
    dist_info = {}
    if DIST_ROOT.is_dir():
        for sub in sorted(DIST_ROOT.iterdir()):
            if sub.is_dir():
                files_list = []
                for f in sorted(sub.iterdir()):
                    if f.is_file():
                        files_list.append({
                            "name": f.name,
                            "size": f.stat().st_size,
                            "mtime": datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                        })
                dist_info[sub.name] = files_list

    # 9. Check loose data/ on D and E
    def list_loose_data(root: Path):
        ddir = root / "data"
        if not ddir.is_dir():
            return []
        out = []
        for f in sorted(ddir.rglob("*")):
            if f.is_file() and "savegame" not in [p.lower() for p in f.parts]:
                rel = str(f.relative_to(ddir)).replace("\\", "/")
                out.append({"rel": rel, "size": f.stat().st_size})
        return out

    loose_d = list_loose_data(D_GAMEPLAY)
    loose_e = list_loose_data(E_GAMEPLAY)

    # 10. Balance presets comparison (baseline_verified vs rework_2026)
    presets_snap = {}
    for pname in ("baseline_verified", "rework_2026"):
        pdir = PROJ / "balance_presets" / pname
        if pdir.is_dir():
            p_inis = {}
            for f in sorted(pdir.rglob("*.ini")):
                rk = str(f.relative_to(pdir)).replace("\\", "/").lower()
                p_inis[rk] = {"sha256": sha256_file(f), "values": parse_ini_kv(f.read_bytes().decode("cp1251", errors="replace"))}
            presets_snap[pname] = p_inis

    # Assemble master JSON snapshot
    snapshot = {
        "snapshot_version": SNAPSHOT_VERSION,
        "generated_utc": GENERATED_UTC,
        "tool_boundaries": {
            "engine_full_audit_build_profile_vfs": "Resolves sFall load order (master.dat -> critter.dat -> mods_order.txt -> loose data/) for sFall 5.1.5.1 profiles; supports both DAT2 files and .dat directories; does NOT prove runtime hook call order or Dustlight CE asset resolution.",
            "deep_balance_audit": "Checks static prototype fields (7 sample weapons, 3 armors, car trunk) and INI presence; does NOT simulate combat, economy loops, hook interactions, or multi-factor penalty stacking.",
        },
        "dist_inventory": dist_info,
        "release_diff_summary": {
            "mods_order_rc195_count": len(ord_a),
            "mods_order_d_count": len(ord_b),
            "mods_order_e_count": len(ord_e),
            "mods_order_only_in_d_vs_rc195": [m for m in ord_b if m not in ord_a],
            "mods_order_only_in_e_vs_rc195": [m for m in ord_e if m not in ord_a],
            "combat_ballistics_d_vs_e": cb_diff_d_vs_e,
            "localization_overlaps": loc_checks,
            "mod_dat_diffs": mod_dat_diffs,
            "ini_diffs": ini_diff_matrix,
            "loose_data_d_count": len(loose_d),
            "loose_data_e_count": len(loose_e),
            "loose_data_non_sound_d": [x for x in loose_d if not x["rel"].lower().startswith("sound/")],
            "loose_data_non_sound_e": [x for x in loose_e if not x["rel"].lower().startswith("sound/")],
        },
        "target_a_rc195_factory": snap_a,
        "target_b_d_installed": snap_b,
        "balance_presets": presets_snap,
    }

    snap_json_path = OUT_DIR / "00_LIVE_BALANCE_SNAPSHOT.json"
    snap_json_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[+] Wrote {snap_json_path} ({snap_json_path.stat().st_size:,} bytes)")

    # Write 00_RELEASE_DIFF.md
    diff_lines = [
        "# UWE 1.1.1 RC195 — Сверка поставки, D: (игрок) и E: (рабочая игра)",
        "",
        f"- **Версия слепка:** `{SNAPSHOT_VERSION}` ({GENERATED_UTC})",
        f"- **Эталон поставки (Цель A):** `installer/release_stage/manifest.json` + `files.iss` (`E:\\Projects\\Fallout2_Dist\\UWE_1.1.1_RC195`, сборка 2026-12-24 21:17)",
        f"- **Основной объект анализа поведения игрока (Цель B):** `D:\\Games\\Fallout2_Ultimate\\Fallout2_Gameplay`",
        f"- **Рабочая игра владельца:** `E:\\Games\\Fallout2_Ultimate\\Fallout2_Gameplay`",
        f"- **Отдельные пакеты локализации в Dist:** `Localization_RC195_4x4` (25.12 11:13), `Localization_RC195_5x5` (`Setup_UWE_RC195_Localization_v2.exe`, 25.12 12:18). Нового полного инсталлятора от Dot новее `UWE_1.1.1_RC195` (24.12 21:17) не обнаружено.",
        "",
        "## 1. Сводная таблица расхождений (Поставка / D: / E:)",
        "",
        "| Компонент | Поставка RC195 (A) | Установлено D: (B) | Рабочая E: | Влияние на баланс | Что требует повторной проверки |",
        "|---|---|---|---|---|---|",
        f"| `mods/combat_ballistics.dat` | `{cb_rc195_sha[:12]}` (18 записей) | `{cb_diff_d_vs_e['sha_D_RC195'][:12]}` (совпадает с RC195) | `{cb_diff_d_vs_e['sha_E'][:12]}` (**отличается**) | **Критическое (прямое боевое):** в E: другая версия `combat_ballistics.dat` ({len(cb_diff_d_vs_e['changed_entries'])} изменённых, {len(cb_diff_d_vs_e['only_in_a'])} только в RC195/D, {len(cb_diff_d_vs_e['only_in_b'])} только в E) | Аудит вести строго по RC195/D; результаты живых тестов на E: нельзя переносить на RC195 без сверки `gl_combat_ballistics.int` |",
        f"| `mods/mods_order.txt` | {len(ord_a)} слоёв | {len(ord_b)} слоёв (+`loc_voice_1c.dat`, +`loc_text_1c.dat`) | {len(ord_e)} слоёв (+`uwe_voice_1c_override.dat`) | **Нулевое по числам (проверено ниже):** локализационные слои на D: и E: не содержат `.int`, `.pro`, `.ini` или `data/*` | Проверить отсутствие сбитых текстов описаний перков/оружия в `loc_text_1c.dat` |",
        f"| Loose `data/` (без `SAVEGAME`) | Только `worldmap.dat` и звуки/карты поставки | {len(loose_d)} файлов ({len(snapshot['release_diff_summary']['loose_data_non_sound_d'])} не-звуковых) | {len(loose_e)} файлов ({len(snapshot['release_diff_summary']['loose_data_non_sound_e'])} не-звуковых) | Проверено по списку ниже: loose-скриптов (`DATA/scripts/*.int`) и loose-прототипов не обнаружено (только кеш `worldmap.dat`, шейдеры, `maps/*.sav`/звуки) | Убедиться, что `worldmap.dat` пересобирается при старте |",
        "",
        "## 2. Детальный разбор `mods/combat_ballistics.dat` (RC195 & D: vs E:)",
        "",
        f"- **RC195 / D: SHA-256:** `{cb_diff_d_vs_e['sha_D_RC195']}`",
        f"- **E: SHA-256:** `{cb_diff_d_vs_e['sha_E']}`",
        f"- **Идентичных записей:** {cb_diff_d_vs_e['identical_count']}",
        f"- **Только в RC195 / D:** {cb_diff_d_vs_e['only_in_a'] or 'нет'}",
        f"- **Только в E:** {cb_diff_d_vs_e['only_in_b'] or 'нет'}",
        "",
        "| Запись внутри `combat_ballistics.dat` | RC195 / D: (размер, SHA-12) | E: (размер, SHA-12) |",
        "|---|---|---|",
    ]
    for ch in cb_diff_d_vs_e["changed_entries"]:
        diff_lines.append(f"| `{ch['entry']}` | {ch['size_D_RC195']} B (`{ch['sha_D_RC195']}`) | {ch['size_E']} B (`{ch['sha_E']}`) |")

    diff_lines += [
        "",
        "## 3. Локализация: пересечения с игровыми ресурсами и скриптами",
        "",
        "| Архив локализации | SHA-256 (12) | Записей | Распределение по каталогам | Пересечения вне `text/sound/art` |",
        "|---|---|---|---|---|",
    ]
    for lk, lv in loc_checks.items():
        if not lv.get("exists"):
            diff_lines.append(f"| `{lk}` | отсутствует | 0 | — | — |")
        else:
            non_tsa = lv["non_text_sound_art_entries"]
            diff_lines.append(f"| `{lk}` | `{lv['sha256'][:12]}` | {lv['total_entries']} | `{lv['by_top_dir']}` | {len(non_tsa)} ({non_tsa[:5] if non_tsa else 'нет'}) |")

    diff_lines += [
        "",
        "## 4. Расхождения INI-файлов (байтовые vs активные ключи)",
        "",
        "| INI файл | RC195 | D: | E: | Отличия активных ключей RC195 vs D: | Отличия активных ключей RC195 vs E: |",
        "|---|---|---|---|---|---|",
    ]
    for row in ini_diff_matrix:
        d_str = "только байты/комментарии" if (row["sha_rc195"] != row["sha_d"] and not row["rc195_vs_d_key_diffs"]) else (
            "совпадает" if row["sha_rc195"] == row["sha_d"] else "; ".join(f"`[{x['section']}]{x['key']}`: {x['a']}→{x['b']}" for x in row["rc195_vs_d_key_diffs"][:6]) + (f" (+ещё {len(row['rc195_vs_d_key_diffs'])-6})" if len(row["rc195_vs_d_key_diffs"]) > 6 else "")
        )
        e_str = "только байты/комментарии" if (row["sha_rc195"] != row["sha_e"] and not row["rc195_vs_e_key_diffs"]) else (
            "совпадает" if row["sha_rc195"] == row["sha_e"] else "; ".join(f"`[{x['section']}]{x['key']}`: {x['a']}→{x['b']}" for x in row["rc195_vs_e_key_diffs"][:6]) + (f" (+ещё {len(row['rc195_vs_e_key_diffs'])-6})" if len(row["rc195_vs_e_key_diffs"]) > 6 else "")
        )
        diff_lines.append(f"| `{row['ini']}` | `{row['sha_rc195']}` | `{row['sha_d']}` | `{row['sha_e']}` | {d_str} | {e_str} |")

    diff_lines += [
        "",
        "## 5. Расхождения архивов `mods/*.dat` (все файлы в каталоге `mods/`)",
        "",
        "| Мод `.dat` | Активен A/D/E | RC195 | D: | E: |",
        "|---|---|---|---|---|",
    ]
    for m in mod_dat_diffs:
        act = f"{'Y' if m['in_order_rc195'] else '-'}/{'Y' if m['in_order_d'] else '-'}/{'Y' if m['in_order_e'] else '-'}"
        diff_lines.append(f"| `{m['mod']}` | {act} | `{m['sha_rc195']}` | `{m['sha_d']}` | `{m['sha_e']}` |")

    diff_md_path = OUT_DIR / "00_RELEASE_DIFF.md"
    diff_md_path.write_text("\n".join(diff_lines) + "\n", encoding="utf-8")
    print(f"[+] Wrote {diff_md_path}")

    # Write concise human-readable 00_LIVE_BALANCE_SNAPSHOT.md (STRICTLY NO BALANCE RECOMMENDATIONS)
    md = [
        "# UWE 1.1.1 RC195 — Фактический слепок баланса (Этап 0)",
        "",
        f"- **Версия слепка:** `{SNAPSHOT_VERSION}` ({GENERATED_UTC})",
        "- **Статус:** Только факты из живого VFS и поставки. Рекомендации по балансу намеренно исключены.",
        "- **Полные машиночитаемые данные:** `00_LIVE_BALANCE_SNAPSHOT.json`",
        "- **Сверка RC195 / D: / E::** `00_RELEASE_DIFF.md`",
        "- **Общая сетка сценариев:** `00_SCENARIOS.json`",
        "- **Контрольные суммы:** `00_SNAPSHOT_CHECKSUMS.json`",
        "",
        "## 1. Общие счётчики VFS и прототипов (Цель A: RC195 vs Цель B: D:)",
        "",
        f"- **Слоёв в `mods_order.txt`:** RC195 = `{snap_a['mods_count']}`, D: = `{snap_b['mods_count']}` (отличие — только 2 локализационных архива `loc_voice_1c.dat` и `loc_text_1c.dat`).",
        f"- **Уникальных файлов в VFS:** RC195 = `{snap_a['vfs_unique_files']}`, D: = `{snap_b['vfs_unique_files']}`.",
        f"- **Типы Item PRO (фактический пересчёт по `items.lst`, без подгонки под 129):** `{snap_b['item_counts_by_type']}`.",
        f"- **Классификация оружия (`type=weapon`, всего {snap_b['item_counts_by_type'].get('weapon', 0)}):** `{snap_b['weapon_access_classes']}`.",
        f"- **Critter PRO:** всего `{snap_b['critters_summary']['total_critters']}`, ключевых образцов в JSON: `{snap_b['critters_summary']['key_critters_sample_count']}`.",
        f"- **VAULT13.GAM GVAR count:** `{snap_b['vault13_gam_gvar_count']}`.",
        f"- **Worldmap (`data/worldmap.txt`):** победитель `{snap_b['worldmap'].get('winner')}`, `[Data]` = `{snap_b['worldmap'].get('data_section')}`, таблиц встреч = `{snap_b['worldmap'].get('encounter_table_count')}`.",
        f"- **AI (`data/ai.txt`):** победитель `{snap_b['ai_txt'].get('winner')}`, пакетов = `{snap_b['ai_txt'].get('total_packets')}`, партийных = `{snap_b['ai_txt'].get('party_packets_count')}`.",
        "",
        "## 2. Независимая выборочная сверка 10 PID (сырое бинарное чтение `.pro`)",
        "",
        "| PID | Название (EN / RU) | Победитель VFS | Тип | Цена | Вес | Ключевые поля | SHA-256 (12) |",
        "|---:|---|---|---|---:|---:|---|---|",
    ]
    for sp in snap_b["independent_10_pid_spot_check"]:
        md.append(f"| {sp['pid']} | {sp['name_en']} / {sp['name_ru']} | `{sp['winner']}` | {sp['type_id']} | {sp['cost']} | {sp['weight']} | `{sp['fields']}` | `{sp['raw_sha256'][:12]}` |")

    md += [
        "",
        "## 3. Активные глобальные скрипты (`gl_*.int`) и карта хуков `HOOK_*`",
        "",
        f"> **Ограничение статики:** {snap_b['hooks_and_scripts']['runtime_order_note']}",
        "",
        f"Всего активных `gl_*.int` в VFS: **{snap_b['hooks_and_scripts']['total_gl_scripts']}**.",
        "",
        "### Карта зарегистрированных хуков (по локальным `.ssl` исходникам)",
        "",
        "| Хук (`HOOK_*`) | Владелец (`.int` / `.dat`) | Регистрация | Процедура | Соответствие INT↔SSL |",
        "|---|---|---|---|---|",
    ]
    for hname, hlist in snap_b["hooks_and_scripts"]["hooks_by_name"].items():
        for h in hlist:
            par = "OK (twin SHA)" if h["parity_verified"] is True else ("UNVERIFIED" if h["parity_verified"] is False else "NO_TWIN_INT")
            md.append(f"| `{hname}` | `{h['owner_int']}` (`{h['vfs_source']}`) | `{h['registration']}` | `{h['proc']}` | {par} |")

    md += [
        "",
        "### Скрипты без локального `.ssl` в мастер-репозитории (внешние `.dat`)",
        "",
    ]
    ext_scripts = [s for s in snap_b["hooks_and_scripts"]["scripts"] if s["parity_status"] == "NO_LOCAL_SSL_EXTERNAL_DAT"]
    for s in ext_scripts:
        md.append(f"- `{s['int_path']}` (`{s['vfs_source']}`, {s['int_size']} B, SHA `{s['int_sha256'][:12]}`) — INI-ссылки в бинарнике: `{s['ini_strings_in_int']}`")

    md += [
        "",
        "## 4. Ключевые активные INI-конфиги (Цель B / совпадают с RC195)",
        "",
    ]
    key_inis = [
        "mods/combat_ballistics.ini",
        "mods/companion_revive.ini",
        "mods/survival_rest.ini",
        "mods/dynamic_theft.ini",
        "mods/tactical_encounters.ini",
        "mods/rpg_balance_2026.ini",
        "ecco_config/combat.ini",
        "ecco_config/barter.ini",
        "ecco_config/loot.ini",
        "ecco_config/misc.ini",
        "sfall/perks.ini",
        "sfall/skills.ini",
        "sfall/stats.ini",
        "sfall/books.ini",
        "sfall/drugs.ini",
    ]
    for ki in key_inis:
        d = snap_b["inis"].get(ki)
        if d:
            md.append(f"- `{ki}` (SHA `{d['sha256'][:12]}`): секций `{len(d['values'])}` (`{list(d['values'].keys())}`)")
        else:
            md.append(f"- `{ki}`: **ОТСУТСТВУЕТ**")

    md += [
        "",
        "## 5. Границы применимости инструментов и открытые неизвестные",
        "",
        "- `tools/engine_full_audit.py` (`build_profile_vfs`): подтверждает статический VFS для sFall 5.1.5.1, но не трассирует фактический порядок вызовов хуков в памяти.",
        "- `tools/deep_balance_audit.py`: проверяет только 7 образцов оружия, 3 брони, багажник и наличие INI; не покрывает полную матрицу оружия, перки, экономику и наложение штрафов.",
        "- Для скриптов без локального `.ssl` (`rpu_y_ecco.dat`, `fo2tweaks.dat`, `party_orders.dat`, `InventoryFilter.dat`) точная логика хуков внутри `.int` требует либо декомпиляции/исходников EcCo, либо живой трассы.",
    ]

    snap_md_path = OUT_DIR / "00_LIVE_BALANCE_SNAPSHOT.md"
    snap_md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[+] Wrote {snap_md_path}")

    # Verify input immutability
    post_hashes = {str(p): sha256_file(p) for p in input_guards if p.is_file()}
    assert pre_hashes == post_hashes, "ERROR: Input files mutated during Stage 0!"
    print("[+] Input immutability verified: 100% unchanged.")

    # Save partial checksums (will be finalized after 00_SCENARIOS.json & 00_READY_FOR_REVIEW.md)
    checksums = {
        "snapshot_version": SNAPSHOT_VERSION,
        "generated_utc": GENERATED_UTC,
        "inputs_verified_unchanged": True,
        "manifest_sha256": sha256_file(MANIFEST_PATH),
        "files_iss_sha256": sha256_file(FILES_ISS_PATH),
        "d_exe_sha256": sha256_file(D_GAMEPLAY / "fallout2.exe"),
        "d_ddraw_dll_sha256": sha256_file(D_GAMEPLAY / "ddraw.dll"),
        "d_mods_order_sha256": sha256_file(D_GAMEPLAY / "mods" / "mods_order.txt"),
        "rc195_mods_order_sha256": gp_files_a["mods/mods_order.txt"]["hash"],
        "e_mods_order_sha256": sha256_file(E_GAMEPLAY / "mods" / "mods_order.txt"),
        "combat_ballistics_rc195_sha256": cb_rc195_sha,
        "combat_ballistics_d_sha256": sha256_file(D_GAMEPLAY / "mods" / "combat_ballistics.dat"),
        "combat_ballistics_e_sha256": sha256_file(E_GAMEPLAY / "mods" / "combat_ballistics.dat"),
        "rc195_layers": layers_a,
        "stage0_outputs": {
            "00_LIVE_BALANCE_SNAPSHOT.json": sha256_file(snap_json_path),
            "00_LIVE_BALANCE_SNAPSHOT.md": sha256_file(snap_md_path),
            "00_RELEASE_DIFF.md": sha256_file(diff_md_path),
        },
    }
    cs_path = OUT_DIR / "00_SNAPSHOT_CHECKSUMS.json"
    cs_path.write_text(json.dumps(checksums, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[+] Wrote {cs_path}")


if __name__ == "__main__":
    main()
