#!/usr/bin/env python3
"""
Stage 1 Quantitative Simulation Engine (v2 — verified PRO enums) — Contours 2, 3, and 4.
Strict read-only against RC195 snapshot & Target B VFS. Reproducible seeds from 00_SCENARIOS_v1_1.json.
Writes machine-readable JSON results to ANTIGRAVITY/sim_combat_results.json.
"""
import json
import math
import pathlib
import random

BRIDGE = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026")
OUT_DIR = BRIDGE / "ANTIGRAVITY"
SNAP = json.loads((BRIDGE / "00_LIVE_BALANCE_SNAPSHOT.json").read_text(encoding="utf-8"))
SCEN = json.loads((BRIDGE / "00_SCENARIOS_v1_1.json").read_text(encoding="utf-8"))
GROUND = json.loads((OUT_DIR / "vfs_grounding.json").read_text(encoding="utf-8"))
ENT = json.loads((OUT_DIR / "vfs_entities.json").read_text(encoding="utf-8"))
INAMES = {int(k): v for k, v in json.loads((OUT_DIR / "item_names.json").read_text(encoding="utf-8")).items()}

SEEDS = SCEN["seeds"]

# Index official RC195 items strictly from target_a_rc195_factory
ITEMS = {}
for k, v in SNAP["target_a_rc195_factory"]["items"].items():
    if isinstance(v, list):
        for it in v:
            it_copy = dict(it)
            it_copy["name"] = INAMES.get(int(it["pid"]), f"ITEM_{it['pid']}")
            ITEMS[int(it["pid"])] = it_copy

INI_ECCO_C = GROUND["ini_summary"]["ecco_combat.ini"]
AMMOCOST = {int(k): int(v) for k, v in INI_ECCO_C["AMMOCOST"].items()}
ECCO_PB_HERO = int(INI_ECCO_C["TOHIT"]["melee_range_mod"])     # -30
ECCO_PB_NPC = int(INI_ECCO_C["TOHIT"]["melee_range_mod_npc"])  # -20
ECCO_PB_ANIMS = [int(x, 0) for x in INI_ECCO_C["TOHIT"]["melee_range_anim_codes"].split(",")]  # [7,8,9,10,13]
ECCO_PB_EXCL = [int(x) for x in INI_ECCO_C["TOHIT"]["melee_range_exclude_pids"].split(",")]    # [385,11,400]

# Exact FO2 attack modes in PRO flags_ext:
# 0=none, 1=punch, 2=kick, 3=swing, 4=thrust, 5=throw, 6=single, 7=burst, 8=flame
# Exact FO2 weapon anim codes in PRO:
# 5=pistol, 6=smg, 7=rifle, 8=big_gun, 9=minigun, 10=rocket, 13=rifle2
# Exact FO2 weapon perks in PRO:
# 58=long_range, 59=accurate, 60=penetrate, 61=knockback, 64=scope_range, 65=fast_reload

BODY_MOD_RANGED = {
    "TORSO": 0, "UNCALLED": 0,
    "HEAD": -40, "LEFT_ARM": -30, "RIGHT_ARM": -30,
    "LEFT_LEG": -20, "RIGHT_LEG": -20, "GROIN": -30, "EYES": -60,
}


def get_mode_slot(w, want_burst=False):
    """Returns (attack_mode, ap_cost, range_max, is_burst_mode) using real PRO mode1/mode2."""
    if w is None:
        return (1, 3, 1, False)
    m1, m2 = w["attack_mode1"], w["attack_mode2"]
    if want_burst:
        if m2 == 7:
            return (7, w["ap2"], w["range2"], True)
        if m1 == 7:
            return (7, w["ap1"], w["range1"], True)
        if m1 == 8:  # flame
            return (8, w["ap1"], w["range1"], True)
    return (m1, w["ap1"], w["range1"], m1 in (7, 8))


def cb_class(w, attack_mode):
    """Exact reproduction of gl_combat_ballistics.ssl:cb_class (lines 228-255)."""
    if w is None:
        return 1  # CB_C_MELEE
    pid = w["pid"]
    if attack_mode < 1 or attack_mode > 6:  # none, burst(7), flame(8)
        return 0
    dt = w["dmg_type"]
    if dt in (2, 6, 5):  # fire, explosion, emp
        return 0
    if attack_mode == 5:  # THROW
        if dt != 0 or pid in (79, 205, 365, 583):
            return 0
        return 7  # CB_C_THROW
    if attack_mode < 5:  # punch/kick/swing/thrust
        return 1  # CB_C_MELEE
    if pid in (498, 531):
        return 0
    if w["caliber"] == 11:
        return 3  # CB_C_12GA
    fext = int(w["flags_ext"], 16) if isinstance(w["flags_ext"], str) else int(w["flags_ext"])
    # WEAPON_BIGGUN = 0x00000100? Wait: check anim_code 8/9/10 or pid==350
    # In FO2 define.h: WEAPON_BIGGUN = 0x00000100, WEAPON_2HAND = 0x00000200, WEAPON_ENERGY = 0x00000400
    if pid == 350 or (fext & 0x00000100):
        return 6  # CB_C_HEAVY
    if pid in (143, 287) and w["perk"] == 64:
        return 5  # CB_C_SCOPE
    anim = w["anim_code"]
    twoh = bool(w["two_handed"])
    if anim in (5, 6) and not twoh:  # PISTOL / 1H SMG
        return 2  # CB_C_SHORT
    if anim in (7, 13, 8, 9, 10) or (anim == 6 and twoh):
        return 4  # CB_C_LONG
    if pid in (574, 576):
        return 1
    return 0


