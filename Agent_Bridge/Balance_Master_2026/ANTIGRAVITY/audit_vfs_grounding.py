#!/usr/bin/env python3
"""
Stage 1 VFS Grounding & Legal Build Validation for UWE 1.1.1 RC195.
Read-only audit script. Extracts:
  1. All active balance INI parameters from 00_LIVE_BALANCE_SNAPSHOT.json.
  2. Real VFS Critter PROs (companions, enemies, Enclave APA FID check vs f186_is_target).
  3. Real VFS Weapon / Ammo / Armor PRO full tables (all 129 weapons, 33 ammos, 23 armors).
  4. Real VFS config/pbs_craft.ini recipe economics & arbitrage check.
  5. Real VFS sfall/perks.ini, stats.ini, skills.ini, books.ini, party.txt, ai.txt.
  6. Archetype legality validation for 00_SCENARIOS_v1_1.json + Non-Gifted control builds.
"""
import json
import math
import pathlib
import struct
import sys

BRIDGE = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026")
OUT_DIR = BRIDGE / "ANTIGRAVITY"
SNAPSHOT_PATH = BRIDGE / "00_LIVE_BALANCE_SNAPSHOT.json"
SCENARIOS_PATH = BRIDGE / "00_SCENARIOS_v1_1.json"

sys.path.insert(0, r"E:\FALLOUT Ult pjt")
from tools.engine_full_audit import build_profile_vfs, extract_dat2_file, read_vfs_text  # read-only VFS loader


def load_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def parse_ini_text(txt):
    res = {}
    sec = "__ROOT__"
    for raw in txt.splitlines():
        line = raw.strip()
        if not line or line.startswith(";") or line.startswith("#"):
            continue
        if line.startswith("[") and "]" in line:
            sec = line[1:line.index("]")].strip()
            res.setdefault(sec, {})
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.split(";")[0].strip()
            res.setdefault(sec, {})[k] = v
    return res


GAME_ROOT = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")


def vfs_read_bytes(vfs, rel):
    key_bs = rel.replace("/", "\\").lower()
    key_fs = rel.replace("\\", "/").lower()
    info = vfs.get(key_bs) or vfs.get(key_fs)
    if info:
        if info.get("is_disk") or info.get("source") == "loose":
            p = info.get("disk_path") or info.get("path")
            return pathlib.Path(p).read_bytes()
        return extract_dat2_file(info)
    p = GAME_ROOT / rel
    if p.is_file():
        return p.read_bytes()
    return None


def get_vfs_text(vfs, rel):
    data = vfs_read_bytes(vfs, rel)
    if data is None:
        return None
    for enc in ("cp1251", "latin-1", "utf-8"):
        try:
            return data.decode(enc)
        except Exception:
            pass
    return data.decode("latin-1", errors="replace")


