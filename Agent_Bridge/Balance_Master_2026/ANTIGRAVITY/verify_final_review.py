#!/usr/bin/env python3
"""
Final independent verification script for ANTIGRAVITY/03_FINAL_REVIEW.md.
Verifies AG-01, AG-02/G02, and AG-03 (including GPT's alternative Model B hypothesis).
Uses exact formulas from:
  - tools/gl_rpg26.ssl:121-143
  - fo2_ecco/scripts_src/_pbs_main/gl_pbs_hitchance_mod.ssl:85-91
  - standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl:1177-1247, 1275-1351
  - standalone_mods/combat_ballistics/scripts/gl_pbs_critical_table.ssl:233-308, 348-444
  - QA3/phase3_combat/candidate/gl_pbs_damage_mod.ssl:317-395, 410-470
  - fallout2-ce/src/combat.cc:190-272 + sfall/Modules/Criticals.cpp:284
"""
import json
import math
import pathlib

OUT = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026\ANTIGRAVITY")
ENT = json.loads((OUT / "vfs_entities.json").read_text(encoding="utf-8"))
p250 = next(c for c in ENT["enemies"] if c["idx"] == 250)


def check_ag01():
    """Exact trace of HOOK_TOHIT for PID 23, d=1, R=85, EcCo NPC N=-20, CB PartyLongD1=8."""
    cases = []
    for label, R, ch, order, patched_rpg26 in [
        ("CH5_EcCo_first_orig", 85, 5, "ecco->rpg26->cb", False),
        ("CH8_EcCo_first_orig", 85, 8, "ecco->rpg26->cb", False),
        ("CH8_Aura_first_orig", 85, 8, "rpg26->ecco->cb", False),
        ("CH8_EcCo_first_patchedE", 85, 8, "ecco->rpg26->cb", True),
        ("CH8_Aura_first_patchedE", 85, 8, "rpg26->ecco->cb", True),
        ("CH2_EcCo_first_orig", 85, 2, "ecco->rpg26->cb", False),
        ("CH2_EcCo_first_patchedE", 85, 2, "ecco->rpg26->cb", True),
        ("CH8_R105_EcCo_first_orig", 105, 8, "ecco->rpg26->cb", False),
        ("CH8_R105_EcCo_first_patchedE", 105, 8, "ecco->rpg26->cb", True),
        ("CH2_R25_EcCo_first_patchedE", 25, 2, "ecco->rpg26->cb", True),
    ]:
        N = -20
        C = 8
        A = (ch - 5) * 2 if ch >= 6 else (-(3 - ch) * 3 if ch <= 2 else 0)
        arg0, arg7 = min(95, R), R

        def run_ecco(a0, a7):
            nh = max(-100, min(95, a7 + N))
            return nh, a7

        def run_rpg26(a0, a7):
            if A != 0 and a0 > 0:
                base_c = a0 if (a0 < 95 and a7 != a0) else a7
                if patched_rpg26:
                    upd_h = base_c + A
                    upd_r = a7 + A
                else:
                    upd_h = base_c + A
                    upd_r = base_c + A
                mc = 5 if upd_h >= 5 else min(a0, 5)
                if mc < 0:
                    mc = 0
                nh = max(mc, min(95, upd_h))
                return nh, upd_r
            return a0, a7

        if order == "ecco->rpg26->cb":
            arg0, arg7 = run_ecco(arg0, arg7)
            s1 = (arg0, arg7)
            arg0, arg7 = run_rpg26(arg0, arg7)
            s2 = (arg0, arg7)
        else:
            arg0, arg7 = run_rpg26(arg0, arg7)
            s1 = (arg0, arg7)
            arg0, arg7 = run_ecco(arg0, arg7)
            s2 = (arg0, arg7)

        expect = max(-100, min(95, arg7 + N))
        cb_pass = (arg0 == expect)
        if cb_pass:
            b = max(0, min(95, arg7))
            final = b if b <= 15 else max(15, b - C)
        else:
            final = arg0
        cases.append({
            "case": label, "R": R, "CH": ch, "A": A,
            "after_1": s1, "after_2": s2, "cb_expect": expect,
            "cb_pass": cb_pass, "final": final,
        })
    return cases