def cb_eye_limit(cls, d):
    if d > 3:
        return 0
    if cls == 1:
        return 72 if d == 1 else (55 if d == 2 else 0)
    if cls == 2:
        return 52 - (d - 1) * 12
    if cls == 3 and d <= 2:
        return 52 - (d - 1) * 12
    if cls == 4 and d == 1:
        return 52
    return 0


def cv2_chance(B, C, zone):
    if C <= 0 or B <= 0:
        return B
    P = (2 * C + 1) // 3 if zone in ("TORSO", "UNCALLED") else C
    if B <= 15:
        return B
    P = min(P, B // 3, B - 15)
    return max(0, B - P)


def f193_cqb_hit(B, cqb_cls, d, actor_role="player"):
    if cqb_cls <= 0 or d > 2 or B <= 0:
        return B
    table = {
        ("player", 1, 1): 16, ("player", 1, 2): 4,
        ("player", 2, 1): 30, ("player", 2, 2): 14,
        ("npc", 1, 1): 11, ("npc", 1, 2): 3,
        ("npc", 2, 1): 20, ("npc", 2, 2): 9,
        ("party", 1, 1): 8, ("party", 1, 2): 2,
        ("party", 2, 1): 15, ("party", 2, 2): 7,
    }
    pen = table.get((actor_role, cqb_cls, d), 0)
    if pen <= 0 or B <= 15:
        return B
    return max(15, B - pen)


def calc_tohit_trace(
    skill, pe, ag_a, ag_t, target_ac, ammo_ac_mod, dist, w,
    attack_mode=6, zone="UNCALLED", night_pen=0, cover_pen=0,
    crippled_arms=0, actor_role="player", target_organic=True, ch_aura_delta=0
):
    ranged_mode = (w is not None and attack_mode >= 5)
    if not ranged_mode:
        dist_mod = 0
    else:
        wp = w["perk"]
        if wp == 64:  # Scope
            bonus = (pe - 2) * 20 - (8 - dist) * 8 if dist < 8 else (pe - 2) * 20
        elif wp == 58:  # Long Range
            bonus = (pe - 2) * 16
        else:
            bonus = (pe - 2) * 8
        dist_mod = min(0, bonus - 4 * dist)
        if wp == 59:  # Accurate (+20%)
            dist_mod += 20

    eff_ac = max(0, target_ac + ammo_ac_mod)
    body_mod = BODY_MOD_RANGED[zone] if ranged_mode else BODY_MOD_RANGED[zone] // 2
    raw_vanilla = skill + dist_mod - eff_ac - night_pen + body_mod

    near_mod = 0
    if w is not None and dist <= 1:
        if w["anim_code"] in ECCO_PB_ANIMS and w["pid"] not in ECCO_PB_EXCL:
            near_mod = ECCO_PB_HERO if actor_role == "player" else ECCO_PB_NPC

    capped_after_ecco = max(-100, min(95, raw_vanilla + near_mod)) if near_mod else min(95, raw_vanilla)

    cb_bailout = False
    raw_for_cb = raw_vanilla
    capped_for_cb = capped_after_ecco
    if actor_role == "party" and ch_aura_delta != 0 and capped_for_cb > 0:
        base_c = capped_for_cb if (capped_for_cb < 95 and raw_for_cb != capped_for_cb) else raw_for_cb
        upd_raw = base_c + ch_aura_delta
        min_cap = 5 if upd_raw >= 5 else min(capped_for_cb, 5)
        new_h = max(min_cap, min(95, upd_raw))
        capped_for_cb = new_h
        raw_for_cb = upd_raw
        expect = max(-100, min(95, raw_for_cb + near_mod)) if near_mod else min(raw_for_cb, 95)
        if capped_for_cb != expect:
            cb_bailout = True

    if cb_bailout:
        return {
            "raw_vanilla": raw_vanilla, "dist_mod": dist_mod, "eff_ac": eff_ac,
            "body_mod": body_mod, "near_mod": near_mod, "arm_mod": 0,
            "aim_delta": 0, "cap": 95, "final": max(0, min(95, capped_for_cb)),
            "cb_bailout_ch_aura": True,
        }

    cls = cb_class(w, attack_mode)
    cqb_cls = 0
    if dist <= 2 and w is not None and attack_mode == 6:
        if cls in (4, 5):
            cqb_cls = 1
        elif cls == 6:
            cqb_cls = 2

    arm_mod = 0
    cap = 95
    if crippled_arms > 0 and cls != 0:
        arm_mod = 20
        cap = 75

    uncapped = raw_for_cb + near_mod - arm_mod
    active_aim = False
    aim_delta = 0

    if actor_role != "player" and zone == "EYES" and cls != 0:
        cap = min(cap, cb_eye_limit(cls, dist))
        active_aim = True

    if actor_role == "player" and target_organic and zone not in ("TORSO", "UNCALLED") and cls != 0:
        active_aim = True
        sk_term = max(-2, min(4, int((skill - 100) / 25)))
        ag_term = max(-4, min(4, ag_a - ag_t))
        pe_term = max(-2, min(4, pe - 6))
        aa = sk_term + ag_term + pe_term
        k_dist, slope = 16, 1
        if cls == 1: k_dist, slope = 2, 0
        elif cls == 2: k_dist, slope = 8, 2
        elif cls == 3: k_dist, slope = 6, 3
        elif cls == 5: k_dist, slope = 22, 1
        elif cls == 6: k_dist, slope = 18, 1
        elif cls == 7: k_dist, slope = 7, 3
        e = max(0, slope * (dist - k_dist))
        j = e // 2
        if zone == "HEAD":
            aim_delta = aa - e
            k_cap = max(32, min(95, (88 if cls == 5 else (82 if cls == 6 else 84)) - j))
        elif zone in ("LEFT_ARM", "RIGHT_ARM"):
            aim_delta = 6 + aa - e
            k_cap = max(40, min(95, 88 - j))
        elif zone in ("LEFT_LEG", "RIGHT_LEG"):
            aim_delta = 8 + aa - e
            k_cap = max(48, min(95, 92 - j))
        elif zone == "GROIN":
            aim_delta = 4 + aa - 2 * e
            k_cap = max(18, min(95, 76 - e))
        else:
            aim_delta = aa - 4 * (dist - 1)
            k_cap = cb_eye_limit(cls, dist)
        max_delta = -body_mod - 2
        if aim_delta > max_delta:
            aim_delta = max_delta
        uncapped += aim_delta
        cap = min(cap, k_cap)

    B = capped_for_cb
    if active_aim or arm_mod:
        B = max(0, min(95, min(uncapped, cap)))

    if cqb_cls > 0 and dist <= 2:
        raw193 = min(uncapped - near_mod, cap)
        B = f193_cqb_hit(max(0, min(95, raw193)), cqb_cls, dist, actor_role)
    elif cls == 0 and dist <= 2 and near_mod != 0:
        B = max(0, min(95, capped_for_cb))

    final = cv2_chance(B, cover_pen if dist >= 3 else 0, zone)
    return {
        "raw_vanilla": raw_vanilla, "dist_mod": dist_mod, "eff_ac": eff_ac,
        "body_mod": body_mod, "near_mod": near_mod, "arm_mod": arm_mod,
        "aim_delta": aim_delta, "cap": cap, "pre_cover_B": B,
        "cover_pen": cover_pen if dist >= 3 else 0,
        "final": final, "cls": cls, "cb_bailout_ch_aura": False,
    }


def ecco_damage_one_hit(
    rng, dmg_min, dmg_max, ammo, target_dt, target_dr,
    dmg_mult_crit=1.0, armor_bypass=False, bonus_dmg=0,
    is_melee_swing_thrust=False, weapon_perk=-1
):
    raw = rng.randint(dmg_min, dmg_max) + bonus_dmg
    am_mult = ammo["dmg_mult"] if ammo else 1
    am_div = max(1, ammo["dmg_div"]) if ammo else 1
    am_dr = ammo["dr_mod"] if ammo else 0

    eff_dt = target_dt
    eff_dr = target_dr
    if weapon_perk == 60:  # Penetrate
        eff_dt = eff_dt // 5
        eff_dr = max(0, eff_dr - 20)
    if is_melee_swing_thrust:
        eff_dr = max(0, eff_dr - 20)

    if armor_bypass:
        eff_dt = eff_dt // 5
        eff_dr = eff_dr // 5
    else:
        if am_dr < 0:
            eff_dt = max(0, int(eff_dt * max(0.0, 1.0 + am_dr / 100.0 * 1.3)))
            eff_dr = max(0, min(90, eff_dr + am_dr))
        elif am_dr > 0:
            eff_dt = int(eff_dt + (eff_dt * am_dr / 100.0) * 0.5) if eff_dt > 0 else 0
            eff_dr = max(0, min(90, eff_dr + am_dr))

    scaled = (raw * dmg_mult_crit * am_mult) / am_div
    after_dt = max(0.0, scaled - eff_dt)
    return max(0, int(after_dt * (100 - eff_dr) / 100.0))


def shotgun_12ga_falloff_pct(ammo_pid, dist):
    if ammo_pid == 614:
        return 100 if dist <= 10 else (75 if dist <= 16 else (50 if dist <= 22 else 25))
    if ammo_pid == 641:
        return 100 if dist <= 5 else (50 if dist <= 10 else 15)
    return 100 if dist <= 4 else (75 if dist <= 8 else (45 if dist <= 12 else (20 if dist <= 16 else 10)))


def roll_crit_model_a(rng, zone, bc=0):
    r = rng.randint(1, 100) + bc
    sev = 0 if r <= 20 else (1 if r <= 45 else (2 if r <= 70 else (3 if r <= 90 else (4 if r <= 100 else 5))))
    if zone == "HEAD": return [3, 3, 4, 4, 5, 5][sev] / 2.0, False, sev >= 3, False, False
    if zone == "EYES": return [3, 4, 4, 5, 5, 5][sev] / 2.0, False, sev >= 4, sev >= 2, False
    if zone in ("LEFT_ARM", "RIGHT_ARM", "LEFT_LEG", "RIGHT_LEG"):
        return [3, 3, 3, 4, 4, 4][sev] / 2.0, False, False, sev >= 1, False
    if zone == "GROIN": return [3, 3, 4, 4, 4, 5][sev] / 2.0, False, sev >= 2, False, False
    return 1.5, False, False, False, False


def roll_crit_vanilla_human(rng, zone, bc=0):
    r = rng.randint(1, 100) + bc
    sev = 0 if r <= 20 else (1 if r <= 45 else (2 if r <= 70 else (3 if r <= 90 else (4 if r <= 100 else 5))))
    if zone in ("TORSO", "UNCALLED"):
        return [1.5, 1.5, 2.0, 2.0, 3.0, 3.0][sev], sev >= 1, False, False, sev == 5
    if zone == "HEAD":
        return [1.5, 2.0, 2.0, 2.5, 3.0, 3.0][sev], sev >= 2, sev >= 1, False, sev == 5
    if zone == "EYES":
        return [2.0, 2.0, 2.5, 3.0, 3.0, 4.0][sev], sev >= 1, sev >= 2, sev >= 1, sev == 5
    return 1.5, False, False, False, False


def wilson_ci(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return (round(max(0.0, center - half) * 100, 1), round(min(1.0, center + half) * 100, 1))


def run_m1_and_crit_inversion():
    w_ar, w_sn, w_p, w_bz = ITEMS[23], ITEMS[143], ITEMS[8], ITEMS[350]
    factors = {
        "night": {"night_pen": 20},
        "cover_med": {"cover_pen": 12},
        "arm": {"crippled_arms": 1},
        "head": {"zone": "HEAD"},
        "eyes": {"zone": "EYES"},
    }
    def ev(w, role="player", d=12, **kw):
        return calc_tohit_trace(120, 7, 8, 7, 15, 0, d, w, attack_mode=6, actor_role=role, **kw)

    ranged = {}
    for nm, w in [("AssaultRifle_23_d12", w_ar), ("SniperRifle_143_d12", w_sn), ("Pistol10mm_8_d12", w_p), ("Bozar_350_d12", w_bz)]:
        y00 = ev(w)["final"]
        singles = {fk: {"final": ev(w, **fkw)["final"], "delta": ev(w, **fkw)["final"] - y00, "cap": ev(w, **fkw)["cap"]} for fk, fkw in factors.items()}
        fkeys = ["night", "cover_med", "arm", "head"]
        pairs = {}
        for i in range(len(fkeys)):
            for j in range(i + 1, len(fkeys)):
                k1, k2 = fkeys[i], fkeys[j]
                kw = {**factors[k1], **factors[k2]}
                y11 = ev(w, **kw)["final"]
                pairs[f"{k1}+{k2}"] = {"final": y11, "interaction": y11 - singles[k1]["final"] - singles[k2]["final"] + y00}
        fs_p = ev(w, night_pen=20, cover_pen=12, crippled_arms=1, zone="HEAD")
        fs_n = ev(w, role="npc", night_pen=20, cover_pen=12, crippled_arms=1, zone="HEAD")
        ranged[nm] = {
            "base_Y00": y00, "cls": fs_p["cls"], "singles": singles, "pairs": pairs,
            "full_stack_player_head": fs_p["final"], "full_stack_npc_head": fs_n["final"],
            "counterplay_torso": ev(w, night_pen=20, cover_pen=12, crippled_arms=1, zone="TORSO")["final"],
            "counterplay_flank_torso": ev(w, night_pen=20, cover_pen=0, crippled_arms=1, zone="TORSO")["final"],
        }

    cqb = {}
    for nm, w in [("AssaultRifle_23", w_ar), ("SniperRifle_143", w_sn), ("Bozar_350", w_bz), ("Pistol10mm_8", w_p)]:
        cqb[nm] = {}
        for d in (1, 2):
            tp = calc_tohit_trace(100, 7, 8, 7, 15, 0, d, w, attack_mode=6, actor_role="player")
            tn = calc_tohit_trace(100, 7, 8, 7, 15, 0, d, w, attack_mode=6, actor_role="npc")
            tpa = calc_tohit_trace(100, 7, 8, 7, 15, 0, d, w, attack_mode=6, actor_role="party")
            tpc = calc_tohit_trace(100, 7, 8, 7, 15, 0, d, w, attack_mode=6, actor_role="party", ch_aura_delta=6)
            cqb[nm][f"d{d}"] = {
                "cls": tp["cls"], "raw": tp["raw_vanilla"], "near_mod": tp["near_mod"],
                "player": tp["final"], "npc": tn["final"],
                "party_CH5": tpa["final"], "party_CH8": tpc["final"], "bailout_CH8": tpc["cb_bailout_ch_aura"],
            }

    # Model A vs Uncalled Torso Critical Inversion (Sniper Rifle 143 + 7.62mm FMJ 363 AND Gauss Rifle 392 + 2mm EC 358)
    rng = random.Random(SEEDS[0])
    N_C = 5000
    crit_inv = {}
    for wlabel, wpid, apid in [("Sniper143_762FMJ", 143, 363), ("Gauss392_2mmEC", 392, 358), ("Pistol241_223FMJ", 241, 34)]:
        w, am = ITEMS[wpid], ITEMS[apid]
        for tname, dt, dr in [("Slaver_DT2_DR25", 2, 25), ("EnclaveAPA_DT15_DR55", 15, 55)]:
            for bc in (0, 20):
                tv, hm, hv = [], [], []
                tik = 0
                for _ in range(N_C):
                    m, bp, _, _, ik = roll_crit_vanilla_human(rng, "TORSO", bc)
                    tv.append(ecco_damage_one_hit(rng, w["dmg_min"], w["dmg_max"], am, dt, dr, m, bp, 0, False, w["perk"]))
                    tik += int(ik)
                    m, bp, _, _, _ = roll_crit_model_a(rng, "HEAD", bc)
                    hm.append(ecco_damage_one_hit(rng, w["dmg_min"], w["dmg_max"], am, dt, dr, m, bp, 0, False, w["perk"]))
                    m, bp, _, _, _ = roll_crit_vanilla_human(rng, "HEAD", bc)
                    hv.append(ecco_damage_one_hit(rng, w["dmg_min"], w["dmg_max"], am, dt, dr, m, bp, 0, False, w["perk"]))
                crit_inv[f"{wlabel}_{tname}_BC{bc}"] = {
                    "torso_live_dmg": round(sum(tv) / N_C, 1),
                    "torso_live_ik_pct": round(tik / N_C * 100, 1),
                    "head_modelA_live_dmg": round(sum(hm) / N_C, 1),
                    "head_vanilla_dmg": round(sum(hv) / N_C, 1),
                    "ratio_headA_to_torso": round(sum(hm) / max(1, sum(tv)), 2),
                }
    return {"ranged": ranged, "cqb": cqb, "crit_inversion": crit_inv}


def sim_duel_mc(wpid, apid, want_burst, zone, pcfg, ecfg, dist, n_trials=2000, seed=19501):
    rng = random.Random(seed)
    w = ITEMS[wpid] if wpid else None
    am = ITEMS[apid] if apid else None
    atk_mode, ap_base, w_range, is_burst = get_mode_slot(w, want_burst)
    is_melee = (w is None or atk_mode in (1, 2, 3, 4))
    is_throw = (w is not None and atk_mode == 5)
    is_swing = (atk_mode in (3, 4))
    ammo_per_shot = AMMOCOST.get(wpid, 1) if (w and w["mag_size"] > 0 and not is_melee and not is_throw) else (1 if (w and w["mag_size"] > 0) else 0)
    # Note: Power Fist (235) and Mega Power Fist (407) use SEC cells (mag_size=20) even though attack_mode=1!
    uses_ammo = (w is not None and w["mag_size"] > 0 and am is not None)

    if zone not in ("UNCALLED", "TORSO") and not is_burst:
        ap_base += 1
    if pcfg.get("bonus_rof") and not is_melee and not is_throw:
        ap_base = max(1, ap_base - 1)
    if pcfg.get("bonus_hth") and is_melee:
        ap_base = max(1, ap_base - 1)

    w_perk = w["perk"] if w else -1
    reload_ap = 1 if w_perk == 65 else 3
    mag_sz = w["mag_size"] if uses_ammo else 999
    burst_rounds = w["burst_rounds"] if is_burst else 1
    dmg_min = w["dmg_min"] if w else 1
    dmg_max = w["dmg_max"] if w else 2
    dmg_type = w["dmg_type"] if w else 0

    # Target DT/DR by damage type
    if dmg_type == 1: en_dt, en_dr = ecfg.get("DT_L", ecfg["DT"]), ecfg.get("DR_L", ecfg["DR"])
    elif dmg_type == 3: en_dt, en_dr = ecfg.get("DT_P", ecfg["DT"]), ecfg.get("DR_P", ecfg["DR"])
    elif dmg_type == 6: en_dt, en_dr = ecfg.get("DT_E", ecfg["DT"]), ecfg.get("DR_E", ecfg["DR"])
    else: en_dt, en_dr = ecfg["DT"], ecfg["DR"]

    melee_dmg = max(1, 2 * (pcfg["ST"] - 5))
    bonus_dmg = melee_dmg if is_melee else (int(melee_dmg * 0.7) if (is_throw and wpid not in (25, 26)) else 0)

    crit_base = pcfg["LK"] + (10 if pcfg.get("finesse") else 0) + (10 if pcfg.get("more_crits") else 0)
    if is_throw and wpid not in (365, 583, 25, 26):
        crit_base += 15 + 2 * pcfg["LK"]
    if zone == "HEAD": crit_base += 40
    elif zone == "EYES": crit_base += 60
    elif zone in ("LEFT_ARM", "RIGHT_ARM", "GROIN"): crit_base += 30
    elif zone in ("LEFT_LEG", "RIGHT_LEG"): crit_base += 20

    has_sniper = pcfg.get("sniper_perk", False) and not is_melee and not is_throw
    has_slayer = pcfg.get("slayer_perk", False) and is_melee
    bc = 20 if pcfg.get("better_crits") else 0

    eff_dist = 1 if is_melee else dist
    tr = calc_tohit_trace(
        pcfg["skill"], pcfg["PE"], pcfg["AG"], ecfg["AG"], ecfg["AC"],
        (am["ac_mod"] if am else 0), eff_dist, w, attack_mode=atk_mode,
        zone=zone, actor_role="player", target_organic=ecfg.get("organic", True)
    )
    tohit = 0 if (not is_melee and eff_dist > w_range) else tr["final"]
    ammo_unit_cost = (am["cost"] / max(1, am["pack_size"])) if am else (w["cost"] if (is_throw and wpid in (25, 26)) else 0.0)

    win1 = win2 = win3 = unfinished = 0
    turns_list, ammo_list, inc_list = [], [], []
    max_ap = pcfg["AP"]

    for _ in range(n_trials):
        hp = ecfg["HP"]
        cur_d = dist
        mag = mag_sz
        reserve = mag_sz if uses_ammo else 999
        spent = 0
        inc = 0
        carry = 0
        ko_t = 0
        won = None

        for turn in range(1, 13):
            ap = max_ap + carry
            carry = 0
            if is_melee and cur_d > w_range:
                step = min(cur_d - w_range, ap)
                cur_d -= step
                ap -= step

            while ap >= ap_base and hp > 0 and (cur_d <= w_range or is_melee):
                if is_melee and cur_d > w_range:
                    break
                need = burst_rounds if is_burst else (ammo_per_shot if uses_ammo else 0)
                if uses_ammo:
                    if mag < need:
                        if reserve <= 0 or ap < reload_ap:
                            break
                        ap -= reload_ap
                        ld = min(mag_sz - mag, reserve)
                        mag += ld
                        reserve -= ld
                        if ap < ap_base:
                            break
                ap -= ap_base
                if uses_ammo:
                    shot_n = min(mag, need)
                    mag -= shot_n
                    spent += shot_n
                elif is_throw and wpid in (25, 26):
                    shot_n = 1
                    spent += 1
                else:
                    shot_n = 1

                if is_burst:
                    hits = sum(1 for _ in range(shot_n) if rng.randint(1, 100) <= max(5, tohit - 5))
                    if hits > 0:
                        is_crit = (rng.randint(1, 100) <= min(95, crit_base))
                        ch = max(1, hits // 2) if is_crit else 0
                        nh = hits - ch
                        td = sum(ecco_damage_one_hit(rng, dmg_min, dmg_max, am, en_dt, en_dr, 1.0, False, 0, False, w_perk) for _ in range(nh))
                        if ch > 0:
                            cm, bp, _, _, ik = roll_crit_vanilla_human(rng, "TORSO", bc)
                            td += sum(ecco_damage_one_hit(rng, dmg_min, dmg_max, am, en_dt, en_dr, cm, bp, 0, False, w_perk) for _ in range(ch))
                            if ik: td = max(td, hp)
                        if w and w["caliber"] == 11:
                            pct = shotgun_12ga_falloff_pct(apid, cur_d)
                            if pct < 100 and td > 0: td = max(1, (td * pct + 50) // 100)
                        hp -= td
                else:
                    if rng.randint(1, 100) <= tohit:
                        c_ok = has_slayer or (has_sniper and rng.randint(1, 10) <= pcfg["LK"]) or (rng.randint(1, 100) <= min(95, crit_base))
                        if c_ok and not (is_throw and wpid in (25, 26)):
                            if ecfg.get("organic", True) and zone not in ("TORSO", "UNCALLED"):
                                cm, bp, ko, _, ik = roll_crit_model_a(rng, zone, bc)
                                bypass_sg = True
                            else:
                                cm, bp, ko, _, ik = roll_crit_vanilla_human(rng, zone, bc)
                                bypass_sg = False
                            d = ecco_damage_one_hit(rng, dmg_min, dmg_max, am, en_dt, en_dr, cm, bp, bonus_dmg, is_swing, w_perk)
                            if ik: d = max(d, hp)
                            if ko: ko_t = max(ko_t, 2)
                            if w and w["caliber"] == 11 and not bypass_sg:
                                pct = shotgun_12ga_falloff_pct(apid, cur_d)
                                if pct < 100 and d > 0: d = max(1, (d * pct + 50) // 100)
                            hp -= d
                        else:
                            d = ecco_damage_one_hit(rng, dmg_min, dmg_max, am, en_dt, en_dr, 1.0, False, bonus_dmg, is_swing, w_perk)
                            if ecfg.get("organic", True) and d > 0 and (not w or w["caliber"] != 11):
                                if zone == "HEAD": d += min(12, (d * 30 + 50) // 100)
                                elif zone == "EYES" and cur_d == 1: d += min(15, (d * 45 + 50) // 100)
                            if w and w["caliber"] == 11:
                                pct = shotgun_12ga_falloff_pct(apid, cur_d)
                                if pct < 100 and d > 0: d = max(1, (d * pct + 50) // 100)
                            hp -= d
            carry = min(2, ap)
            if hp <= 0:
                won = turn
                break
            if ko_t > 0:
                ko_t -= 1
            elif rng.random() < ecfg["retal_hit"]:
                inc += ecfg["retal_dmg"]
            if uses_ammo and mag == 0 and reserve == 0:
                break

        if won is None:
            unfinished += 1
            turns_list.append(13)
        else:
            turns_list.append(won)
            if won <= 1: win1 += 1
            if won <= 2: win2 += 1
            if won <= 3: win3 += 1
        ammo_list.append(spent)
        inc_list.append(inc)

    turns_list.sort()
    avg_a = sum(ammo_list) / n_trials
    return {
        "weapon": w["name"] if w else "Unarmed",
        "ammo": am["name"] if am else "-",
        "tohit": tohit, "ap_cost": ap_base, "mode": "burst" if is_burst else "single", "zone": zone,
        "w1": round(win1 / n_trials * 100, 1), "w2": round(win2 / n_trials * 100, 1),
        "w3": round(win3 / n_trials * 100, 1), "ci95_3t": wilson_ci(win3, n_trials),
        "med_t": turns_list[n_trials // 2], "p90_t": turns_list[int(n_trials * 0.90)],
        "unfin_pct": round(unfinished / n_trials * 100, 1),
        "avg_ammo": round(avg_a, 1), "avg_caps": round(avg_a * ammo_unit_cost, 1),
        "avg_inc_dmg": round(sum(inc_list) / n_trials, 1),
    }


def main():
    m1 = run_m1_and_crit_inversion()

    # Real VFS targets from inspect_vfs_entities.py:
    t_slaver = {"HP": 55, "AC": 23, "DT": 2, "DR": 25, "DT_L": 0, "DR_L": 20, "DT_P": 0, "DR_P": 10, "AG": 8, "organic": True, "retal_dmg": 10, "retal_hit": 0.50}
    t_mutant = {"HP": 100, "AC": 28, "DT": 5, "DR": 40, "DT_L": 4, "DR_L": 40, "DT_P": 4, "DR_P": 50, "AG": 8, "organic": False, "retal_dmg": 18, "retal_hit": 0.55}
    t_enclave = {"HP": 150, "AC": 38, "DT": 15, "DR": 55, "DT_L": 16, "DR_L": 70, "DT_P": 15, "DR_P": 60, "DT_E": 20, "DR_E": 65, "AG": 8, "organic": True, "retal_dmg": 28, "retal_hit": 0.65}

    p_s1 = {"ST": 6, "PE": 7, "AG": 8, "LK": 6, "AP": 9, "skill": 90}
    p_s2 = {"ST": 6, "PE": 8, "AG": 9, "LK": 7, "AP": 9, "skill": 125, "better_crits": True}
    p_s3 = {"ST": 8, "PE": 8, "AG": 10, "LK": 8, "AP": 10, "skill": 165, "bonus_rof": True, "bonus_hth": True, "better_crits": True}
    p_s3_sn = {"ST": 6, "PE": 9, "AG": 10, "LK": 9, "AP": 10, "skill": 180, "bonus_rof": True, "better_crits": True, "sniper_perk": True}
    p_s3_sn_ng = {"ST": 5, "PE": 8, "AG": 9, "LK": 8, "AP": 9, "skill": 180, "bonus_rof": True, "better_crits": True, "sniper_perk": True}  # Non-Gifted control!
    p_s3_ml = {"ST": 10, "PE": 5, "AG": 10, "LK": 6, "AP": 10, "skill": 175, "bonus_hth": True, "better_crits": True, "slayer_perk": True}

    tests = [
        # S1 Early (dist=8)
        ("S1_10mmPistol_JHP", 8, 29, False, "UNCALLED", p_s1, t_slaver, 8),
        ("S1_10mmPistol_AP", 8, 30, False, "UNCALLED", p_s1, t_slaver, 8),
        ("S1_HuntingRifle_223", 10, 34, False, "UNCALLED", p_s1, t_slaver, 8),
        ("S1_Shotgun_Buck_d4", 94, 95, False, "UNCALLED", p_s1, t_slaver, 4),
        ("S1_Shotgun_Buck_d10", 94, 95, False, "UNCALLED", p_s1, t_slaver, 10),
        ("S1_Melee_SharpSpear", 280, None, False, "UNCALLED", p_s1, t_slaver, 8),
        ("S1_Unarmed_SpikedKnuck", 234, None, False, "UNCALLED", p_s1, t_slaver, 8),
        ("S1_Throw_Knife", 45, None, False, "UNCALLED", p_s1, t_slaver, 8),

        # S2 Mid (dist=10)
        ("S2_AssaultRifle_Single", 23, 35, False, "UNCALLED", p_s2, t_mutant, 10),
        ("S2_AssaultRifle_Burst", 23, 35, True, "UNCALLED", p_s2, t_mutant, 10),
        ("S2_CombatSG_Buck_d6", 242, 95, False, "UNCALLED", p_s2, t_mutant, 6),
        ("S2_CombatSG_Slug_d10", 242, 614, False, "UNCALLED", p_s2, t_mutant, 10),
        ("S2_223Pistol_Head", 241, 34, False, "HEAD", p_s2, t_mutant, 10),
        ("S2_LaserRifle_MFC", 118, 39, False, "UNCALLED", p_s2, t_mutant, 10),
        ("S2_Minigun_5mmJHP", 12, 35, True, "UNCALLED", p_s2, t_mutant, 10),
        ("S2_Minigun_5mmAP", 12, 36, True, "UNCALLED", p_s2, t_mutant, 10),
        ("S2_SuperSledge", 115, None, False, "UNCALLED", p_s2, t_mutant, 10),
        ("S2_PowerFist", 235, 38, False, "UNCALLED", p_s2, t_mutant, 10),

        # S3 Late vs Enclave Patrol APA (DT 15/DR 55 N, DT 15/DR 60 P, 150 HP, AC 38, dist=12)
        ("S3_GaussRifle_Torso", 392, 358, False, "UNCALLED", p_s3_sn, t_enclave, 12),
        ("S3_GaussRifle_Head_ModA", 392, 358, False, "HEAD", p_s3_sn, t_enclave, 12),
        ("S3_GaussRifle_Eyes_CAP0", 392, 358, False, "EYES", p_s3_sn, t_enclave, 12),
        ("S3_GaussRifle_NonGifted", 392, 358, False, "UNCALLED", p_s3_sn_ng, t_enclave, 12),
        ("S3_Sniper143_762FMJ_T", 143, 363, False, "UNCALLED", p_s3_sn, t_enclave, 12),
        ("S3_Sniper143_762AP_T", 143, 642, False, "UNCALLED", p_s3_sn, t_enclave, 12),
        ("S3_Sniper143_762FMJ_Head", 143, 363, False, "HEAD", p_s3_sn, t_enclave, 12),
        ("S3_Bozar350_50BMG_T", 350, 610, False, "UNCALLED", p_s3_sn, t_enclave, 12),
        ("S3_Bozar350_50BMG_Head", 350, 610, False, "HEAD", p_s3_sn, t_enclave, 12),
        ("S3_CAWS_Slug_d10", 268, 614, False, "UNCALLED", p_s3, t_enclave, 10),
        ("S3_AvengerMinigun_5mmAP", 389, 36, True, "UNCALLED", p_s3, t_enclave, 12),
        ("S3_LSW355_223AP_Burst", 355, 615, True, "UNCALLED", p_s3, t_enclave, 12),
        ("S3_TurboPlasma_Torso", 233, 39, False, "UNCALLED", p_s3, t_enclave, 12),
        ("S3_PulseRifle397_Torso", 397, 39, False, "UNCALLED", p_s3, t_enclave, 12),
        ("S3_SuperSledge_Slayer", 115, None, False, "UNCALLED", p_s3_ml, t_enclave, 12),
        ("S3_MegaPowerFist_Slayer", 407, 38, False, "UNCALLED", p_s3_ml, t_enclave, 12),
        ("S3_PlasmaGrenade", 26, None, False, "UNCALLED", p_s3, t_enclave, 10),
    ]

    duels = {}
    for i, (lbl, wpid, apid, wb, zn, pc, ec, d) in enumerate(tests):
        duels[lbl] = sim_duel_mc(wpid, apid, wb, zn, pc, ec, d, n_trials=2000, seed=SEEDS[i % len(SEEDS)])

    # M2 Shotguns 14 distances
    dists14 = [1, 4, 5, 6, 8, 9, 10, 11, 12, 13, 16, 17, 22, 23]
    rng = random.Random(SEEDS[0])
    w_csg = ITEMS[242]  # Combat Shotgun 14-26
    m2 = {}
    for apid, anm in [(95, "Buckshot_95"), (614, "Slug_614"), (641, "DragonsBreath_641")]:
        am = ITEMS[apid]
        rows = []
        for d in dists14:
            pct = shotgun_12ga_falloff_pct(apid, d)
            dl = [ecco_damage_one_hit(rng, w_csg["dmg_min"], w_csg["dmg_max"], am, 2, 25) for _ in range(500)]
            dc = [ecco_damage_one_hit(rng, w_csg["dmg_min"], w_csg["dmg_max"], am, 5, 40) for _ in range(500)]
            if pct < 100:
                dl = [max(1, (x * pct + 50) // 100) if x > 0 else 0 for x in dl]
                dc = [max(1, (x * pct + 50) // 100) if x > 0 else 0 for x in dc]
            rows.append({"d": d, "pct": pct, "avg_leather": round(sum(dl)/500, 1), "avg_combat": round(sum(dc)/500, 1)})
        m2[anm] = rows

    # Save
    out = {"contour2_m1": m1, "contour3_m2_shotguns": m2, "contour3_duels": duels}
    (OUT_DIR / "sim_combat_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== CONTOUR 2: M1 PENALTY STACKING (d=12, Skill 120, PE 7, AC 15) ===")
    for nm, v in m1["ranged"].items():
        print(f"  {nm:20s} cls={v['cls']} Base={v['base_Y00']}% | Night={v['singles']['night']['final']}% Cover={v['singles']['cover_med']['final']}% Arm={v['singles']['arm']['final']}% Head={v['singles']['head']['final']}% Eyes={v['singles']['eyes']['final']}% (cap={v['singles']['eyes']['cap']}%) | FullStack P/N={v['full_stack_player_head']}%/{v['full_stack_npc_head']}% | CP(T/FT)={v['counterplay_torso']}%/{v['counterplay_flank_torso']}%")

    print("\n=== CONTOUR 2: CQB d=1 & CH AURA BAILOUT ===")
    for nm, v in m1["cqb"].items():
        d1 = v["d1"]
        print(f"  {nm:16s} d=1 cls={d1['cls']} raw={d1['raw']} near={d1['near_mod']:+3d} | Player={d1['player']}% NPC={d1['npc']}% Party(CH5/CH8)={d1['party_CH5']}%/{d1['party_CH8']}% BAILOUT={d1['bailout_CH8']}")

    print("\n=== CONTOUR 2/3: MODEL A vs UNCALLED TORSO CRITICAL INVERSION (N=5000) ===")
    for k, v in m1["crit_inversion"].items():
        print(f"  {k:40s}: Torso_LIVE={v['torso_live_dmg']:5.1f} (IK {v['torso_live_ik_pct']:4.1f}%) | Head_ModelA={v['head_modelA_live_dmg']:5.1f} | Head_Van={v['head_vanilla_dmg']:5.1f} | HeadA/Torso={v['ratio_headA_to_torso']:.2f}x")

    print("\n=== CONTOUR 3: ALL 6 BRANCHES MONTE CARLO DUELS (N=2000 each) ===")
    for lbl, r in duels.items():
        print(f"  {lbl:26s} | {r['weapon'][:18]:18s} {r['mode'][0].upper()}/{r['zone'][0]} ToHit={r['tohit']:2d}% AP={r['ap_cost']} | W1/2/3={r['w1']:5.1f}/{r['w2']:5.1f}/{r['w3']:5.1f}% CI3={r['ci95_3t']} | Med/P90={r['med_t']:2d}/{r['p90_t']:2d}t Unf={r['unfin_pct']:4.1f}% | Am={r['avg_ammo']:5.1f} ({r['avg_caps']:6.1f}c) | Inc={r['avg_inc_dmg']:5.1f}")


if __name__ == "__main__":
    main()