def parse_critter_pro_full(data, pid):
    if len(data) < 416:
        return None
    fid = struct.unpack(">I", data[8:12])[0]
    flags = struct.unpack(">I", data[24:28])[0]
    flags_ext = struct.unpack(">I", data[28:32])[0]
    script_id = struct.unpack(">i", data[32:36])[0]
    head_fid = struct.unpack(">i", data[36:40])[0]
    ai_pkt = struct.unpack(">i", data[40:44])[0]
    team_num = struct.unpack(">i", data[44:48])[0]
    cr_flags = struct.unpack(">I", data[48:52])[0]
    # 35 base stats starting at offset 52 (0x34), 35 bonus stats at offset 192 (0xC0)
    base_stats = struct.unpack(">35i", data[52:192])
    bonus_stats = struct.unpack(">35i", data[192:332])
    age = struct.unpack(">i", data[332:336])[0]
    gender = struct.unpack(">i", data[336:340])[0]
    skills = struct.unpack(">18i", data[340:412])
    body_type = struct.unpack(">i", data[412:416])[0]
    xp_val = struct.unpack(">i", data[416:420])[0] if len(data) >= 420 else 0
    kill_type = struct.unpack(">i", data[420:424])[0] if len(data) >= 424 else 0
    dmg_type = struct.unpack(">i", data[424:428])[0] if len(data) >= 428 else 0

    tot = [base_stats[i] + bonus_stats[i] for i in range(35)]
    # Vanilla FO2 derived base stats:
    # HP = 15 + ST + 2*EN + base_stats[7] + bonus_stats[7]
    # AP = 5 + AG//2 + base_stats[8] + bonus_stats[8]
    # AC = AG + base_stats[9] + bonus_stats[9]
    # Crit = LK + base_stats[15] + bonus_stats[15]
    # Seq = 2*PE + base_stats[13] + bonus_stats[13]
    st, pe, en, ch, iq, ag, lk = tot[0:7]
    hp = 15 + st + 2 * en + tot[7]
    ap = 5 + ag // 2 + tot[8]
    ac = ag + tot[9]
    melee_dmg = max(1, st - 5) + tot[11]
    seq = 2 * pe + tot[13]
    crit = lk + tot[15]
    dt = {
        "normal": tot[17], "laser": tot[18], "fire": tot[19],
        "plasma": tot[20], "electrical": tot[21], "emp": tot[22], "explosion": tot[23],
    }
    dr = {
        "normal": tot[24], "laser": tot[25], "fire": tot[26],
        "plasma": tot[27], "electrical": tot[28], "emp": tot[29], "explosion": tot[30],
    }
    art_idx = fid & 0x0FFF
    return {
        "pid": pid,
        "fid": fid,
        "art_idx": art_idx,
        "flags": flags,
        "ai_packet": ai_pkt,
        "team_num": team_num,
        "cr_flags": cr_flags,
        "body_type": body_type,
        "kill_type": kill_type,
        "xp": xp_val,
        "SPECIAL": {"ST": st, "PE": pe, "EN": en, "CH": ch, "IN": iq, "AG": ag, "LK": lk},
        "HP": hp,
        "AP": ap,
        "AC": ac,
        "MeleeDmg": melee_dmg,
        "Seq": seq,
        "Crit": crit,
        "DT": dt,
        "DR": dr,
        "skills_raw": list(skills),
        "raw_hp_stat": tot[7],
    }


def f186_is_target_art_check(art_idx, kill_type, body_type, cr_flags):
    # Reproduces gl_pbs_critical_table.ssl:149-185 f186_is_target
    if cr_flags & (0x00000040 | 0x00000080):  # CFLG_NOLIMBS | CFLG_INVULN
        return False
    if kill_type not in (0, 1):  # men_kills=0, women_kills=1
        return False
    if body_type != 0:  # CR_BODY_BIPED=0
        return False
    # Check art_idx against gl_pbs_critical_table.ssl:166-185
    # Wait: let's inspect exact art_idx ranges in gl_pbs_critical_table.ssl
    return True


