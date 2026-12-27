#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static checks for selected PRO/PID, INI, preset and active script invariants.
Not a proof of balance, playability, or complete engine behavior.
"""
import argparse
import configparser
import hashlib
import os
from pathlib import Path
import re
import struct
import sys

if __package__:
    from .engine_full_audit import extract_dat2_file, build_profile_vfs, _values
    from . import switch_balance_preset as presets
else:
    from engine_full_audit import extract_dat2_file, build_profile_vfs, _values
    import switch_balance_preset as presets

PROFILES = {'Gameplay':str(presets.LIVE), 'HD':str(presets.LIVE.parent/'Fallout2_HD')}


def _procedures(raw):
    """Use procedure records and body offsets; a matching text literal is insufficient."""
    if not raw or len(raw)<50:
        raise ValueError('Missing/truncated INT')
    count, = struct.unpack_from('>I',raw,42)
    names = 46 + count*24
    if not count or names+4 > len(raw):
        raise ValueError('Invalid INT procedure table')
    end = names+4+struct.unpack_from('>I',raw,names)[0]
    if end > len(raw):
        raise ValueError('Truncated INT identifier pool')
    result = {}
    for i in range(count):
        ref,flags,_,_,body,_ = struct.unpack_from('>6I',raw,46+i*24)
        if ref < 6 or names+ref >= end:
            raise ValueError(f'Invalid INT name #{i}')
        stop = raw.index(b'\x00',names+ref,end)
        name = raw[names+ref:stop].decode('ascii')
        if end <= body < len(raw):
            result[name] = body
    return result


def _check_drugs(drugs, failures):
    if (not drugs or drugs.get('main','Count',fallback=None) != '8'
            or drugs.get('main','JetWithdrawal',fallback=None) != '0'):
        failures.append('Protected sfall/drugs.ini [main] invariant failed')
        return
    # Queued effects, not number of doses. These safety caps do not roll back.
    for sec,(pid,limit) in enumerate(((627,4),(628,4),(612,1),(620,2),(53,2),
                                      (87,2),(110,1),(259,2)),1):
        actual = (drugs.get(str(sec),'PID',fallback=None), drugs.get(str(sec),'NumEffects',fallback=None))
        if actual != (str(pid),str(limit)):
            failures.append(f'drugs.ini [{sec}] PID/NumEffects={actual}, expected {pid}/{limit}')


def get_raw_bytes(info):
    if not info:
        return None
    if info.get('is_disk'):
        try:
            with open(info['disk_path'], 'rb') as f:
                return f.read()
        except Exception:
            return None
    return extract_dat2_file(info)

def audit_profile_balance(profile_name, profile_path, *, preset=None, presets_dir=None, overlay=None):
    print(f"\n=======================================================")
    print(f"  PROFILE: {profile_name} (Path: {profile_path})")
    print(f"=======================================================")

    failures = []
    if profile_name not in PROFILES:
        raise ValueError(f'Unsupported mode: {profile_name}')
    if overlay:
        print(f'[PROJECTED] Using mods/ replacements and order from {overlay}; other files remain original.')
    vfs, collisions, order, source_stats = build_profile_vfs(profile_path,overlay=overlay)
    is_ecco = any(x.lower() == 'rpu_y_ecco.dat' for x in order)
    print(f"[*] Total VFS indexed files: {len(vfs)} | Mode: {'EcCo (Gameplay)' if is_ecco else 'Canon/Clean (Vanilla RPU)'}")

    if is_ecco != (profile_name == 'Gameplay'):
        return [f'{profile_name}: incorrect active mode (EcCo={is_ecco})']
    if not is_ecco and (any('ecco' in x.lower() for x in order)
                        or any((Path(profile_path)/'mods').glob('*ecco*.dat'))):
        failures.append('Unexpected EcCo layer or stray archive in HD')
    if is_ecco:
        anchors = {
            'mcvegeir': ('Node036','Node037','Node038'),
            'mcbaltha': ('Node028','Node029','Node030','Node031'),
            'dcsmitty': ('qa_units','qa_finish','qa_note','qa_take','smitty_charge_parts'),
        }
        for name,methods in anchors.items():
            entry = vfs.get('scripts\\'+name+'.int')
            data = get_raw_bytes(entry)
            if not data:
                failures.append(f'Absent protected quest INT: {name}')
                continue
            procs = _procedures(data)
            missing = sorted(set(methods)-procs.keys())
            if missing:
                failures.append(f'{name} missing protected procedures: {missing}')
            print(f"  [INT] {name} via {entry['source']} valid bodies={len(procs)} SHA256={hashlib.sha256(data).hexdigest()}")

    # 1. Resolve items.lst mapping (PID -> pro filename)
    items_map = {}
    items_lst_key = r"proto\items\items.lst"
    raw_lst = get_raw_bytes(vfs.get(items_lst_key))
    if not raw_lst:
        failures.append('Active proto/items/items.lst is missing or unreadable')
    if raw_lst:
        for idx, line in enumerate(raw_lst.decode('latin-1').split('\n')):
            line_str = line.partition(';')[0].strip().lower()
            if line_str:
                items_map[idx + 1] = line_str
    print(f"[*] Indexed {len(items_map)} item prototypes from items.lst")

    # 2. Weapon Ballistics Audit (Fallout 2 .pro files are BIG-ENDIAN: min@0x3d, max@0x41, rng1@0x49, ap1@0x59)
    if is_ecco:
        weapon_checks = [
            (8, "10mm Pistol", 5, 10, 18, 4),
            (10, "Hunting Rifle", 12, 20, 40, 5),
            (23, "Assault Rifle", 10, 16, 40, 5),
            (242, "Combat Shotgun", 15, 30, 16, 5),
            (16, "Laser Rifle", 16, 26, 30, 4),
            (115, "Super Sledge", 22, 54, 2, 4),
            (299, "Pistol/Weapon 299", 7, 15, 25, 5),
        ]
        target_mode = "EcCo Overhaul"
    else:
        weapon_checks = [
            (8, "10mm Pistol", 5, 12, 25, 5),
            (10, "Hunting Rifle", 8, 20, 40, 5),
            (23, "Assault Rifle", 8, 16, 45, 5),
            (242, "Combat Shotgun", 15, 25, 22, 5),
            (16, "Laser Rifle", 10, 22, 35, 5),
            (115, "Super Sledge", 18, 36, 2, 3),
            (299, "Pistol/Weapon 299", 5, 12, 20, 5),
        ]
        target_mode = "Vanilla RPU Canon"

    print(f"\n--- 1. WEAPON BALLISTICS ({target_mode.upper()}) ---")
    weapon_passed = 0
    for pid, name, exp_min, exp_max, exp_rng, exp_ap in weapon_checks:
        if pid not in items_map:
            failures.append(f'Missing items.lst mapping for PID {pid}')
            continue
        fname = items_map[pid]
        pro_key = f"proto\\items\\{fname}"
        raw = None
        src_base = "unknown"
        if pro_key in vfs:
            raw = get_raw_bytes(vfs[pro_key])
            src_base = vfs[pro_key].get('source', 'vfs')
        if not raw or len(raw) < 0x60 or int.from_bytes(raw[:4],'big') != pid:
            failures.append(f"{name} ({pro_key}) missing or invalid!")
            continue

        min_d = int.from_bytes(raw[0x3d:0x41], 'big')
        max_d = int.from_bytes(raw[0x41:0x45], 'big')
        rng = int.from_bytes(raw[0x49:0x4d], 'big')
        ap = int.from_bytes(raw[0x59:0x5d], 'big')

        match = (min_d == exp_min and max_d == exp_max and rng == exp_rng and ap == exp_ap)
        status = "PASS" if match else "FAIL"
        if match:
            weapon_passed += 1
        else:
            failures.append(f"{name} mismatch: got {min_d}-{max_d} rng={rng} ap={ap}, expected {exp_min}-{exp_max} rng={exp_rng} ap={exp_ap}")
        print(f"  [{status}] {name:<18} (PID {pid:03d}): Dmg={min_d}-{max_d} (exp {exp_min}-{exp_max}), Rng={rng} (exp {exp_rng}), AP={ap} (exp {exp_ap}) | Source: {src_base}")

    print(f"-> Weapons audit: {weapon_passed}/{len(weapon_checks)} verified matching {target_mode}.")

    # 3. Armor Prototypes & Car Trunk Audit
    print(f"\n--- 2. ARMOR AC & CAR TRUNK ({target_mode.upper()}) ---")
    armor_checks = [
        (1, "Leather Armor", 15),
        (2, "Metal Armor", 5 if is_ecco else 10),
        (3, "Power Armor", 10 if is_ecco else 25),
    ]
    for pid, name, exp_ac in armor_checks:
        if pid not in items_map:
            failures.append(f'Missing items.lst mapping for PID {pid}')
            continue
        fname = items_map[pid]
        pro_key = f"proto\\items\\{fname}"
        raw = get_raw_bytes(vfs.get(pro_key))
        src_base = vfs[pro_key].get('source', 'vfs') if pro_key in vfs else "master.dat"
        if not raw or len(raw) < 0x3d or int.from_bytes(raw[:4],'big') != pid:
            failures.append(f'{name} ({pro_key}): absent/short/mismatched armor PRO')
            continue
        else:
            ac = int.from_bytes(raw[0x39:0x3d], 'big')
            status = "PASS" if ac == exp_ac else "FAIL"
            if ac != exp_ac:
                failures.append(f"{name} AC={ac} (exp {exp_ac})")
            print(f"  [{status}] {name:<18} (PID {pid:03d}): AC={ac} (exp {exp_ac}) | Source: {src_base}")

    trunk_key = r"proto\items\00000455.pro"
    trunk_raw = get_raw_bytes(vfs.get(trunk_key))
    if not trunk_raw or int.from_bytes(trunk_raw[:4],'big') != 455 or items_map.get(455) != '00000455.pro':
        failures.append('Missing/mismatched trunk or items.lst PID 455')
    trunk_src = vfs[trunk_key].get('source', 'vfs') if trunk_key in vfs else "master.dat"
    exp_trunk = 300 if is_ecco else 250
    trunk_cap = int.from_bytes(trunk_raw[0x39:0x3d], 'big') if trunk_raw and len(trunk_raw) >= 0x3d else -1
    t_status = "PASS" if trunk_cap == exp_trunk else "FAIL"
    if trunk_cap != exp_trunk:
        failures.append(f"Car Trunk capacity={trunk_cap} (exp {exp_trunk}, src={trunk_src})")
    print(f"  [{t_status}] Car Trunk          (PID 455): MaxSize={trunk_cap} (exp {exp_trunk}) | Source: {trunk_src}")

    # 4. System Balance, sFall INIs & Profile Isolation Audit
    print(f"\n--- 3. SYSTEM BALANCE, SFALL INIs & ISOLATION ---")
    ddraw_path = os.path.join(profile_path, "ddraw.ini")
    dd = _values(Path(ddraw_path))
    dd_txt = open(ddraw_path, 'r', encoding='cp1251', errors='replace').read() if os.path.exists(ddraw_path) else ""
    m_df = re.search(r'^\s*DamageFormula\s*=\s*(-?\d+)', dd_txt, re.M)
    df_val = int(m_df.group(1)) if m_df else None
    if is_ecco and df_val != 0:
        failures.append(f"EcCo requires DamageFormula=0, got {df_val}")
    print(f"  [{'PASS' if (not is_ecco or df_val == 0) else 'FAIL'}] ddraw.ini DamageFormula={df_val}")

    ecco_sfall_keys = ['DerivedStats', 'SkillsFile', 'PerksFile', 'BooksFile', 'DrugsFile']
    active_sfall_keys = {k:dd.get(('misc',k.lower())) for k in ecco_sfall_keys}
    if is_ecco:
        for key in ecco_sfall_keys:
            expected = 'sfall\\'+('stats' if key == 'DerivedStats' else key[:-4].lower())+'.ini'
            path = active_sfall_keys[key]
            if not path or path.lower() != expected or not (Path(profile_path)/expected).is_file():
                failures.append(f'Wrong or missing active {key}: {path}, expected {expected}')
    elif any(active_sfall_keys.values()):
        failures.append(f'Canon profile enables EcCo sFall INIs: {active_sfall_keys}')
    print(f'  [INFO] Active sFall options: {active_sfall_keys}')

    # Check dead leftovers removed
    for bad_rel in ['gl_ammomod.int', os.path.join('mods', 'Perks.ini'), os.path.join('mods', 'Drugs.ini')]:
        if os.path.exists(os.path.join(profile_path, bad_rel)):
            failures.append(f"Orphaned/dead balance file still present: {bad_rel}")
            print(f"  [FAIL] Orphaned file present: {bad_rel}")

    # Check fo2tweaks.ini & upu.ini
    fo2tweaks_path = os.path.join(profile_path, "mods", "fo2tweaks.ini")
    if os.path.exists(fo2tweaks_path):
        f2_txt = open(fo2tweaks_path, 'r', encoding='utf-8', errors='replace').read()
        fo2_ini = _values(Path(fo2tweaks_path))
        has_642 = '642' in {x.strip() for x in fo2_ini.get(('damage_mod','ammo_pids'),'').split(',')}
        if is_ecco and not has_642:
            failures.append("fo2tweaks.ini missing ammo PID 642")
        if is_ecco:
            for k, exp in [('damage_mod', '0'), ('healing_revision', '0'), ('molotov_fire', '0'), ('ap_rollover', '0'), ('max_knockback', '-1'), ('no_drop_items_on_death', '0'), ('no_scope_penalty', '0')]:
                val = fo2_ini.get(('main',k))
                if val != exp:
                    failures.append(f"fo2tweaks.ini {k}={val} (EcCo requires {exp})")
            print(f"  [INFO] fo2tweaks.ini [damage_mod] ammo_pids has 642={has_642}")
    else:
        failures.append("Missing fo2tweaks.ini")

    upu_path = os.path.join(profile_path, "mods", "upu.ini")
    if os.path.exists(upu_path):
        u_txt = open(upu_path, 'r', encoding='utf-8', errors='replace').read()
        mr = re.search(r'^\s*repeatable_brahmin_drive\s*=\s*(\d+)', u_txt, re.M)
        if not mr or mr.group(1) != '0':
            failures.append(f"upu.ini repeatable_brahmin_drive={mr.group(1) if mr else None} (exploit, expected 0)")
        else:
            print("  [PASS] upu.ini repeatable_brahmin_drive=0")
    else:
        failures.append("Missing upu.ini")

    # Check EcCo scripts vs Canon Isolation
    gl_pbs = sorted([k for k in vfs if k.startswith('scripts\\gl_pbs_') or k == 'scripts\\gl_expforkill_mod.int'])
    if is_ecco:
        vh = get_raw_bytes(vfs.get('scripts\\vcharry.int'))
        vc = get_raw_bytes(vfs.get('scripts\\vcconnar.int'))
        if not vh or b'loot_trim_inventory' not in vh:
            failures.append("vcharry.int lost EcCo loot_trim_inventory logic!")
        if not vc or b'Node026a' not in vc:
            failures.append("vcconnar.int lost EcCo Node026a gun negotiation logic!")
        if not gl_pbs:
            failures.append("EcCo gl_pbs_* global scripts missing from VFS!")
        print(f"  [INFO] Active gl_pbs_* / XP scripts: {len(gl_pbs)}")
    else:
        if gl_pbs:
            failures.append(f"Canon profile leaked EcCo scripts: {gl_pbs[:5]}")
            print(f"  [FAIL] Canon profile leaked EcCo scripts: {gl_pbs[:5]}")
        elif os.path.exists(os.path.join(profile_path, "mods", "rpg_balance_2026.ini")) or os.path.isdir(os.path.join(profile_path, "ecco_config")):
            failures.append("Canon profile leaked rework_2026 ecco_config or rpg_balance_2026.ini!")
            print("  [FAIL] Canon profile leaked rework_2026 configs!")
        else:
            print("  [PASS] Canon profile cleanly isolated (0 gl_pbs_* EcCo scripts and 0 rework INIs in VFS).")

    # 5. Rebalance 2026 Trilogy (Runs 1-3) Invariants vs Baseline Preset
    if is_ecco:
        refs = Path(presets_dir) if presets_dir is not None else presets.default_presets(profile_path)
        cur_preset = preset or presets.detect(profile_path,refs)
        print(f"\n--- 4. ACTIVE INI PROJECTION: {cur_preset} ---")
        if cur_preset not in (presets.BASE, presets.REWORK):
            failures.append('Custom INI state: no exact preset match; specify a valid reference')
        else:
            try:
                presets.verify(profile_path,refs,cur_preset)
            except ValueError as exc:
                failures.append(str(exc))

        def load_ini(rel_path):
            full = os.path.join(profile_path, rel_path)
            if not os.path.isfile(full):
                return None
            raw = open(full, "rb").read()
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = raw.decode("cp1251", errors="replace")
            cp = configparser.ConfigParser(inline_comment_prefixes=(";", "#"), interpolation=None, strict=True)
            cp.read_string(text)
            return cp

        _check_drugs(load_ini(os.path.join('sfall','drugs.ini')),failures)
        for script in ('gl_pbs_steal','gl_dynamic_theft'):
            data = get_raw_bytes(vfs.get('scripts\\'+script+'.int'))
            if not data or b'DYN_BLK1' not in data:
                failures.append(f'Protected {script}.int DYN_BLK1 marker missing')
        if cur_preset == presets.BASE:
            print('  [INFO] Baseline INI rules only. Shared scripts, quest patches and QA drug caps remain installed.')
        elif cur_preset == presets.REWORK:
            # Run 1 assertions
            st_ini = load_ini(os.path.join("sfall", "stats.ini"))
            sk_ini = load_ini(os.path.join("sfall", "skills.ini"))
            rpg_ini = load_ini(os.path.join("mods", "rpg_balance_2026.ini"))
            if not st_ini or st_ini.get("Main", "HPDependOnBonusStats", fallback=None) != "1" or st_ini.get("14", "shift2", fallback=None) != "-1" or st_ini.get("31", "multi2", fallback=None) != "3":
                failures.append("Run 1 sfall/stats.ini invariants failed!")
            if not sk_ini or sk_ini.get("skills", "Skill5", fallback=None) != "a4|p1" or sk_ini.get("skills", "Skill14", fallback=None) != "c6" or sk_ini.get("skills", "Skill15", fallback=None) != "c5|i1" or sk_ini.get("skills", "Skill17", fallback=None) != "e3|i2":
                failures.append("Run 1 sfall/skills.ini invariants failed!")
            if not rpg_ini or rpg_ini.get("BooksLimit", "Enabled", fallback=None) != "1" or rpg_ini.get("BooksLimit", "MaxBooksPerSkill", fallback=None) != "5" or rpg_ini.get("BooksLimit", "ComprehensionExtraBooks", fallback=None) != "2" or rpg_ini.get("BooksLimit", "MaxBaseSkillCap", fallback=None) != "85":
                failures.append("Run 1 mods/rpg_balance_2026.ini invariants failed!")
            if r"scripts\gl_rpg26.int" not in vfs or r"text\russian\game\rpg26.msg" not in vfs:
                failures.append("Run 1 gl_rpg26.int / rpg26.msg missing from VFS!")

            # Run 2 assertions
            cb_ini = load_ini(os.path.join("ecco_config", "combat.ini"))
            if not cb_ini or cb_ini.get("DAMAGE", "enabled", fallback=None) != "1" or cb_ini.get("DAMAGE", "dt_mode_negative", fallback=None) != "1" or cb_ini.get("DAMAGE", "burst_critical_fraction", fallback=None) != "0.5":
                failures.append("Run 2 combat.ini [DAMAGE] invariants failed!")
            if not cb_ini or cb_ini.get("AI", "called_tweaks", fallback=None) != "1" or cb_ini.get("AI", "called_int_req", fallback=None) != "6,4,3" or cb_ini.get("APCOST", "reload_cost", fallback=None) != "3" or cb_ini.get("APCOST", "carry_unspent_ap", fallback=None) != "2" or cb_ini.get("APCOST", "inventory_cost_per_action", fallback=None) != "1":
                failures.append("Run 2 combat.ini [AI]/[APCOST] invariants failed!")

            # Run 3 assertions
            bt_ini = load_ini(os.path.join("ecco_config", "barter.ini"))
            lt_ini = load_ini(os.path.join("ecco_config", "loot.ini"))
            pk_ini = load_ini(os.path.join("sfall", "perks.ini"))
            if not bt_ini or bt_ini.get("GENERAL", "Enabled", fallback=None) != "1":
                failures.append("Run 3 ecco_config/barter.ini missing or disabled!")
            else:
                s_max = float(bt_ini.get("SELL", "MaxPriceCoef", fallback="1.0"))
                b_min = float(bt_ini.get("BUY", "MinPriceCoef", fallback="0.0"))
                if not (s_max < b_min):
                    failures.append(f"Run 3 barter arbitrage guard broken: SELL Max ({s_max}) >= BUY Min ({b_min})")
                wpn_mult = float(bt_ini.get("PRICE_PER_TYPE", "3", fallback="1.0"))
                if wpn_mult > 0.50:
                    failures.append(f"Stage 1 honest-loot weapon resale multiplier too high ({wpn_mult} > 0.50)!")
                if not bt_ini.get("TOWNDEMAND", "14", fallback=None):
                    failures.append("Stage 1 barter.ini [TOWNDEMAND] missing San Francisco (town 14)!")
            ms_ini = load_ini(os.path.join("ecco_config", "misc.ini"))
            if not ms_ini or ms_ini.get("STEAL", "allow_equipped_steal", fallback=None) != "1" or ms_ini.get("STEAL", "allow_loaded_ammo_steal", fallback=None) != "1":
                failures.append("Stage 1 ecco_config/misc.ini guard steal flags missing!")
            if not lt_ini or lt_ini.get("CRITTER_LOOT", "destroy_weapon_percent", fallback=None) != "0" or lt_ini.get("CRITTER_LOOT", "reduce_ammo_to_zero_chance", fallback=None) != "0" or lt_ini.get("MONSTER_PARTS", "enable", fallback=None) != "1":
                failures.append("Run 3 ecco_config/loot.ini honest loot invariants failed!")
            if not pk_ini or pk_ini.get("PerksTweak", "MasterThiefBonus", fallback=None) != "25" or pk_ini.get("PerksTweak", "NegotiatorBonus", fallback=None) != "15" or pk_ini.get("5", "Level", fallback=None) != "999":
                failures.append("Run 3 sfall/perks.ini invariants failed!")
            if vfs.get(r"text\russian\game\perk.msg", {}).get("source") != "ecco_top_compat.dat":
                failures.append("Run 3 Russian perk.msg not active from ecco_top_compat.dat!")
    if not failures:
        print(f"  [PASS] {profile_name}: checked static invariants only")

    return failures

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile',type=Path,action='append',help='Fallout2_Gameplay or Fallout2_HD; repeatable')
    parser.add_argument('--presets',type=Path,help='Directory containing baseline_verified and rework_2026')
    parser.add_argument('--preset',choices=[presets.BASE,presets.REWORK],help='Require this specific Gameplay reference')
    parser.add_argument('--overlay',type=Path,help='Read-only simulation of mods/ layers and mods_order.txt')
    args=parser.parse_args()
    if args.overlay and (not args.profile or len(args.profile)!=1):
        parser.error('--overlay requires one --profile')
    paths = args.profile or [Path(p) for p in PROFILES.values()]
    if args.preset and not any(p.name.lower()=='fallout2_gameplay' for p in paths):
        parser.error('--preset requires a Gameplay profile')
    errors = []
    for path in paths:
        name = {'fallout2_gameplay':'Gameplay','fallout2_hd':'HD'}.get(path.name.lower())
        if not name or not path.is_dir():
            errors.append((path,'Profile directory missing or unsupported'))
            continue
        try:
            issues = audit_profile_balance(name,str(path),preset=args.preset if name=='Gameplay' else None,
                                           presets_dir=args.presets,overlay=args.overlay)
            errors.extend((path,msg) for msg in issues)
        except Exception as exc:
            errors.append((path,f'Incomplete audit: {type(exc).__name__}: {exc}'))
    for profile,message in errors:
        print(f'[FAIL] {profile}: {message}')
    if errors:
        print(f'FINAL STATIC BALANCE VERDICT: FAILED ({len(errors)} issues)')
        return 1
    print(f'FINAL STATIC BALANCE VERDICT: checked invariants passed on {len(paths)} profile(s). No gameplay test.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