def check_ag03():
    """Exact comparison of Torso (CE combat.cc:220-226), Model A Head, Model B Head (bypass sev>=3), Vanilla Head."""
    en = p250["EN"]
    hp = p250["hp_calc"]
    dt, dr = p250["dt_n"], p250["dr_n"]

    def eff_dmg(raw, ammo_dr, md, half_mult, bypass, finesse=False):
        if bypass:
            dt_e = dt // 5
            dr_e = dr // 5
        else:
            dt_e = dt
            dr_e = dr + (30 if finesse else 0)
        if ammo_dr < 0:
            dt_e = max(0.0, dt_e + ammo_dr * 0.13)
        dr_e = max(0, min(100, dr_e + ammo_dr))
        after_dt = max(0.0, raw - dt_e)
        return after_dt * md * (1.0 - dr_e / 100.0) * (half_mult / 2.0)

    def fail_p(stat, mod=0):
        return max(0.0, min(1.0, (10 - (stat + mod)) / 10.0))

    # Weights on random(1,100) + better_crit
    wt_bc0 = [0.20, 0.25, 0.25, 0.20, 0.10, 0.00]
    wt_bc20 = [0.00, 0.25, 0.25, 0.20, 0.10, 0.20]

    # Exact tables: (half_mult, bypass, dam_dead, p_skip_turn(KO/LOSE_TURN), label)
    torso_ce = [
        (3, False, False, 0.0),
        (3, True,  False, 0.0),
        (4, True,  False, 0.0),   # KD
        (4, True,  False, 0.0),   # KD
        (6, True,  False, 1.0),   # KO
        (6, False, True,  0.0),   # DAM_DEAD (msg 5021, NO DAM_BYPASS!)
    ]
    torso_ag_stage1 = [
        (3, False, False, 0.0),
        (3, True,  False, 0.0),
        (4, True,  False, 0.0),
        (4, True,  False, 0.0),
        (6, True,  False, 1.0),
        (6, True,  True,  0.0),   # AG Stage 1 assumption: sev5 also had bypass
    ]
    head_modA = [
        (3, False, False, 0.0),
        (3, False, False, fail_p(en, 0)),
        (4, False, False, fail_p(en, 0)),
        (4, False, False, fail_p(en, -1)),
        (5, False, False, 1.0),
        (5, False, False, 1.0),
    ]
    head_modB = [
        (3, False, False, 0.0),
        (3, False, False, fail_p(en, 0)),
        (4, False, False, fail_p(en, 0)),
        (4, True,  False, fail_p(en, -1)),
        (5, True,  False, 1.0),
        (5, True,  False, 1.0),
    ]
    head_modC = [
        # Alternative comparison: bypass on sev >= 2 (matching vanilla HEAD:195-198 except no DAM_DEAD)
        (3, False, False, 0.0),
        (3, False, False, fail_p(en, 0)),
        (4, True,  False, fail_p(en, 0)),
        (4, True,  False, fail_p(en, -1)),
        (5, True,  False, 1.0),
        (5, True,  False, 1.0),
    ]
    head_van = [
        (4, False, False, 0.0),
        (4, True,  False, fail_p(en, 0)),
        (5, True,  False, fail_p(en, -3)),
        (5, True,  False, fail_p(en, -3)),
        (6, True,  False, 1.0),
        (6, False, True,  0.0),   # DAM_DEAD (msg 5007, NO DAM_BYPASS!)
    ]

    rows = []
    for aname, adr, md in [("363_762FMJ", -10, 1.0), ("642_762AP", -50, 0.8)]:
        for fin in (False, True):
            for bc_lbl, wt in [("BC0", wt_bc0), ("BC20", wt_bc20)]:
                r = {"ammo": aname, "finesse": fin, "bc": bc_lbl, "tables": {}}
                for tname, tbl in [
                    ("Torso_CE_noBP5", torso_ce),
                    ("Torso_AG1_withBP5", torso_ag_stage1),
                    ("Head_ModA_live", head_modA),
                    ("Head_ModB_sev3", head_modB),
                    ("Head_ModC_sev2", head_modC),
                    ("Head_Van_CE", head_van),
                ]:
                    dmgs = [eff_dmg(33, adr, md, tbl[s][0], tbl[s][1], fin) for s in range(6)]
                    exp_dmg_all = sum(wt[s] * dmgs[s] for s in range(6))
                    p_ik = sum(wt[s] for s in range(6) if tbl[s][2])
                    p_cc = sum(wt[s] * tbl[s][3] for s in range(6) if not tbl[s][2])
                    r["tables"][tname] = {
                        "exp_dmg": round(exp_dmg_all, 3),
                        "sev2_dmg": round(dmgs[2], 3),
                        "sev4_dmg": round(dmgs[4], 3),
                        "p_ik_pct": round(p_ik * 100, 1),
                        "p_cc_pct": round(p_cc * 100, 1),
                        "p_neut_crit_pct": round((p_ik + p_cc) * 100, 1),
                        "dmg_per_ap_6vs7": round(exp_dmg_all / (7 if tname.startswith("Head") else 6), 3),
                    }
                rows.append(r)

    # Full per-shot & per-turn threat neutralization for realistic A2 Sniper (10 AP and 12 AP, Skill 160, PE 9, AG 10, LK 9, BC+20)
    # Using real hit chances from combat_ballistics: Torso d=12 = 95%, Head d=12 = 88% (scope cap at d<=22)
    # Crit chance on hit: no Finesse = LK (9%) + aimed_bonus (0 torso, +40 head); Finesse = +10 -> 19% / 59%
    # Wait: Sniper perk (L24) gives LK*10% = 90% auto-crit; show BOTH L18 (no Sniper) and L24 (with Sniper)!
    per_turn = []
    for aname, adr, md in [("363_762FMJ", -10, 1.0), ("642_762AP", -50, 0.8)]:
        for fin in (False, True):
            for lvl_lbl, p_crit_base in [("L18_noSniper", 0.09), ("L24_Sniper", 0.90)]:
                # Expected dmg + P(neutralize via IK or KO/LOSE_TURN) on 1 shot
                # Torso (6 AP, hit=0.95, norm_bonus=0)
                t_norm = eff_dmg(33, adr, md, 2, False, fin)
                # Head (7 AP, hit=0.88, AimedNormalBonus=+30% cap 12)
                h_norm_raw = eff_dmg(33, adr, md, 2, False, fin)
                h_norm = h_norm_raw + min(12.0, round(0.30 * h_norm_raw))
                pc_t = min(0.95, p_crit_base + (0.10 if fin else 0.0)) if lvl_lbl == "L18_noSniper" else min(1.0, p_crit_base + (1.0 - p_crit_base) * (0.09 + (0.10 if fin else 0.0)))
                pc_h = min(0.95, p_crit_base + 0.40 + (0.10 if fin else 0.0)) if lvl_lbl == "L18_noSniper" else min(1.0, p_crit_base + (1.0 - p_crit_base) * (0.49 + (0.10 if fin else 0.0)))

                def shot_stats(hit_p, pc, norm_d, tbl, ap_cost):
                    ev_d = 0.0
                    p_ik = 0.0
                    p_cc = 0.0
                    for s in range(6):
                        cd = eff_dmg(33, adr, md, tbl[s][0], tbl[s][1], fin)
                        ev_d += wt_bc20[s] * cd
                        if tbl[s][2]:
                            p_ik += wt_bc20[s]
                        else:
                            p_cc += wt_bc20[s] * tbl[s][3]
                    ed_hit = (1 - pc) * norm_d + pc * ev_d
                    return {
                        "ed_per_shot": round(hit_p * ed_hit, 2),
                        "ed_per_ap": round(hit_p * ed_hit / ap_cost, 2),
                        "p_ik_shot_pct": round(hit_p * pc * p_ik * 100, 1),
                        "p_cc_shot_pct": round(hit_p * pc * p_cc * 100, 1),
                        "p_neut_shot_pct": round(hit_p * pc * (p_ik + p_cc) * 100, 1),
                        "ed_10ap_1p5t": round(hit_p * ed_hit * (1.5 if ap_cost == 6 else 1.0), 2),
                    }

                per_turn.append({
                    "ammo": aname, "finesse": fin, "stage": lvl_lbl,
                    "Torso_CE_6AP": shot_stats(0.95, pc_t, t_norm, torso_ce, 6),
                    "Head_ModA_7AP": shot_stats(0.88, pc_h, h_norm, head_modA, 7),
                    "Head_ModB_7AP": shot_stats(0.88, pc_h, h_norm, head_modB, 7),
                    "Head_ModC_7AP": shot_stats(0.88, pc_h, h_norm, head_modC, 7),
                })

    return {"pid250_stats": p250, "crit_tables": rows, "per_shot_and_turn": per_turn}


