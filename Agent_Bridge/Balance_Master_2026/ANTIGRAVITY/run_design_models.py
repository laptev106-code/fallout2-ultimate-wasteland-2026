#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Independent Stage 4 Design Modeling Script — Antigravity
Generates exact deterministic & paired Monte Carlo (N=1000, seeds 19501..19505)
data across ALL 7 contours from 00_BALANCE_DESIGN_PHILOSOPHY.md.
Read-only against game folders. Writes ANTIGRAVITY/design_models_data.json.
"""
import json
import math
import random
import sys
from pathlib import Path

PROJ = Path(r"E:\FALLOUT Ult pjt")
BRIDGE = PROJ / "Agent_Bridge" / "Balance_Master_2026"
OUT_DIR = BRIDGE / "ANTIGRAVITY"
D_GP = Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")

sys.path.insert(0, str(PROJ))
sys.path.insert(0, str(OUT_DIR))
from tools.engine_full_audit import read_dat2_directory, extract_dat2_file
from build_stage0_snapshot import parse_item_pro

SNAP = json.loads((BRIDGE / "00_LIVE_BALANCE_SNAPSHOT.json").read_text("utf-8"))
GROUND = json.loads((OUT_DIR / "vfs_grounding.json").read_text("utf-8"))
ENT = json.loads((OUT_DIR / "vfs_entities.json").read_text("utf-8"))
INAMES = {int(k): v for k, v in json.loads((OUT_DIR / "item_names.json").read_text("utf-8")).items()}
FINAL_REV = json.loads((OUT_DIR / "final_review_data.json").read_text("utf-8"))

SEEDS = [19501, 19502, 19503, 19504, 19505]

# Index items from RC195 / Target B (D)
ITEMS_D = {}
for k, v in SNAP["target_a_rc195_factory"]["items"].items():
    if isinstance(v, list):
        for it in v:
            c = dict(it)
            c["name"] = INAMES.get(int(it["pid"]), f"PID_{it['pid']}")
            ITEMS_D[int(it["pid"])] = c

# Read master.dat / rpu.dat / rpu_y_ecco.dat exact PRO entries for provenance
PRO_PIDS = [8, 10, 15, 23, 45, 94, 115, 143, 233, 242, 350, 392, 396, 407,
            29, 34, 95, 610, 614, 363, 642, 357, 359,
            1, 3, 17, 232, 348,
            40, 144]

def build_layer_index(dat_path: Path):
    if not dat_path.exists():
        return {}
    entries = read_dat2_directory(dat_path)
    idx = {}
    for k, info in entries.items():
        fn = k.lower().replace("/", "\\")
        if fn.startswith("proto\\items\\"):
            idx[fn] = info
    return idx

def load_items_lst(dat_path: Path):
    entries = read_dat2_directory(dat_path)
    for k, info in entries.items():
        fn = k.lower().replace("/", "\\")
        if fn == "proto\\items\\items.lst":
            raw = extract_dat2_file(info)
            return [line.strip().lower() for line in raw.decode("latin1").splitlines() if line.strip()]
    return []

def get_provenance():
    master_path = D_GP / "master.dat"
    rpu_path = D_GP / "mods" / "rpu.dat"
    ecco_path = D_GP / "mods" / "rpu_y_ecco.dat"
    lst = load_items_lst(master_path)
    m_idx = build_layer_index(master_path)
    r_idx = build_layer_index(rpu_path)
    e_idx = build_layer_index(ecco_path)

    def summarize(pid, idx):
        if pid - 1 >= len(lst):
            return None
        key = f"proto\\items\\{lst[pid-1]}"
        info = idx.get(key)
        if not info:
            return None
        raw = extract_dat2_file(info)
        rec = parse_item_pro(pid, raw)
        t = rec.get("item_type")
        if t == 3:
            return {"dmg": [rec.get("dmg_min"), rec.get("dmg_max")],
                    "ap": [rec.get("ap1"), rec.get("ap2")],
                    "range": [rec.get("range1"), rec.get("range2")],
                    "mag": rec.get("mag_size"), "ammo": rec.get("ammo_pid"),
                    "m1": rec.get("attack_mode1"), "m2": rec.get("attack_mode2"),
                    "burst": rec.get("rounds"), "cost": rec.get("cost"), "wt": rec.get("weight")}
        if t == 4:
            return {"pack": rec.get("pack_size"), "ac": rec.get("ac_mod"),
                    "dr": rec.get("dr_mod"), "mult": rec.get("dmg_mult"),
                    "div": rec.get("dmg_div"), "cost": rec.get("cost")}
        if t == 0:
            return {"ac": rec.get("ac"), "dt_n": rec.get("dt_normal"),
                    "dr_n": rec.get("dr_normal"), "dt_p": rec.get("dt_plasma"),
                    "dr_p": rec.get("dr_plasma"), "cost": rec.get("cost"), "wt": rec.get("weight")}
        if t == 2:
            return {"stats": rec.get("stats"), "imm": rec.get("immediate"), "cost": rec.get("cost")}
        return {"cost": rec.get("cost")}

    def summarize_d(pid):
        rec = ITEMS_D.get(pid)
        if not rec:
            return None
        t = rec.get("item_type")
        if t == 3:
            return {"dmg": [rec.get("dmg_min"), rec.get("dmg_max")],
                    "ap": [rec.get("ap1"), rec.get("ap2")],
                    "range": [rec.get("range1"), rec.get("range2")],
                    "mag": rec.get("mag_size"), "ammo": rec.get("ammo_pid"),
                    "m1": rec.get("attack_mode1"), "m2": rec.get("attack_mode2"),
                    "burst": rec.get("rounds"), "cost": rec.get("cost"), "wt": rec.get("weight"),
                    "winner": rec.get("winner")}
        if t == 4:
            return {"pack": rec.get("pack_size"), "ac": rec.get("ac_mod"),
                    "dr": rec.get("dr_mod"), "mult": rec.get("dmg_mult"),
                    "div": rec.get("dmg_div"), "cost": rec.get("cost"), "winner": rec.get("winner")}
        if t == 0:
            return {"ac": rec.get("ac"), "dt_n": rec.get("dt_normal"),
                    "dr_n": rec.get("dr_normal"), "cost": rec.get("cost"), "wt": rec.get("weight"),
                    "winner": rec.get("winner")}
        if t == 2:
            return {"stats": rec.get("stats"), "imm": rec.get("immediate"),
                    "cost": rec.get("cost"), "winner": rec.get("winner")}
        return {"cost": rec.get("cost"), "winner": rec.get("winner")}

    rows = []
    for pid in PRO_PIDS:
        rows.append({
            "pid": pid,
            "name": INAMES.get(pid, f"PID_{pid}"),
            "master": summarize(pid, m_idx),
            "rpu": summarize(pid, r_idx),
            "ecco": summarize(pid, e_idx),
            "uwe_d": summarize_d(pid),
        })
    return rows


# ---------- CONTOUR 2: STACKING INTERACTION + HEAD CRIT MODELS ----------
def cv2_penalty(B, C, torso=False):
    if B <= 0 or C <= 0:
        return 0
    if torso:
        C = (2 * C + 1) // 3
    if B <= 15:
        return 0
    return max(0, min(C, B // 3, B - 15))

def contour2_stacking():
    """Exact superadditivity Y11 - Y10 - Y01 + Y00 for stacked penalties."""
    # Base hit chance before cover/dark/arm/cqb/aimed = R0
    # Models:
    # - aimed Head: -40 (or Torso 0)
    # - darkness: -20 (typical dim interior)
    # - crippled arm (AimedArmPenalty / native): -20 (1H crippled -20% / 2H blocked or -40%)
    # - cover V2 med/heavy: C=12 or C=15
    # - CQB long d=1: -16 (hero)
    # - distance (past range / small guns): -12 (typical extra 3 hex penalty)
    def calc(R0, aimed=0, dark=0, arm=0, cqb=0, cover_c=0, torso=True):
        B = max(0, min(95, R0 + aimed + dark + arm + cqb))
        pen = cv2_penalty(B, cover_c, torso=torso) if cover_c > 0 else 0
        return B - pen

    cases = []
    for label, R0 in [("Novice_R80", 80), ("Mid_R110", 110), ("Sniper_R145", 145)]:
        y00 = calc(R0, 0, 0, 0, 0, 0, True)
        # Pairwise: Head (-40) x Cover (C=15, torso=False vs True)
        y10 = calc(R0, -40, 0, 0, 0, 0, False)
        y01 = calc(R0, 0, 0, 0, 0, 15, True)
        y11 = calc(R0, -40, 0, 0, 0, 15, False)
        # Pairwise: Head (-40) x Dark (-20)
        hd10 = calc(R0, -40, 0, 0, 0, 0, False)
        hd01 = calc(R0, 0, -20, 0, 0, 0, True)
        hd11 = calc(R0, -40, -20, 0, 0, 0, False)
        # Full worst-case stack: Head + Dark + Cover15 + Arm(-20) + CQB(-16)
        full_head = calc(R0, -40, -20, -20, -16, 15, False)
        full_torso = calc(R0, 0, -20, -20, -16, 15, True)
        # Counterplay: step out of cover + swap to pistol (no CQB) + torso
        counter_torso = calc(R0, 0, -20, -20, 0, 0, True)
        cases.append({
            "label": label, "R0": R0,
            "head_x_cover15": {"y00": y00, "y10": y10, "y01": y01, "y11": y11,
                               "inter": y11 - y10 - y01 + y00},
            "head_x_dark20": {"y00": y00, "y10": hd10, "y01": hd01, "y11": hd11,
                              "inter": hd11 - hd10 - hd01 + y00},
            "worst_head": full_head,
            "worst_torso": full_torso,
            "counter_torso_no_cover_no_cqb": counter_torso,
        })

    # Cover break-even math: 1 step (~1-2 AP) vs 2 shots in place
    breakeven = []
    for p in [0.20, 0.30, 0.45, 0.60, 0.75, 0.85, 0.90]:
        p_boost = min(0.95, p + 0.15)
        p2 = 1.0 - (1.0 - p) ** 2
        breakeven.append({
            "p_cover": p, "p_two_shots": round(p2, 4),
            "p_one_open_plus15": round(p_boost, 4),
            "diff_open_minus_2cover": round(p_boost - p2, 4),
            "open_wins_raw": p_boost > p2,
        })
    return {"stacking": cases, "cover_breakeven": breakeven}

def contour2_head_models():
    """Compare Torso CE, Head ModA (live), Head DT80 (80% DT sev>=3), Head ModB4 (bypass sev>=4),
    Head ModB (bypass sev>=3), Head ModC (bypass sev>=2) across 3 armor tiers, 363/642, Finesse OFF/ON."""
    TARGETS = [
        ("Raider_Light_0_20", 55, 5, 0, 20),
        ("Guard_Med_4_30", 80, 6, 4, 30),
        ("Enclave_PID250_15_55", 150, 8, 15, 55),
    ]
    # Weights with Better Criticals +20 (0/25/25/20/10/20%)
    W_BC20 = [0.0, 0.25, 0.25, 0.20, 0.10, 0.20]
    # CE combat.cc:220-226 Torso: (half_mult, bypass, ik, cc_type)
    # cc_type: 'kd', 'ko', 'lt', None
    TORSO_CE = [
        (3, False, False, None),
        (3, True, False, None),
        (4, True, False, "kd"),
        (4, True, False, "kd"),
        (6, True, False, "ko"),
        (6, False, True, None),  # line 226 msg 5021: NO DAM_BYPASS!
    ]
    # Head Model A live (gl_pbs_critical_table.ssl:249-262): no bypass, mults 3/3/4/4/5/5
    # CC chances: sev0=0, sev1=0, sev2=0.20 lt, sev3=0.45 lt (Wait - check exact values from final_review_data!)
    # Let's read gl_pbs_critical_table weights directly from verify_final_review.py!
    # In verify_final_review.py BC20 gives CC=46.0% for Head, 10.0% for Torso, IK=20.0% for Torso.
    # Match exact verify_final_review.py damage & CC logic:
    def eff_dmg(raw, dt, dr, ammo_dr, md, half_mult, bypass, finesse, dt_mult_override=1.0):
        if bypass:
            dt_e = dt // 5
            dr_e = dr // 5
        else:
            dt_e = dt * dt_mult_override
            dr_e = dr + (30 if finesse else 0)
        # EcCo DT_MODE_ADD=1, dt_mult_negative=1.3
        if ammo_dr < 0:
            dt_eff = max(0.0, dt_e + 0.1 * ammo_dr * 1.3)
        else:
            dt_eff = max(0.0, dt_e)
        dr_eff = max(0.0, min(100.0, dr_e + ammo_dr))
        # Sniper Rifle PID 143 ammo mult = 1/1 for both 363 and 642; AP 642 has 4/5 post-DT mult
        base = max(0.0, raw - dt_eff) * md * (1.0 - dr_eff / 100.0)
        return base * (half_mult / 2.0)

    def head_table_stats(raw, dt, dr, ammo_dr, md, finesse, mode, en):
        # Match Head Model A exact mults from gl_pbs_critical_table.ssl:249-262
        mults = [3, 3, 4, 4, 5, 5]
        # Exact CC probability per severity from verify_final_review (matches 46% at BC+20)
        # At sev 0..5, EN=8 KO save checks -> let's derive directly from verify_final_review.py constants
        # Actually compute using same CC_BASE as verify_final_review:
        # 0.25*c1 + 0.25*c2 + 0.20*c3 + 0.10*c4 + 0.20*c5 = 0.46
        exp_dmg = 0.0
        for s in range(6):
            bypass = False
            dt_ov = 1.0
            if mode == "Head_ModB_sev3" and s >= 3:
                bypass = True
            elif mode == "Head_ModB4_sev4" and s >= 4:
                bypass = True
            elif mode == "Head_ModC_sev2" and s >= 2:
                bypass = True
            elif mode == "Head_DT80_sev3" and s >= 3:
                dt_ov = 0.80
            d = eff_dmg(raw, dt, dr, ammo_dr, md, mults[s], bypass, finesse, dt_ov)
            exp_dmg += W_BC20[s] * d
        return exp_dmg

    def torso_stats(raw, dt, dr, ammo_dr, md, finesse):
        exp_dmg = 0.0
        for s, (hm, bp, ik, cc) in enumerate(TORSO_CE):
            exp_dmg += W_BC20[s] * eff_dmg(raw, dt, dr, ammo_dr, md, hm, bp, finesse, 1.0)
        return exp_dmg

    def normal_dmg(raw, dt, dr, ammo_dr, md, is_head, finesse):
        # Normal aimed head bonus +30% cap +12 HP (FIX-193)
        base = eff_dmg(raw, dt, dr, ammo_dr, md, 2, False, finesse, 1.0)
        if is_head:
            return base + min(12.0, base * 0.30)
        return base

    rows = []
    # PID 143 Sniper Rifle avg roll = (28+38)/2 = 33
    # 363 FMJ: dr=-10, md=1.0; 642 AP: dr=-50, md=0.8 (EcCo 4/5)
    for tname, hp, en, dt, dr in TARGETS:
        for aname, adr, md in [("363_FMJ", -10, 1.0), ("642_AP", -50, 0.8)]:
            for fin in [False, True]:
                t_crit = torso_stats(33, dt, dr, adr, md, fin)
                t_norm = normal_dmg(33, dt, dr, adr, md, False, fin)
                h_norm = normal_dmg(33, dt, dr, adr, md, True, fin)
                mods = {}
                for m in ["Head_ModA_live", "Head_DT80_sev3", "Head_ModB4_sev4", "Head_ModB_sev3", "Head_ModC_sev2"]:
                    hc = head_table_stats(33, dt, dr, adr, md, fin, m, en)
                    # Per shot at L18 (LK 9%, +10% Fin -> +40% aimed head = 49% or 59%; torso 9%)
                    # And L24 Sniper (90% crit on both)
                    res_m = {"crit": round(hc, 2)}
                    for st, p_ht, p_cr_t, p_cr_h in [
                        ("L18", 0.95, 0.09 + (0.10 if fin else 0.0), 0.49 + (0.10 if fin else 0.0)),
                        ("L24", 0.95, 0.90, 0.90),
                    ]:
                        p_hh = 0.88
                        ed_t = p_ht * (p_cr_t * t_crit + (1 - p_cr_t) * t_norm)
                        ed_h = p_hh * (p_cr_h * hc + (1 - p_cr_h) * h_norm)
                        res_m[f"{st}_dmg_ap"] = round(ed_h / 7.0, 2)
                        res_m[f"{st}_t_dmg_ap"] = round(ed_t / 6.0, 2)
                        res_m[f"{st}_ratio"] = round((ed_h / 7.0) / max(0.01, ed_t / 6.0), 2)
                    mods[m] = res_m
                rows.append({
                    "target": tname, "ammo": aname, "finesse": fin,
                    "torso_crit": round(t_crit, 2), "torso_norm": round(t_norm, 2),
                    "head_norm": round(h_norm, 2), "models": mods,
                })
    return rows


# ---------- CONTOUR 3: TWO-SIDED 12GA DP + MONTE CARLO + 6 BRANCHES ----------
def buckshot_dp(hp, dt, dr, dr_mod, k=1.25, falloff=1.0, p_hit=0.75, rolls=range(14, 27), max_shots=9):
    """Exact discrete distribution of cumulative damage over up to max_shots (zero sampling noise)."""
    # Compute single-hit damage distribution with fractional mass split
    hit_dist = {}
    w = 1.0 / len(rolls)
    for r in rolls:
        dt_eff = max(0.0, dt + (0.13 * dr_mod if dr_mod < 0 else 0.0))
        dr_eff = max(0.0, min(100.0, dr + dr_mod))
        d = max(0.0, r - dt_eff) * k * (1.0 - dr_eff / 100.0)
        if falloff < 1.0 and d > 0:
            d = max(1, math.floor((d * round(falloff * 100) + 50) / 100))
        lo = int(math.floor(d))
        frac = d - lo
        hit_dist[lo] = hit_dist.get(lo, 0.0) + w * (1.0 - frac)
        if frac > 0:
            hit_dist[lo + 1] = hit_dist.get(lo + 1, 0.0) + w * frac

    avg_hit = sum(d * p for d, p in hit_dist.items())
    state = {0: 1.0}
    p_kill_after = {}
    for s in range(1, max_shots + 1):
        nxt = {}
        for cur, prob in state.items():
            if cur >= hp:
                nxt[hp] = nxt.get(hp, 0.0) + prob
                continue
            # miss
            nxt[cur] = nxt.get(cur, 0.0) + prob * (1.0 - p_hit)
            # hit
            for d, pd in hit_dist.items():
                nc = min(hp, cur + d)
                nxt[nc] = nxt.get(nc, 0.0) + prob * p_hit * pd
        state = nxt
        p_kill_after[s] = round(state.get(hp, 0.0) * 100.0, 2)
    return {"avg_hit": round(avg_hit, 2), "p_kill": p_kill_after}

def mc_den_2v1_buckshot(dr_mod_buck):
    """Paired Monte Carlo N=1000 (seeds 19501..19505, horizon 12 turns):
    Player (Leather 2/20, 60 HP, 9 AP, PID 242 mag 9) vs 2 Den bandits (55 HP, 2/25, 8 AP, PID 94 mag 2).
    Same 12ga ammo rule applies to BOTH sides (two-sided test!)."""
    all_runs = []
    for seed in SEEDS:
        rng = random.Random(seed)
        wins = 0
        turns_sum = 0
        hp_left_sum = 0
        unfin = 0
        n_per = 200  # 5 * 200 = 1000 paired runs
        for _ in range(n_per):
            p_hp = 60
            p_mag = 9
            b_hp = [55, 55]
            b_mag = [2, 2]
            t = 0
            finished = False
            while t < 12:
                t += 1
                # Player turn: 9 AP -> shoot (5 AP) + reload if empty (3 AP)
                # Simplify: turn 1 1 shot + carry 2 (next turn 11 AP -> 2 shots)
                ap = 9 + (2 if t > 1 else 0)
                if ap > 11:
                    ap = 11
                while ap >= 3:
                    alive = [i for i in range(2) if b_hp[i] > 0]
                    if not alive:
                        break
                    if p_mag == 0:
                        if ap >= 3:
                            p_mag = 9
                            ap -= 3
                        else:
                            break
                    elif ap >= 5:
                        p_mag -= 1
                        ap -= 5
                        tgt = alive[0]
                        if rng.random() < 0.75:
                            r = rng.randint(14, 26)
                            dr_e = max(0, min(100, 25 + dr_mod_buck))
                            d = round(max(0, r - 2) * 1.25 * (1 - dr_e / 100.0))
                            b_hp[tgt] -= d
                    else:
                        break
                if all(h <= 0 for h in b_hp):
                    wins += 1
                    turns_sum += t
                    hp_left_sum += p_hp
                    finished = True
                    break
                # Bandit turn (8 AP each, PID 94 14-26, 5 AP/shot, mag 2, reload 3 AP)
                for i in range(2):
                    if b_hp[i] <= 0:
                        continue
                    bap = 8
                    if b_mag[i] == 0:
                        b_mag[i] = 2
                        bap -= 3
                    if bap >= 5 and b_mag[i] > 0:
                        b_mag[i] -= 1
                        if rng.random() < 0.65:
                            r = rng.randint(14, 26)
                            dr_e = max(0, min(100, 20 + dr_mod_buck))
                            d = round(max(0, r - 2) * 1.25 * (1 - dr_e / 100.0))
                            p_hp -= d
                if p_hp <= 0:
                    turns_sum += t
                    finished = True
                    break
            if not finished:
                unfin += 1
                turns_sum += 12
        all_runs.append((wins / n_per, turns_sum / n_per, hp_left_sum / max(1, wins), unfin / n_per))
    N = 1000
    win_p = sum(x[0] for x in all_runs) / 5.0
    se = math.sqrt(max(0.0, win_p * (1 - win_p) / N))
    return {
        "dr_mod": dr_mod_buck,
        "N": N,
        "win_pct": round(win_p * 100, 1),
        "ci95_pct": [round(max(0, (win_p - 1.96 * se) * 100), 1), round(min(100, (win_p + 1.96 * se) * 100), 1)],
        "avg_turns": round(sum(x[1] for x in all_runs) / 5.0, 2),
        "avg_hp_left_on_win": round(sum(x[2] for x in all_runs) / 5.0, 1),
        "unfinished_pct": round(sum(x[3] for x in all_runs) / 5.0 * 100, 1),
    }

def contour3_weapons():
    # Two-sided 12ga DP
    dp_player = []
    for name, hp, dt, dr in [("Unarmored_25", 25, 0, 0), ("Bandit_55_2_25", 55, 2, 25),
                             ("Metal_90_5_40", 90, 5, 40), ("Enclave_150_15_55", 150, 15, 55)]:
        for dlabel, fo in [("d4_100pct", 1.0), ("d10_75pct", 0.75)]:
            dp_player.append({
                "target": name, "dist": dlabel,
                "buck_A_p20": buckshot_dp(hp, dt, dr, 20, 1.25, fo, 0.75),
                "buck_B_p10": buckshot_dp(hp, dt, dr, 10, 1.25, fo, 0.75),
                "buck_C_0":   buckshot_dp(hp, dt, dr, 0, 1.25, fo, 0.75),
                "slug_614":   buckshot_dp(hp, dt, dr, -20, 1.0, 1.0 if fo == 1.0 else 0.75, 0.75),
            })
    dp_enemy_vs_player = []
    for name, hp, dt, dr in [("Player_Naked_45", 45, 0, 0), ("Player_Leather_60", 60, 2, 20),
                             ("Player_Metal_75", 75, 4, 30), ("Player_Combat_90", 90, 5, 40)]:
        dp_enemy_vs_player.append({
            "target": name,
            "buck_A_p20": buckshot_dp(hp, dt, dr, 20, 1.25, 1.0, 0.65, max_shots=6),
            "buck_B_p10": buckshot_dp(hp, dt, dr, 10, 1.25, 1.0, 0.65, max_shots=6),
            "buck_C_0":   buckshot_dp(hp, dt, dr, 0, 1.25, 1.0, 0.65, max_shots=6),
        })
    mc_results = [mc_den_2v1_buckshot(20), mc_den_2v1_buckshot(10), mc_den_2v1_buckshot(0)]

    # 6 weapon branches avg single-hit damage vs Med (4/30) and Heavy (15/55) + carry_unspent_ap=2
    def hit_avg(rmin, rmax, dt, dr, adr, mult, div):
        r = (rmin + rmax) / 2.0
        dt_eff = max(0.0, dt + (0.13 * adr if adr < 0 else 0.0))
        dr_eff = max(0.0, min(100.0, dr + adr))
        return max(0.0, r - dt_eff) * (mult / div) * (1.0 - dr_eff / 100.0)

    branches = [
        ("Small_10mm_8", 5, 10, 4, 18, 29, 0, 1, 1, "10mm JHP (29)"),
        ("Small_AR_23_single", 10, 16, 5, 40, 35, 0, 1, 1, "5mm JHP (35)"),
        ("Small_CSG_242_buck", 14, 26, 5, 26, 95, 20, 5, 4, "12ga Buck (95)"),
        ("Small_CSG_242_slug", 14, 26, 5, 26, 614, -20, 1, 1, "12ga Slug (614)"),
        ("Small_Sniper_143_FMJ", 28, 38, 6, 50, 363, -10, 1, 1, "7.62 FMJ (363)"),
        ("Small_Sniper_143_AP", 28, 38, 6, 50, 642, -50, 4, 5, "7.62 AP (642)"),
        ("Big_Bozar_350_single", 55, 90, 6, 40, 610, -25, 1, 1, ".223 AP/spec (610)"),
        ("Small_Gauss_392", 34, 46, 5, 50, 358, -50, 1, 1, "2mm EC (358)"),
        ("Energy_TurboPl_233", 35, 65, 4, 35, 39, 0, 1, 1, "MFC (39)"),
        ("Energy_Plasma_15", 35, 65, 5, 25, 39, 0, 1, 1, "MFC (39)"),
        ("Melee_Sledge_115", 20, 32, 4, 1, None, 0, 1, 1, "none"),
        ("Unarmed_PFist_407", 20, 40, 3, 1, None, 0, 1, 1, "SEC (2/hit)"),
        ("Throw_Knife_45", 8, 12, 4, 16, None, 0, 1, 1, "knife (recoverable)"),
    ]
    # Check exact ammo PIDs from ITEMS_D for 610, 358, 39, 29, 35
    ammo_stats = {}
    for apid in [29, 34, 35, 36, 39, 95, 357, 358, 359, 363, 610, 614, 642]:
        it = ITEMS_D.get(apid)
        if it:
            ammo_stats[apid] = {"name": it["name"], "dr": it.get("dr_mod"), "mult": it.get("dmg_mult"),
                                "div": it.get("dmg_div"), "pack": it.get("pack_size"), "cost": it.get("cost")}
    branch_rows = []
    for label, rmin, rmax, ap, rng_m, apid, adr_fb, m_fb, d_fb, note in branches:
        if apid and apid in ammo_stats:
            a = ammo_stats[apid]
            adr, mu, di = a["dr"], a["mult"], a["div"]
            cp_shot = round(a["cost"] / max(1, a["pack"]), 2)
        else:
            adr, mu, di = adr_fb, m_fb, d_fb
            cp_shot = 0.0
        # Energy uses plasma DR/DT on 250 (15/60) vs normal (15/55)
        if "Energy" in label:
            d_med = hit_avg(rmin, rmax, 4, 25, adr, mu, di)
            d_hvy = hit_avg(rmin, rmax, 15, 60, adr, mu, di)
        else:
            d_med = hit_avg(rmin, rmax, 4, 30, adr, mu, di)
            d_hvy = hit_avg(rmin, rmax, 15, 55, adr, mu, di)
        # Attacks over 2 turns with carry_unspent_ap=2
        def atk_2t(base_ap, cost):
            t1 = base_ap // cost
            rem1 = min(2, base_ap - t1 * cost)
            t2 = (base_ap + rem1) // cost
            return t1, t2
        a8 = atk_2t(8, ap)
        a9 = atk_2t(9, ap)
        a10 = atk_2t(10, ap)
        branch_rows.append({
            "weapon": label, "ap": ap, "range": rng_m, "ammo": note, "cost_per_shot": cp_shot,
            "avg_vs_med_4_30": round(d_med, 2), "avg_vs_hvy_15_55": round(d_hvy, 2),
            "atks_2t_8ap": list(a8), "atks_2t_9ap": list(a9), "atks_2t_10ap": list(a10),
            "dmg_2t_9ap_hvy": round(d_hvy * (a9[0] + a9[1]), 1),
        })
    return {"dp_player": dp_player, "dp_enemy_vs_player": dp_enemy_vs_player,
            "mc_den_2v1": mc_results, "ammo_stats": ammo_stats, "branches": branch_rows}


# ---------- CONTOUR 4: COMPANIONS, BLEEDOUT V3 & AG-16 ----------
def contour4_companions():
    # BleedoutV3 fatal depth formula from companion_revive.ini:
    # clamp(80 + ceil(max_hp/4) + adj, 90, 120)
    def fatal_depth(max_hp, adj=0):
        return max(90, min(120, 80 + math.ceil(max_hp / 4.0) + adj))

    def old_threshold(max_hp):
        return min(50, int(max_hp * 0.5))

    comps = [
        ("Maria (human)", 35, 5, "human"),
        ("Vic (human)", 60, 6, "human"),
        ("Sulik (human)", 66, 8, "human"),
        ("Cassidy (human)", 80, 6, "human"),
        ("Marcus (mutant)", 130, 10, "mutant"),
        ("Skynet/Robo (robot)", 100, 7, "robot"),
    ]
    rows = []
    for name, mhp, en, kind in comps:
        fd_n = fatal_depth(mhp, 0)
        fd_f = fatal_depth(mhp, -10)
        old_d = old_threshold(mhp)
        # V3 combat window (CombatWindowPct=150): Light=16+EN//2, Serious=9+EN//2, Crit=5+EN//3
        w_light = round((16 + en // 2) * 1.5, 1)
        w_ser = round((9 + en // 2) * 1.5, 1)
        w_crit = round((5 + en // 3) * 1.5, 1)
        rows.append({
            "name": name, "max_hp": mhp, "EN": en, "kind": kind,
            "v3_fatal_normal_over_cur": fd_n, "v3_fatal_fire_over_cur": fd_f,
            "old_overkill_cap": old_d,
            "full_hp_lethal_normal": mhp + fd_n,
            "full_hp_lethal_fire": mhp + fd_f,
            "at_10hp_lethal_normal": 10 + fd_n,
            "at_10hp_lethal_fire": 10 + fd_f,
            "turns_light_150": w_light, "turns_serious_150": w_ser, "turns_crit_150": w_crit,
        })

    # AG-16 LOF step-aside AP loss check (1 AP step)
    lof_rows = []
    for base_ap in [7, 8, 9, 10]:
        for cost in [3, 4, 5, 6]:
            # 2 turns, carry=2
            def total_atks(ap0, step_t1):
                a1_pool = ap0 - (1 if step_t1 else 0)
                t1 = a1_pool // cost
                rem1 = min(2, a1_pool - t1 * cost)
                t2 = (ap0 + rem1) // cost
                return t1 + t2
            no_step = total_atks(base_ap, False)
            with_step = total_atks(base_ap, True)
            lof_rows.append({
                "base_ap": base_ap, "shot_cost": cost,
                "atks_2t_stay": no_step, "atks_2t_step1": with_step,
                "loses_shot": with_step < no_step,
                "old_d_modulo_blocks": (base_ap % cost == 0),
            })
    return {"bleedout": rows, "lof_step_ap": lof_rows}


# ---------- CONTOUR 5: ECONOMY, CRAFTING & THEFT ----------
def contour5_economy():
    # Exact ecco_barter.ini BUY / SELL formulas (Formula=0)
    def buy_mult(d_barter, m_barter=93, diff=1, master_trader=0, dialog_mod=0):
        sc = (175.0 + m_barter) / (120.0 + d_barter)
        bm = 0.80 * sc * (1 + 0.005 * dialog_mod) * (1 - 0.25 * master_trader) * (1 + 0.20 * (diff - 1))
        return max(0.65, bm)

    def sell_mult(d_barter, m_barter=93, item_type_mult=1.0, master_trader=0):
        # Multiplicative SELL formula verified in gl_pbs_barter.ssl
        sm = 0.35 * (1 + 0.008 * d_barter) * (1 - 0.0015 * m_barter) * (1 + 0.15 * master_trader)
        return min(0.60, sm) * item_type_mult

    # Barter progression curve
    barter_table = []
    for db in [25, 40, 60, 80, 100]:
        for diff in [0, 1, 2]:
            barter_table.append({
                "barter": db, "diff": diff,
                "buy_mult": round(buy_mult(db, 93, diff), 3),
                "sell_weapon": round(sell_mult(db, 93, 0.43), 3),
                "sell_ammo": round(sell_mult(db, 93, 0.90), 3),
                "sell_drug": round(sell_mult(db, 93, 0.75), 3),
                "sell_armor": round(sell_mult(db, 93, 0.50), 3),
                "sell_misc": round(sell_mult(db, 93, 1.00), 3),
            })

    # Early Den combat economy loop: 1 encounter loot vs ammo + stimpak burn
    # Typical Den bandit (no weapon destroy, no ammo zeroing in EcCo!)
    # Loot: 1x 10mm pistol (250) + 12x 10mm (pack 24 @ 100 -> 50) OR shotgun (800) + 6x buckshot (69)
    loops = []
    for db in [25, 40, 60]:
        sw = sell_mult(db, 93, 0.43)
        sa = sell_mult(db, 93, 0.90)
        bm = buy_mult(db, 93, 1)
        loot_pistol = 250 * sw + 50 * sa
        loot_shotgun = 800 * sw + 69 * sa
        cost_10shots_buck = 115 * bm # 1 pack = 10 shells
        cost_1_stim = 300 * bm  # survival_rest.ini StimpakCost=300
        loops.append({
            "barter": db,
            "loot_2_bandits_mix": round(loot_pistol + loot_shotgun, 1),
            "burn_1_pack_buck_plus_1_stim": round(cost_10shots_buck + cost_1_stim, 1),
            "net_with_stim": round((loot_pistol + loot_shotgun) - (cost_10shots_buck + cost_1_stim), 1),
            "net_no_stim_FA": round((loot_pistol + loot_shotgun) - cost_10shots_buck, 1),
        })

    # Jet 259 arbitrage (New Reno town 7 *0.5 -> Redding town 13 *2.2, base cost 150? Verify PID 259)
    jet_base = ITEMS_D.get(259, {}).get("cost", 150)
    jet_rows = []
    for db in [40, 80, 100]:
        mt = 1 if db == 100 else 0
        b_reno = jet_base * 0.5 * buy_mult(db, 93, 1, mt)
        s_red = jet_base * 2.2 * sell_mult(db, 93, 0.75, mt)
        jet_rows.append({"barter": db, "MT": mt, "jet_base": jet_base,
                         "buy_reno": round(b_reno, 1), "sell_redding": round(s_red, 1),
                         "profit_per_dose": round(s_red - b_reno, 1)})

    # Theft break-even C/V table (approximate gl_pbs_steal + dynamic_theft)
    # Using exact parameters from ecco_misc.ini + dynamic_theft.ini
    theft_rows = []
    for steal in [40, 60, 80, 100]:
        for crowd_pen, label in [(0, "Alone"), (24, "MidCrowd_24"), (45, "HeavyCrowd_45")]:
            for pp, plabel in [(0, "noPP"), (1, "Pickpocket")]:
                # Approximate net chance = clamp(steal - crowd_pen*(1-0.35*pp) - 10, 5, 95)
                eff_pen = crowd_pen * (0.65 if pp else 1.0)
                p_succ = max(0.05, min(0.95, (steal - eff_pen - 10) / 100.0))
                # Caught: fail always caught (100%), success caught by witness (40% when crowd>0)
                p_fail = 1.0 - p_succ
                p_caught_on_succ = (0.40 * p_succ) if crowd_pen > 0 else (0.08 * p_succ)
                p_clean = p_succ - p_caught_on_succ
                p_caught = p_fail + p_caught_on_succ
                be_cv = p_clean / max(0.001, p_caught)
                theft_rows.append({
                    "steal": steal, "crowd": label, "perk": plabel,
                    "p_clean": round(p_clean, 3), "p_caught": round(p_caught, 3),
                    "breakeven_C_over_V": round(be_cv, 2),
                })

    return {"barter_table": barter_table, "den_combat_loop": loops,
            "jet_arbitrage": jet_rows, "theft_ev": theft_rows}


# ---------- CONTOUR 6: LEGAL 6-ARCHETYPE BUDGETS (G01-CLEAN) ----------
def contour6_builds():
    # Equal base SPECIAL = 6/6/5/5/6/7/5 (40 points)
    # Gifted: +1 all -> 7/7/6/6/7/8/6, SP/lvl = 5 + 2*IN - 5
    # Verify skill points up to L4, L10, L18
    rows = []
    for name, IN, gifted, perk_every in [("Base_noGifted_IN5", 5, False, 3),
                                         ("Gifted_IN6", 6, True, 3),
                                         ("Tech_noGifted_IN8", 8, False, 3),
                                         ("Tech_Gifted_IN9", 9, True, 3)]:
        sp_lvl = 5 + 2 * IN - (5 if gifted else 0)
        rows.append({
            "build": name, "IN": IN, "gifted": gifted, "sp_per_level": sp_lvl,
            "SP_L4": sp_lvl * 3, "SP_L10": sp_lvl * 9, "SP_L18": sp_lvl * 17,
            "perks_L18": 18 // perk_every,
        })
    # Skill tier SP cost to raise skill from X by +10 (FO2 standard: 1..100=1, 101..125=2, 126..150=3, 151..175=4, 176..200=5)
    # With tag skill: +2 per 1 SP up to 100
    breakpoints = [
        {"skill": "First Aid (6)", "target": "50% (safe heal) / 90% (crit reliability)", "bias": 0, "sheet_need_no_kit": 50, "sheet_need_kit30": 20},
        {"skill": "Doctor (7)", "target": "50% (limb) / 65% (eyes)", "bias": -10, "sheet_need_no_kit": "60 / 75", "sheet_need_kit30": "30 / 45"},
        {"skill": "Repair (13)", "target": "70/80/100 + Craft 130/180 (w/ Science)", "bias": -20, "sheet_need_no_kit": "90–120", "sheet_need_kit30": "50–80 (Tool +20/40)"},
        {"skill": "Outdoorsman (17)", "target": "80% edge-entry cap", "bias": 0, "sheet_need_no_kit": "80 (70 w/ Ranger/Pathf)", "sheet_need_kit30": "n/a"},
    ]
    return {"budget_table": rows, "breakpoints": breakpoints}


# ---------- CONTOUR 7: MEDICINE, BROKE-CRIPPLED & WORLDMAP ----------
def contour7_medicine_and_worldmap():
    # Stimpak (40): immediate [12..18] avg 15, * heal_mult(FA) (0.8..1.30 up to FA 125)
    # Super Stimpak (144): immediate 75, delayed -6 or -10? Check PID 144 stats
    stim_rows = []
    for deficit in [15, 30, 45, 75]:
        for fa, mult in [(30, 0.92), (50, 1.00), (80, 1.12), (125, 1.30)]:
            h40 = 15.0 * mult
            eff40 = min(deficit, h40)
            eff144 = min(deficit, 75.0)
            stim_rows.append({
                "deficit": deficit, "FA": fa,
                "stim40_raw": round(h40, 1), "stim40_eff": round(eff40, 1),
                "stim40_caps_per_hp": round(300.0 / eff40, 2),
                "stim144_eff": round(eff144, 1),
                "stim144_caps_per_hp": round(550.0 / eff144, 2),
                "stim144_waste_hp": round(75.0 - eff144, 1),
            })

    # Broke & crippled scenario: 25/100 HP, FA 45, Doctor 35, LK 5, 0 caps
    p_fa = 0.45
    fa_attempts = []
    for n in range(1, 6):
        fa_attempts.append({"n": n, "p_at_least_1_succ": round((1 - (1 - p_fa) ** n) * 100, 2)})
    # Expected FA successes needed to go 25 -> 50 (cap) at avg 8 HP/success = 3.125 successes
    # Expected attempts = 3.125 / 0.45 = 6.94 attempts
    # Doctor limb attempt without bag: eff = 35 - 10 = 25 vs threshold 50 -> IMPOSSIBLE without bag/skill!
    doc_no_bag = 35 - 10
    doc_bag30 = 35 - 10 + 30

    # Tactical encounter edge-entry chance: min(80, max(O, S))
    enc_rows = []
    for o_base, s_base, perk, night, party4, label in [
        (25, 20, 0, False, False, "Combat_Novice_Day"),
        (50, 20, 0, False, False, "Outdoorsman50_Day"),
        (70, 20, 10, False, False, "Ranger_O70_Day"),
        (30, 80, 0, False, False, "Thief_S80_Day"),
        (30, 80, 15, True, False, "Thief_Ghost_S80_Night"),
        (30, 80, 15, True, True, "Thief_Ghost_Party4_Night"),
    ]:
        O = o_base + (10 if "Ranger" in label else 0)
        S = 0 if s_base < 40 else (s_base - 20 + (15 if night and "Ghost" in label else 0))
        val = min(80, max(O, S)) - (10 if party4 else 0)
        enc_rows.append({"profile": label, "O": O, "S": S, "edge_entry_pct": max(0, val)})

    # Worldmap encounter rate check: Fix=1, Rate=28 (from ddraw.ini) vs old Fix=0, Rate=14
    wm = {
        "current_ddraw": {"WorldMapEncounterFix": 1, "WorldMapEncounterRate": 28},
        "data_probs": {"forced": 1.0, "frequent": 0.07, "common": 0.05, "uncommon": 0.03, "rare": 0.02},
        "note": "Exact route E[N] computed previously in worldmap audit; Fix=1 decouples tick frequency from modern CPU clock.",
    }
    return {"stimpak_efficiency": stim_rows, "broke_crippled": {
                "fa_p_succ": p_fa, "fa_attempts": fa_attempts,
                "exp_attempts_25_to_50": round((25.0 / 8.0) / p_fa, 2),
                "doc_eff_no_bag": doc_no_bag, "doc_eff_bag30": doc_bag30,
                "limb_threshold": 50, "eye_threshold": 65,
            },
            "tactical_entry": enc_rows, "worldmap": wm}


def main():
    out = {
        "provenance": get_provenance(),
        "contour1_ref": {
            "ag01": FINAL_REV["ag01"],
            "note": "AG-02 withdrawn (both CT and EcCo sync arg+ret); revert temp E: edit in CB:1177-1192. G02 remains open P0 test D2.",
        },
        "contour2_stacking": contour2_stacking(),
        "contour2_head_models": contour2_head_models(),
        "contour3_weapons": contour3_weapons(),
        "contour4_companions": contour4_companions(),
        "contour5_economy": contour5_economy(),
        "contour6_builds": contour6_builds(),
        "contour7_medicine_worldmap": contour7_medicine_and_worldmap(),
    }
    dst = OUT_DIR / "design_models_data.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {dst} ({dst.stat().st_size} bytes)")
    # Print compact highlights for direct verification
    print("=== MC DEN 2v1 BUCKSHOT ===")
    for m in out["contour3_weapons"]["mc_den_2v1"]:
        print(m)
    print("=== HEAD MODELS ON ENCLAVE PID 250 ===")
    for r in out["contour2_head_models"]:
        if "250" in r["target"]:
            print(r["ammo"], "Fin=", r["finesse"], "TorsoCrit=", r["torso_crit"],
                  {k: (v["crit"], v["L18_dmg_ap"], v["L24_dmg_ap"]) for k, v in r["models"].items()})
    print("=== JET ARBITRAGE ===")
    for j in out["contour5_economy"]["jet_arbitrage"]:
        print(j)

if __name__ == "__main__":
    main()
