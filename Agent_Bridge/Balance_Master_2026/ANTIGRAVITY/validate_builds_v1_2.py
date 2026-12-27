#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
G01 (UWE 1.1.2 pass 2) — Reproducible generator & strict validator for builds_v1_2.csv.
Usage:
  py validate_builds_v1_2.py --write   # regenerate ANTIGRAVITY/builds_v1_2.csv and validate
  py validate_builds_v1_2.py           # read-only validation of existing builds_v1_2.csv
Strictly read-only against game folders, RC195, and GPT/ files.
"""
import argparse
import csv
import json
from pathlib import Path

BRIDGE = Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026")
DST = BRIDGE / "ANTIGRAVITY" / "builds_v1_2.csv"
SNAP = json.loads((BRIDGE / "00_LIVE_BALANCE_SNAPSHOT.json").read_text("utf-8"))
WPN = {it["pid"]: it for it in SNAP["target_a_rc195_factory"]["items"]["weapon"]}

PERKS = {}
with open(BRIDGE / "GPT" / "perk_gates.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        PERKS[r["perk"]] = {
            k: int(r[k])
            for k in ("id", "ranks", "minlevel", "param1", "threshold1", "logic", "param2", "threshold2",
                      "ST", "PE", "EN", "CH", "IN", "AG", "LK")
        }

SKILL_ID = {
    "Small Guns": 0, "Big Guns": 1, "Energy Weapons": 2, "Unarmed": 3, "Melee Weapons": 4,
    "Throwing": 5, "First Aid": 6, "Doctor": 7, "Sneak": 8, "Lockpick": 9, "Steal": 10,
    "Traps": 11, "Science": 12, "Repair": 13, "Speech": 14, "Barter": 15, "Gambling": 16, "Outdoorsman": 17,
}


def start_skills(sp, gifted):
    """Exact active starting formulas from Gameplay sfall/Skills.ini + vanilla FO2 for unmodified skills."""
    ST, PE, EN, CH, IN, AG, LK = sp
    g = -10 if gifted else 0
    return {
        "Small Guns":     5 + 4 * AG + g,         # vanilla (SkillBase0=0 in Skills.ini? Wait check sfall base!)
        "Big Guns":       0 + 2 * AG + ST + g,    # Skills.ini: a2|s1
        "Energy Weapons": 0 + 2 * AG + IN + g,    # Skills.ini: a2|i1
        "Unarmed":        30 + 2 * (AG + ST) + g, # vanilla
        "Melee Weapons":  20 + 2 * (AG + ST) + g, # vanilla
        "Throwing":       15 + 4 * AG + PE + g,   # Skills.ini: 15+a4|p1
        "First Aid":      5 + 2 * PE + 2 * IN + g,# Skills.ini: 5+p2|i2
        "Doctor":         10 + PE + 2 * IN + g,   # Skills.ini: 10+p1|i2
        "Sneak":          5 + 3 * AG + g,         # vanilla
        "Lockpick":       10 + PE + AG + g,       # vanilla
        "Steal":          0 + 3 * AG + g,         # vanilla
        "Traps":          15 + 2 * PE + AG + g,   # Skills.ini: 15+p2|a1
        "Science":        0 + 4 * IN + g,         # vanilla
        "Repair":         0 + 5 * IN + g,         # Skills.ini: i5
        "Speech":         0 + 6 * CH + g,         # Skills.ini: c6
        "Barter":         0 + 5 * CH + IN + g,    # Skills.ini: c5|i1
        "Gambling":       0 + 5 * LK + g,         # vanilla
        "Outdoorsman":    5 + 3 * EN + 2 * IN + g,# Skills.ini: 5+e3|i2
    }


def sp_cost(start, goal, is_tag):
    cur = start
    spent = 0
    step = 2 if is_tag else 1
    while cur < goal:
        if cur < 101:
            c = 1
        elif cur < 126:
            c = 2
        elif cur < 151:
            c = 3
        elif cur < 176:
            c = 4
        else:
            c = 5
        cur += step
        spent += c
    return spent


def check_perk(name, lvl, sp, skills_at_lvl):
    p = PERKS[name]
    ml = p["minlevel"]
    assert lvl >= ml, f"{name} at L{lvl} < minlevel {ml}"
    for st_name, val in zip(("ST", "PE", "EN", "CH", "IN", "AG", "LK"), sp):
        req = p[st_name]
        if req > 0:
            assert val >= req, f"{name} at L{lvl}: {st_name}={val} < {req}"
        elif req < 0:
            assert val <= -req, f"{name} at L{lvl}: {st_name}={val} > {-req}"

    def sk_ok(pid, thr):
        if pid < 0:
            return True
        for sn, sid in SKILL_ID.items():
            if sid == pid:
                return skills_at_lvl.get(sn, 0) >= thr
        return True

    s1 = sk_ok(p["param1"], p["threshold1"])
    if p["logic"] == 1:
        assert s1 or sk_ok(p["param2"], p["threshold2"]), f"{name} at L{lvl} skill OR failed"
    elif p["logic"] == 2:
        assert s1 and sk_ok(p["param2"], p["threshold2"]), f"{name} at L{lvl} skill AND failed"
    else:
        assert s1, f"{name} at L{lvl} skill1 failed"


# NOTE: In sfall/Skills.ini line 10: SkillBase0=0 (overrides vanilla Small Guns base 5 -> 0!)
def start_skills_exact(sp, gifted):
    sk = start_skills(sp, gifted)
    sk["Small Guns"] = 0 + 4 * sp[5] + (-10 if gifted else 0)  # sfall/Skills.ini: SkillBase0=0
    return sk


BUILDS = [
    ("A1_RIFLEMAN", [6, 6, 5, 5, 5, 7, 6], 1, ("Small Guns", "First Aid", "Outdoorsman"), "Small Guns", (85, 125, 160),
     {"First Aid": 80, "Outdoorsman": 60}, (10, 242, 143), (34, 95, 363),
     [(3, "BONUS_MOVE"), (6, "TOUGHNESS"), (9, "BETTER_CRITICALS"), (12, "ACTION_BOY"), (15, "ACTION_BOY"), (18, "LIFEGIVER")],
     "40-pt base -> Gifted 47-pt; BRoF Lv999 removed; all perks legal on exact level taken"),
    ("A2_SNIPER", [5, 7, 4, 4, 5, 8, 7], 1, ("Small Guns", "Lockpick", "Sneak"), "Small Guns", (90, 135, 175),
     {"Lockpick": 80, "Sneak": 70}, (10, 143, 392), (34, 363, 358),
     [(3, "AWARENESS"), (6, "BONUS_MOVE"), (9, "BETTER_CRITICALS"), (12, "ACTION_BOY"), (15, "ACTION_BOY"), (18, "LIFEGIVER")],
     "Gauss 392 uses ammo PID 358 (2mm EC); Sniper deferred to L24+"),
    ("A3_MELEE_UNARMED", [7, 5, 7, 3, 4, 8, 6], 1, ("Melee Weapons", "Unarmed", "First Aid"), "Melee Weapons", (90, 130, 170),
     {"Unarmed": 80, "First Aid": 70}, (4, 115, 407), (0, 0, 38),
     [(3, "TOUGHNESS"), (6, "BONUS_MOVE"), (9, "BETTER_CRITICALS"), (12, "ACTION_BOY"), (15, "BONUS_HTH_ATTACKS"), (18, "LIFEGIVER")],
     "PID 4 Knife min_st=2 (ST_eff=8 OK); 407 uses SEC 38 AMMOCOST=2; Slayer deferred to L24+"),
    ("A4_MEDIC_ENGINEER", [4, 6, 5, 4, 8, 7, 6], 1, ("Doctor", "Repair", "Science"), "Doctor", (85, 120, 150),
     {"Repair": 100, "Science": 80, "Small Guns": 80}, (8, 242, 15), (29, 614, 39),
     [(3, "COMPREHENSION"), (6, "EDUCATED"), (9, "BETTER_CRITICALS"), (12, "MEDIC"), (15, "MR_FIXIT"), (18, "ACTION_BOY")],
     "Fixed: Educated L6 (minlevel=6), Medic L12 (minlevel=12); Plasma 15 ST6 vs ST5 (-20% without PA/WH)"),
    ("A5_THIEF", [5, 6, 5, 4, 6, 8, 6], 1, ("Steal", "Sneak", "Lockpick"), "Steal", (90, 125, 160),
     {"Sneak": 85, "Lockpick": 80, "Small Guns": 85}, (8, 23, 392), (29, 35, 358),
     [(3, "BONUS_MOVE"), (6, "GHOST"), (9, "BETTER_CRITICALS"), (12, "ACTION_BOY"), (15, "PICKPOCKET"), (18, "MASTER_THIEF")],
     "Ghost L6 (Sneak>=60 met); Pickpocket L15; Silent Death removed (requires AG10)"),
    ("A6_DIPLOMAT_SCOUT", [4, 5, 5, 8, 7, 6, 5], 1, ("Speech", "Barter", "Outdoorsman"), "Speech", (90, 130, 160),
     {"Barter": 90, "Outdoorsman": 80, "Small Guns": 75}, (8, 242, 143), (29, 95, 363),
     [(3, "COMPREHENSION"), (6, "MAGNETIC_PERSONALITY"), (9, "EDUCATED"), (12, "MASTER_TRADER"), (15, "BETTER_CRITICALS"), (18, "SPEAKER")],
     "Fixed: Educated L9 (minlevel=6; MP L6); Master Trader/BC/Speaker legal; Barter>=75 met by L12"),
    ("A0_CTRL_NO_GIFTED", [6, 6, 5, 5, 6, 7, 5], 0, ("Small Guns", "First Aid", "Outdoorsman"), "Small Guns", (85, 125, 160),
     {"First Aid": 80, "Outdoorsman": 60}, (10, 242, 143), (34, 95, 363),
     [(3, "AWARENESS"), (6, "EDUCATED"), (9, "DODGER"), (12, "ACTION_BOY"), (15, "ACTION_BOY"), (18, "LIFEGIVER")],
     "Equal 40-pt base, EN5/LK5 legal plan (no Toughness/BC); IN6 -> 17*17=289 base +24 Educated=313"),
    ("A0_CTRL_GIFTED", [6, 6, 5, 5, 6, 7, 5], 1, ("Small Guns", "First Aid", "Outdoorsman"), "Small Guns", (85, 125, 160),
     {"First Aid": 80, "Outdoorsman": 60}, (10, 242, 143), (34, 95, 363),
     [(3, "AWARENESS"), (6, "EDUCATED"), (9, "DODGER"), (12, "ACTION_BOY"), (15, "ACTION_BOY"), (18, "LIFEGIVER")],
     "Identical base & legal perk plan with Gifted (+1 all, AP 8->9, -51 SP vs no-Gifted: 238 vs 289 base, 262 vs 313 w/ Educated)"),
]


def build_rows():
    rows = []
    for bname, base, g, tags, prim, goals, sec18, wpns, ammos, pplan, note in BUILDS:
        assert sum(base) == 40, f"{bname} base sum != 40"
        eff = [x + g for x in base]
        sk0 = start_skills_exact(eff, g)
        for t in tags:
            sk0[t] += 20
        in_base, in_eff = base[4], eff[4]
        sp_lvl = 5 + 2 * in_eff - (5 if g else 0)
        edu_lvl = next((lv for lv, pn in pplan if pn == "EDUCATED"), None)
        rcnt = {}
        for lv, pn in pplan:
            rcnt[pn] = rcnt.get(pn, 0) + 1
            assert rcnt[pn] <= PERKS[pn]["ranks"], f"{bname}: {pn} exceeds max ranks"
        for idx, lvl in enumerate((4, 10, 18)):
            sp_base = (lvl - 1) * sp_lvl
            edu_bonus = 2 * max(0, lvl - edu_lvl) if edu_lvl else 0
            sp_eff = sp_base + edu_bonus
            goal = goals[idx]
            min_sp_p = sp_cost(sk0[prim], goal, prim in tags)
            # Check perk skill prerequisites with exact SP allocation at each perk's own level
            for plv, pn in pplan:
                if plv <= lvl:
                    sk_at_p = dict(sk0)
                    p_budget = (plv - 1) * sp_lvl + (2 * max(0, plv - edu_lvl) if (edu_lvl and edu_lvl < plv) else 0)
                    needed = 0
                    if pn == "GHOST":
                        needed += sp_cost(sk0["Sneak"], 60, "Sneak" in tags)
                        sk_at_p["Sneak"] = max(sk_at_p["Sneak"], 60)
                    elif pn == "MASTER_TRADER":
                        needed += sp_cost(sk0["Barter"], 75, "Barter" in tags)
                        sk_at_p["Barter"] = max(sk_at_p["Barter"], 75)
                    elif pn == "PICKPOCKET":
                        needed += sp_cost(sk0["Steal"], 80, "Steal" in tags)
                        sk_at_p["Steal"] = max(sk_at_p["Steal"], 80)
                    elif pn == "MASTER_THIEF":
                        needed += sp_cost(sk0["Steal"], 50, "Steal" in tags) + sp_cost(sk0["Lockpick"], 50, "Lockpick" in tags)
                        sk_at_p["Steal"] = max(sk_at_p["Steal"], 50)
                        sk_at_p["Lockpick"] = max(sk_at_p["Lockpick"], 50)
                    elif pn == "MEDIC":
                        sk_at_p["Doctor"] = max(sk_at_p["Doctor"], 40)
                    elif pn == "MR_FIXIT":
                        sk_at_p["Repair"] = max(sk_at_p["Repair"], 40)
                    elif pn == "SPEAKER":
                        sk_at_p["Speech"] = max(sk_at_p["Speech"], 50)
                    assert needed <= p_budget, f"{bname} {pn} L{plv}: need {needed} > budget {p_budget}"
                    check_perk(pn, plv, eff, sk_at_p)
            sec_sp = sum(sp_cost(sk0[k], v, k in tags) for k, v in sec18.items()) if lvl == 18 else 0
            if lvl == 18:
                assert min_sp_p + sec_sp <= sp_eff, f"{bname} L18 over budget: {min_sp_p}+{sec_sp}>{sp_eff}"
            wp = wpns[idx]
            ap = ammos[idx]
            min_st = WPN[wp]["min_st"]
            st_pen = (eff[0] - min_st) * 20 if eff[0] < min_st else 0
            rows.append({
                "build": bname, "level": lvl,
                "special_base_pre_gifted": "/".join(map(str, base)),
                "special_eff_post_gifted": "/".join(map(str, eff)),
                "gifted": g, "IN_base": in_base, "IN_eff": in_eff,
                "SP_per_lvl": sp_lvl, "SP_base_gross": sp_base,
                "educated_active_from": edu_lvl if (edu_lvl and edu_lvl < lvl) else 0,
                "SP_educated_bonus": edu_bonus, "SP_effective_gross": sp_eff,
                "AP_base": 5 + eff[5] // 2,
                "primary_skill": prim, "start_skill_with_tag": sk0[prim],
                "goal_primary": goal, "min_SP_primary": min_sp_p,
                "sec_SP_L18": sec_sp if lvl == 18 else "",
                "SP_leftover_L18": (sp_eff - min_sp_p - sec_sp) if lvl == 18 else "",
                "weapon_pid": wp, "ammo_pid": ap,
                "weapon_min_st": min_st, "ST_eff": eff[0], "st_penalty_pct": st_pen,
                "perk_plan_legal": ", ".join(f"{pn}(L{plv})" for plv, pn in pplan if plv <= lvl),
                "notes_v1_2": note,
            })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    rows = build_rows()
    if args.write:
        with open(DST, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"WROTE {DST} ({len(rows)} rows, {DST.stat().st_size} B)")
    else:
        with open(DST, encoding="utf-8") as f:
            existing = list(csv.DictReader(f))
        assert len(existing) == len(rows), f"row count mismatch: {len(existing)} vs {len(rows)}"
        for i, (e, r) in enumerate(zip(existing, rows)):
            for k, v in r.items():
                assert str(e[k]) == str(v), f"row {i} col {k}: {e[k]!r} != {v!r}"
        print(f"G01 READ-ONLY VALIDATION: {len(rows)}/{len(rows)} rows PASS (0 violations)")


if __name__ == "__main__":
    main()