def main():
    ag01 = check_ag01()
    ag03 = check_ag03()
    (OUT / "final_review_data.json").write_text(json.dumps({"ag01": ag01, "ag03": ag03}, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== AG-01 EXACT TRACE ===")
    for c in ag01:
        print(f"  {c['case']:28s} | after1={str(c['after_1']):9s} after2={str(c['after_2']):9s} exp={c['cb_expect']:3d} pass={int(c['cb_pass'])} final={c['final']:3d}")

    print(f"\n=== AG-03 PID 250: {p250['name']} HP={p250['hp_calc']} EN={p250['EN']} DT={p250['dt_n']} DR={p250['dr_n']} art={p250['art']} ===")
    for r in ag03["crit_tables"]:
        t = r["tables"]
        print(f"  {r['ammo']:10s} Fin={int(r['finesse'])} {r['bc']:4s} | "
              f"TorsoCE={t['Torso_CE_noBP5']['exp_dmg']:5.2f} (IK{t['Torso_CE_noBP5']['p_ik_pct']:4.0f}% CC{t['Torso_CE_noBP5']['p_cc_pct']:4.1f}%) | "
              f"TorsoAG1={t['Torso_AG1_withBP5']['exp_dmg']:5.2f} | "
              f"HeadA={t['Head_ModA_live']['exp_dmg']:5.2f} (CC{t['Head_ModA_live']['p_cc_pct']:4.1f}%) | "
              f"HeadB={t['Head_ModB_sev3']['exp_dmg']:5.2f} | "
              f"HeadC={t['Head_ModC_sev2']['exp_dmg']:5.2f} | "
              f"HeadV={t['Head_Van_CE']['exp_dmg']:5.2f} | "
              f"s2(T/A/B)={t['Torso_CE_noBP5']['sev2_dmg']:.1f}/{t['Head_ModA_live']['sev2_dmg']:.1f}/{t['Head_ModB_sev3']['sev2_dmg']:.1f}")

    print("\n=== AG-03 PER-SHOT & PER-TURN (Hit: Torso 95% / 6 AP, Head 88% / 7 AP, BC+20) ===")
    for p in ag03["per_shot_and_turn"]:
        tc = p["Torso_CE_6AP"]; ha = p["Head_ModA_7AP"]; hb = p["Head_ModB_7AP"]; hc = p["Head_ModC_7AP"]
        print(f"  {p['ammo']:10s} Fin={int(p['finesse'])} {p['stage']:12s} | "
              f"T_CE: {tc['ed_per_shot']:5.2f}dmg ({tc['ed_per_ap']:4.2f}/AP, neut={tc['p_neut_shot_pct']:4.1f}% [IK {tc['p_ik_shot_pct']}%]) | "
              f"H_A: {ha['ed_per_shot']:5.2f} ({ha['ed_per_ap']:4.2f}/AP, neut={ha['p_neut_shot_pct']:4.1f}%) | "
              f"H_B: {hb['ed_per_shot']:5.2f} ({hb['ed_per_ap']:4.2f}/AP) | "
              f"H_C: {hc['ed_per_shot']:5.2f} ({hc['ed_per_ap']:4.2f}/AP)")


if __name__ == "__main__":
    main()