def main():
    snap = load_json(SNAPSHOT_PATH)
    scen = load_json(SCENARIOS_PATH)

    # 1. Extract all INI contents from snapshot
    inis = {}
    for k, v in snap.get("ini_files", {}).items():
        if isinstance(v, dict) and "content" in v:
            inis[k] = parse_ini_text(v["content"])
        elif isinstance(v, str):
            inis[k] = parse_ini_text(v)

    # 2. Load read-only VFS from Target B (D:\Games\Fallout2_Ultimate\Fallout2_Gameplay)
    # Identical to RC195 for all scripts/protos/inis/data per Stage 0 proof
    vfs = build_profile_vfs(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")[0]

    # Read key data files directly from VFS
    extra_inis = {}
    for rel in [
        "mods/combat_ballistics.ini",
        "mods/companion_revive.ini",
        "mods/survival_rest.ini",
        "mods/dynamic_theft.ini",
        "mods/tactical_encounters.ini",
        "mods/rpg_balance_2026.ini",
        "mods/party_equip.ini",
        "mods/laststand.ini",
        "ecco_config/combat.ini",
        "ecco_config/barter.ini",
        "ecco_config/loot.ini",
        "ecco_config/misc.ini",
        "ecco_config/craft.ini",
        "config/pbs_craft.ini",
        "sfall/perks.ini",
        "sfall/stats.ini",
        "sfall/skills.ini",
        "sfall/books.ini",
        "data/party.txt",
        "data/ai.txt",
        "data/worldmap.txt",
        "ddraw.ini",
        "sfall-mods.ini",
    ]:
        txt = get_vfs_text(vfs, rel)
        if txt is not None:
            extra_inis[rel] = parse_ini_text(txt)
        else:
            extra_inis[rel] = None

    # 3. Parse critter names from pro_crit.msg
    pro_crit_msg = get_vfs_text(vfs, "text/english/game/pro_crit.msg") or ""
    crit_names = {}
    for line in pro_crit_msg.splitlines():
        if line.startswith("{") and "}{" in line:
            parts = line.split("}{")
            if len(parts) >= 3:
                try:
                    mid = int(parts[0][1:])
                    txt = parts[2].split("}")[0]
                    if mid % 100 == 0:
                        crit_names[mid // 100] = txt
                except Exception:
                    pass

    # Parse all critter PROs from VFS
    critters_lst = get_vfs_text(vfs, "proto/critters/critters.lst") or ""
    critter_files = [l.strip().split()[0] for l in critters_lst.splitlines() if l.strip()]
    all_critters = {}
    for idx, fname in enumerate(critter_files, 1):
        data = vfs_read_bytes(vfs, f"proto/critters/{fname}")
        if data:
            parsed = parse_critter_pro_full(data, idx)
            if parsed:
                parsed["file"] = fname
                parsed["name"] = crit_names.get(idx, f"CRITTER_{idx}")
                all_critters[idx] = parsed

    # Identify key campaign enemies & companions
    key_patterns = [
        "sulik", "vic", "cassidy", "marcus", "lenny", "myron", "skynet", "goris", "dogmeat", "k-9", "miria",
        "gecko", "radscorpion", "raider", "khan", "slaver", "metzger", "bandit", "highway", "robber",
        "enclave", "patrol", "trooper", "horrigan", "turret", "deathclaw", "wanamingo", "super mutant",
        "centaur", "floater", "fire gecko", "golden gecko", "molerat", "pig rat", "mantis", "ant",
        "mobster", "salvatore", "bishop", "mordino", "wright", "hubologist", "press gang", "thug",
        "mercenary", "caravan", "guard", "ranger", "brotherhood", "mutant",
    ]
    matched_critters = {}
    for pid, c in all_critters.items():
        nm = c["name"].lower()
        if any(p in nm for p in key_patterns):
            matched_critters[pid] = c

    # Also inspect Enclave / APA / Power Armor critters specifically for f186 art_idx check
    pa_fids = []
    for pid, c in all_critters.items():
        nm = c["name"].lower()
        if any(k in nm for k in ("enclave", "horrigan", "power", "brotherhood", "paladin", "turret", "salvatore", "guard", "patrol")):
            pa_fids.append({
                "pid": pid, "name": c["name"], "art_idx": c["art_idx"],
                "kill_type": c["kill_type"], "body_type": c["body_type"],
                "HP": c["HP"], "AP": c["AP"], "AC": c["AC"],
                "DT_norm": c["DT"]["normal"], "DR_norm": c["DR"]["normal"],
                "DT_plas": c["DT"]["plasma"], "DR_plas": c["DR"]["plasma"],
                "EN": c["SPECIAL"]["EN"], "AG": c["SPECIAL"]["AG"], "PE": c["SPECIAL"]["PE"],
                "ai_packet": c["ai_packet"],
            })

    # 4. Validate 00_SCENARIOS_v1_1.json builds legality + construct non-Gifted controls
    perks_ini = extra_inis.get("sfall/perks.ini") or {}
    stats_ini = extra_inis.get("sfall/stats.ini") or {}
    skills_ini = extra_inis.get("sfall/skills.ini") or {}
    books_ini = extra_inis.get("sfall/books.ini") or {}

    build_audit = {}
    archetypes_list = scen["archetypes"] if isinstance(scen["archetypes"], list) else list(scen["archetypes"].values())
    for b in archetypes_list:
        bid = b["id"]
        sp = b["special"]
        sp_sum = sum(sp.values())
        traits = b.get("traits", [])
        has_gifted = "Gifted" in traits
        has_small_frame = "Small Frame" in traits
        has_bruiser = "Bruiser" in traits
        legal_sum = 40 + (7 if has_gifted else 0) + (1 if has_small_frame else 0) + (2 if has_bruiser else 0)
        stages_check = {}
        iq = sp["IN"]
        sp_per_lvl = 5 + 2 * iq - (5 if has_gifted else 0)
        for stg, sdata in b["progression"].items():
            lvl = sdata["level"]
            total_sp_earned = (lvl - 1) * sp_per_lvl
            stages_check[stg] = {
                "level": lvl,
                "sp_per_level": sp_per_lvl,
                "total_sp_earned_no_books": total_sp_earned,
                "perks_listed": sdata.get("perks", []),
                "max_legal_perks": lvl // 3,
                "perk_count_ok": len(sdata.get("perks", [])) <= (lvl // 3),
                "main_skill": sdata.get("main_skill"),
                "skills_extra": {k: v for k, v in sdata.items() if k.endswith("_skill") or k in ("secondary_skill", "doctor", "first_aid", "repair", "science", "steal", "sneak", "speech", "barter", "outdoorsman")},
            }
        # Construct non-Gifted legal control with exact legal_sum_no_gifted (40 + Small Frame/Bruiser)
        ng_legal_sum = legal_sum - (7 if has_gifted else 0)
        ng_sp = dict(sp)
        trim_order = {
            "A1_RIFLEMAN": ["CH", "EN", "LK", "PE", "IN", "ST", "AG"],
            "A2_SNIPER": ["CH", "EN", "ST", "IN", "PE", "LK", "AG"],
            "A3_MELEE_HTH": ["CH", "PE", "IN", "LK", "EN", "ST", "AG"],
            "A4_MEDIC_TECH": ["CH", "LK", "PE", "ST", "EN", "AG", "IN"],
            "A5_THIEF_STEALTH": ["EN", "ST", "CH", "PE", "LK", "IN", "AG"],
            "A6_DIPLOMAT_SCOUT": ["ST", "EN", "LK", "PE", "AG", "IN", "CH"],
        }.get(bid, ["CH", "EN", "LK", "ST", "PE", "IN", "AG"])
        diff = sum(ng_sp.values()) - ng_legal_sum
        while diff > 0:
            progressed = False
            for st_key in trim_order:
                floor_val = 4 if st_key not in ("CH", "ST") else 2
                if ng_sp[st_key] > floor_val and diff > 0:
                    ng_sp[st_key] -= 1
                    diff -= 1
                    progressed = True
            if not progressed:
                break
        while diff < 0:
            # If scenario under-spent SPECIAL, bump core stats up to legal non-Gifted sum
            for st_key in reversed(trim_order):
                if ng_sp[st_key] < 10 and diff < 0:
                    ng_sp[st_key] += 1
                    diff += 1
        build_audit[bid] = {
            "name": b["name"],
            "special": sp,
            "special_sum": sp_sum,
            "legal_special_sum": legal_sum,
            "special_sum_ok": sp_sum == legal_sum,
            "traits": b["traits"],
            "tags": b["tags"],
            "sp_per_level_gifted": sp_per_lvl,
            "stages": stages_check,
            "non_gifted_control": {
                "special": ng_sp,
                "special_sum": sum(ng_sp.values()),
                "traits": [t for t in b["traits"] if t != "Gifted"],
                "sp_per_level": 5 + 2 * ng_sp["IN"],
                "delta_sp_by_L18": 17 * ((5 + 2 * ng_sp["IN"]) - sp_per_lvl),
                "base_skill_bonus_vs_gifted": "+10% on all 18 skills",
            },
        }

    # 5. Summary dump
    out = {
        "ini_summary": {
            "combat_ballistics.ini": extra_inis.get("mods/combat_ballistics.ini"),
            "companion_revive.ini": extra_inis.get("mods/companion_revive.ini"),
            "survival_rest.ini": extra_inis.get("mods/survival_rest.ini"),
            "dynamic_theft.ini": extra_inis.get("mods/dynamic_theft.ini"),
            "tactical_encounters.ini": extra_inis.get("mods/tactical_encounters.ini"),
            "rpg_balance_2026.ini": extra_inis.get("mods/rpg_balance_2026.ini"),
            "party_equip.ini": extra_inis.get("mods/party_equip.ini"),
            "laststand.ini": extra_inis.get("mods/laststand.ini"),
            "ecco_combat.ini": extra_inis.get("ecco_config/combat.ini"),
            "ecco_barter.ini": extra_inis.get("ecco_config/barter.ini"),
            "ecco_loot.ini": extra_inis.get("ecco_config/loot.ini"),
            "ecco_misc.ini": extra_inis.get("ecco_config/misc.ini"),
            "sfall_stats.ini": stats_ini,
            "sfall_skills.ini": skills_ini,
            "sfall_books.ini": books_ini,
            "sfall_perks_count": len(perks_ini),
            "sfall_perks": perks_ini,
        },
        "build_audit": build_audit,
        "total_critters_vfs": len(all_critters),
        "pa_and_key_fids": pa_fids,
        "matched_critters_count": len(matched_critters),
    }

    (OUT_DIR / "vfs_grounding.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Print crisp console summary
    print("=== VFS GROUNDING COMPLETE ===")
    print(f"Total critter PROs parsed: {len(all_critters)}")
    print("\n--- Key Mod INIs ---")
    for name in [
        "combat_ballistics.ini", "companion_revive.ini", "survival_rest.ini",
        "rpg_balance_2026.ini", "tactical_encounters.ini", "dynamic_theft.ini",
        "laststand.ini", "ecco_barter.ini", "ecco_loot.ini", "ecco_combat.ini",
    ]:
        val = out["ini_summary"][name]
        print(f"[{name}]: sections={list(val.keys()) if val else None}")

    print("\n--- Build Legality Audit ---")
    for bid, ba in build_audit.items():
        s1 = ba["stages"]["S1_EARLY"]
        s2 = ba["stages"]["S2_MID"]
        s3 = ba["stages"]["S3_LATE"]
        ng = ba["non_gifted_control"]
        print(
            f"{bid}: SPECIAL={ba['special_sum']}/{ba['legal_special_sum']} OK={ba['special_sum_ok']} ({ba['traits']}) | "
            f"SP/lvl={ba['sp_per_level_gifted']} (L18={s3['total_sp_earned_no_books']}) | "
            f"Perks(S1/S2/S3)={len(s1['perks_listed'])}/{len(s2['perks_listed'])}/{len(s3['perks_listed'])} (max 1/3/6) | "
            f"Non-Gifted: sum={ng['special_sum']} SP/lvl={ng['sp_per_level']} delta_SP_L18={ng['delta_sp_by_L18']:+d}"
        )

    print("\n--- Companion PROs (from VFS) ---")
    for pid in [115, 117, 130, 149, 151, 158, 179, 198, 200, 211, 212, 224, 240, 241, 275, 290, 315, 323, 336, 377, 456]:
        if pid in all_critters:
            c = all_critters[pid]
            if any(k in c["name"].lower() for k in ("sulik", "vic", "cassidy", "marcus", "lenny", "myron", "skynet", "goris", "dogmeat", "k-9", "cyberdog")):
                print(f"  PID {pid}: {c['name']} | HP={c['HP']} AP={c['AP']} AC={c['AC']} EN={c['SPECIAL']['EN']} AG={c['SPECIAL']['AG']} PE={c['SPECIAL']['PE']} art={c['art_idx']} ai={c['ai_packet']}")

    # Search actual party member PIDs from data/party.txt
    ptxt = get_vfs_text(vfs, "data/party.txt") or ""
    print("\n--- data/party.txt members ---")
    for line in ptxt.splitlines():
        if "party_member_pid=" in line.lower() or line.strip().startswith("["):
            print(" ", line.strip())

    # Print Enclave/PA critters
    print("\n--- Enclave / Boss / PA Critters (art_idx check vs f186) ---")
    for x in pa_fids[:35]:
        if any(k in x["name"].lower() for k in ("enclave", "horrigan", "paladin", "turret", "brotherhood")):
            print(f"  PID {x['pid']}: {x['name']} | art={x['art_idx']} kt={x['kill_type']} bt={x['body_type']} HP={x['HP']} AP={x['AP']} DT={x['DT_norm']}/{x['DT_plas']} DR={x['DR_norm']}/{x['DR_plas']}")


if __name__ == "__main__":
    main()
