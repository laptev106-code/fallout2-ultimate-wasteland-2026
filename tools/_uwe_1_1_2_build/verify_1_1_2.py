#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Read-only reproducible test suite for UWE 1.1.2 (FIX-195 pass 2).
Separates:
  PART A — Model regression tests (proves old defects fail and new logic passes)
  PART B — Real artifact & VFS byte-for-byte checks (E: vs workspace vs D:/RC195)
Never modifies any file and never launches the game.
Usage: py "E:\\FALLOUT Ult pjt\\tools\\_uwe_1_1_2_build\\verify_1_1_2.py"
"""
import hashlib
import json
import pathlib
import sys

PROJ = pathlib.Path(r"E:\FALLOUT Ult pjt")
D_MODS = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay\mods")
E_GAME = pathlib.Path(r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay")
E_MODS = E_GAME / "mods"
CAND_DIR = PROJ / "tools" / "_uwe_1_1_2_build" / "candidate_1_1_2"

sys.path.insert(0, str(PROJ))
from tools.engine_full_audit import build_profile_vfs, extract_dat2_file, read_dat2_directory


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(pathlib.Path(p).read_bytes())


# ===================== PART A: MODEL REGRESSION TESTS =====================
CAL = {143: 18, 363: 18, 642: 18, 358: 15, 396: 3, 407: 3, 38: 3, 398: 9, 31: 9, 299: 8, 300: 8, 29: 8}
MAG = {143: 6, 396: 20, 407: 20, 398: 6, 299: 1, 300: 1}
AMMOCOST = {143: 1, 396: 3, 407: 2, 398: 1, 299: 1, 300: 1}
FAST_RELOAD = {398, 299, 300}


def test_g03():
    def g03_ok(wpid, loaded_cnt, loaded_pid, inv):
        if wpid == 4:
            return 1
        q = AMMOCOST.get(wpid, 1)
        ms = MAG[wpid]
        if loaded_cnt >= q:
            return 1
        if ms > 0 and ms < q:
            return 0
        if loaded_cnt > 0:
            avail = inv.get(loaded_pid, 0)
            eff = min(ms, loaded_cnt + avail) if ms > 0 else loaded_cnt + avail
            return 1 if eff >= q else 0
        wc = CAL[wpid]
        for apid, cnt in inv.items():
            if CAL.get(apid) == wc:
                eff = min(ms, cnt) if ms > 0 else cnt
                if eff >= q:
                    return 1
        return 0

    cases = [
        ("143_empty_642", 143, 0, 0, {642: 5}, 1),
        ("143_empty_358", 143, 0, 0, {358: 10}, 0),
        ("143_1x363_642", 143, 1, 363, {642: 5}, 1),
        ("143_empty_none", 143, 0, 0, {}, 0),
        ("396_n0", 396, 0, 0, {}, 0),
        ("396_n1", 396, 1, 38, {}, 0),
        ("396_n2", 396, 2, 38, {}, 0),
        ("396_n3", 396, 3, 38, {}, 1),
        ("396_n1_plus1", 396, 1, 38, {38: 1}, 0),
        ("396_n1_plus2", 396, 1, 38, {38: 2}, 1),
        ("407_n1", 407, 1, 38, {}, 0),
        ("407_n2", 407, 2, 38, {}, 1),
        ("knife", 4, 0, 0, {}, 1),
    ]
    for lbl, w, lc, lp, inv, exp in cases:
        got = g03_ok(w, lc, lp, inv)
        assert got == exp, f"G03 FAIL {lbl}: {got} != {exp}"
    print(f"[MODEL] G03: {len(cases)}/{len(cases)} PASS")


def ag16_sim_old(ap_start, sc, rc, mag_cur, mmax, ac, res_cur):
    """Pass-1 buggy model: fixed single reserve, ignores Fast Reload."""
    ap, mag, res, sh, g = ap_start, mag_cur, res_cur, 0, 0
    while ap > 0 and g < 24:
        g += 1
        if mag >= ac:
            if ap >= sc:
                ap -= sc; mag -= ac; sh += 1
            else:
                break
        elif ap >= rc and mmax >= ac:
            nm = min(mmax, mag + res)
            sp = nm - mag
            if nm >= ac and sp > 0:
                ap -= rc; res -= sp; mag = nm
            else:
                break
        else:
            break
    return sh, ap, mag, res


def ag16_sim_new(ap_start, sc, rc, mag_cur, mmax, ac, inv, lpid):
    """Pass-2 model matching gl_combat_ballistics.ssl cb_ag16_sim_turn."""
    ap, mag, m, lp, sh, g = ap_start, mag_cur, dict(inv), lpid, 0, 0
    while ap > 0 and g < 24:
        g += 1
        if mag >= ac:
            if ap >= sc:
                ap -= sc; mag -= ac; sh += 1
                if mag <= 0:
                    mag = 0; lp = 0
            else:
                break
        elif rc >= 0 and ap >= rc and mmax >= ac:
            if mag > 0:
                avail = m.get(lp, 0)
                nm = min(mmax, mag + avail)
                sp = nm - mag
                if nm >= ac and sp > 0:
                    ap -= rc; m[lp] = avail - sp; mag = nm
                else:
                    break
            else:
                best_pid, best_av = 0, 0
                for pid, av in m.items():
                    nm = min(mmax, av)
                    if nm >= ac and av > best_av:
                        best_av = av; best_pid = pid
                if best_pid == 0:
                    break
                nm = min(mmax, best_av)
                ap -= rc; m[best_pid] = best_av - nm; mag = nm; lp = best_pid
        else:
            break
    return sh, ap, mag, m, lp


def ag16_allow_new(wpid, b, a, c, mag, inv, lpid, carry=2):
    rc = 3 // 2 if wpid in FAST_RELOAD else 3
    mmax, ac = MAG[wpid], AMMOCOST[wpid]
    compat = {k: v for k, v in inv.items() if CAL.get(k) == CAL[wpid]}
    t1s, ap1s, ms, invs, lps = ag16_sim_new(a, c, rc, mag, mmax, ac, compat, lpid)
    t2s, *_ = ag16_sim_new(b + min(carry, ap1s), c, rc, ms, mmax, ac, invs, lps)
    t1p, ap1p, mp, invp, lpp = ag16_sim_new(a - 1, c, rc, mag, mmax, ac, compat, lpid)
    t2p, *_ = ag16_sim_new(b + min(carry, ap1p), c, rc, mp, mmax, ac, invp, lpp)
    return (t1p >= t1s) and (t1p + t2p >= t1s + t2s), (t1s, t2s), (t1p, t2p)


def ag16_allow_old(wpid, b, a, c, mag, inv, lpid, carry=2):
    rc = 3  # old bug: ignored Fast Reload
    mmax, ac = MAG[wpid], AMMOCOST[wpid]
    res = inv.get(lpid, 0) if mag > 0 else max((v for k, v in inv.items() if CAL.get(k) == CAL[wpid]), default=0)
    t1s, ap1s, ms, rs = ag16_sim_old(a, c, rc, mag, mmax, ac, res)
    t2s, *_ = ag16_sim_old(b + min(carry, ap1s), c, rc, ms, mmax, ac, rs)
    t1p, ap1p, mp, rp = ag16_sim_old(a - 1, c, rc, mag, mmax, ac, res)
    t2p, *_ = ag16_sim_old(b + min(carry, ap1p), c, rc, mp, mmax, ac, rp)
    return (t1p >= t1s) and (t1p + t2p >= t1s + t2s), (t1s, t2s), (t1p, t2p)


def test_ag16():
    # Prove OLD pass-1 model MISSES GPT's two regression cases:
    o1, ts1, tp1 = ag16_allow_old(143, 7, 8, 6, 1, {642: 6}, 363)
    o2, ts2, tp2 = ag16_allow_old(398, 7, 9, 4, 0, {31: 6}, 0)
    assert o1 is True, "Expected old pass-1 bug on 143+1x363+642"
    assert o2 is True, "Expected old pass-1 bug on 398 Fast Reload"
    print(f"[MODEL] AG-16 OLD bugs caught: 143={o1} {ts1}->{tp1}, 398={o2} {ts2}->{tp2}")

    # Prove NEW pass-2 model PASSES all required cases:
    cases = [
        ("143_1x363_res642", 143, 7, 8, 6, 1, {642: 6}, 363, False, (1, 1), (1, 0)),
        ("143_1x363_incompat358", 143, 7, 8, 6, 1, {358: 10}, 363, True, (1, 0), (1, 0)),
        ("398_fast_reload_empty", 398, 7, 9, 4, 0, {31: 6}, 0, False, (2, 1), (1, 2)),
        ("299_fast_reload_empty", 299, 9, 12, 5, 0, {29: 4}, 0, False, (2, 1), (1, 2)),
        ("300_fast_reload_empty", 300, 7, 10, 4, 0, {29: 4}, 0, False, (2, 1), (1, 2)),
        ("143_normal_reload_empty", 143, 8, 8, 5, 0, {363: 10}, 0, False, (1, 1), (0, 2)),
        ("143_safe_8_10_4", 143, 8, 10, 4, 6, {363: 20}, 363, True, (2, 2), (2, 2)),
    ]
    for lbl, w, b, a, c, mag, inv, lp, exp, ets, etp in cases:
        got, ts, tp = ag16_allow_new(w, b, a, c, mag, inv, lp)
        assert got == exp and ts == ets and tp == etp, f"AG-16 FAIL {lbl}: got={got} {ts}->{tp}, exp={exp} {ets}->{etp}"

    # Verify all 48 (b, a, c) triples with full ammo (no reload bottleneck) + 6 missed old-modulo cases
    CAL[999] = 18; MAG[999] = 20; AMMOCOST[999] = 1
    missed_old = {(7, 8, 3), (7, 9, 4), (8, 10, 3), (9, 11, 5), (10, 10, 4), (10, 11, 3)}
    found_missed = set()
    for b in (7, 8, 9, 10):
        for a in (b, b + 1, b + 2):
            for c in (3, 4, 5, 6):
                t1s = a // c
                t2s = (b + min(2, a % c)) // c
                t1p = (a - 1) // c
                t2p = (b + min(2, (a - 1) % c)) // c
                exp = (t1p >= t1s) and (t1p + t2p >= t1s + t2s)
                got, _, _ = ag16_allow_new(999, b, a, c, 20, {363: 40}, 363)
                assert got == exp, f"48-grid FAIL {(b,a,c)}: {got} != {exp}"
                if (a % c != 0) and (not exp):
                    found_missed.add((b, a, c))
    assert found_missed == missed_old, f"Missed set mismatch: {found_missed} vs {missed_old}"
    print(f"[MODEL] AG-16 NEW: 7/7 edge cases + 48/48 grid + 6/6 missed triples PASS")


def test_ag01():
    # Exact pass-2 logic (buggy on low chance when EcCo lowers hit_chance <= 0, and raw=6 CH=2 N=0 mismatch)
    def run_rpg_pass2(a0, a7, prior_cnt, prior_ret0, ch, near_mod):
        A = (ch - 5) * 2 if ch >= 6 else (-(3 - ch) * 3 if ch <= 2 else 0)
        if A != 0 and a0 > 0 and a7 > 0:
            if prior_cnt > 0 and prior_ret0 != a0:
                return a0, a7, prior_cnt, prior_ret0
            raw_exp = min(a7, 95)
            ecco_exp = max(-100, min(95, a7 + near_mod)) if near_mod != 0 else raw_exp
            ur = a7 + A
            if near_mod != 0 and prior_cnt > 0:
                if a0 != ecco_exp:
                    return a0, a7, prior_cnt, prior_ret0
                nh = max(-100, min(95, ur + near_mod))
            elif near_mod != 0 and prior_cnt == 0:
                if a0 != raw_exp:
                    return a0, a7, prior_cnt, prior_ret0
                nh = min(ur, 95)
            else:
                if a0 != raw_exp:
                    return a0, a7, prior_cnt, prior_ret0
                mc = 5 if ur >= 5 else min(a0, 5)
                mc = max(0, mc)
                nh = max(mc, min(95, ur))
            return nh, ur, 1, nh
        return a0, a7, prior_cnt, prior_ret0

    # Exact pass-3 logic matching tools/gl_rpg26.ssl:238-270
    def run_rpg_pass3(a0, a7, prior_cnt, prior_ret0, ch, near_mod):
        A = (ch - 5) * 2 if ch >= 6 else (-(3 - ch) * 3 if ch <= 2 else 0)
        if A != 0 and a7 > 0:
            if prior_cnt > 0 and prior_ret0 != a0:
                return a0, a7, prior_cnt, prior_ret0
            raw_exp = min(a7, 95)
            ecco_exp = max(-100, min(95, a7 + near_mod)) if near_mod != 0 else raw_exp
            ur = a7 + A
            if near_mod != 0 and prior_cnt > 0:
                if a0 != ecco_exp:
                    return a0, a7, prior_cnt, prior_ret0
                nh = max(-100, min(95, ur + near_mod))
            elif near_mod != 0 and prior_cnt == 0:
                if a0 != raw_exp:
                    return a0, a7, prior_cnt, prior_ret0
                nh = min(ur, 95)
            else:
                if a0 != raw_exp:
                    return a0, a7, prior_cnt, prior_ret0
                mc = 5 if ur >= 5 else min(a0, 5)
                mc = max(0, mc)
                nh = max(mc, min(95, ur))
                if nh > ur:
                    ur = nh
            return nh, ur, 1, nh
        return a0, a7, prior_cnt, prior_ret0

    def run_ecco(a0, a7, prior_cnt, prior_ret0, near_mod):
        if near_mod != 0:
            nh = max(-100, min(95, a7 + near_mod))
            return nh, a7, 1, nh
        return a0, a7, prior_cnt, prior_ret0

    def run_cb(a0, a7, prior_cnt, prior_ret0, near_mod, C=8):
        if prior_cnt > 0 and prior_ret0 != a0:
            return a0, False
        exp = max(-100, min(95, a7 + near_mod)) if near_mod != 0 else min(a7, 95)
        if a0 != exp:
            return a0, False
        if near_mod != 0:
            b = max(0, min(95, a7))
            return (b if b <= 15 else max(15, b - C)), True
        return max(0, min(95, a0)), True

    # 1. Reproduce PASS-2 defects explicitly (raw 9->9/15, 19->15/17, 20->15/18, and raw=6 CH=2 N=0 -> (5,3) reject)
    for R, exp_o1, exp_o2 in [(9, 9, 15), (19, 15, 17), (20, 15, 18)]:
        e0, e7, epc, epr = run_ecco(min(95, R), R, 0, None, -20)
        p0, p7, ppc, ppr = run_rpg_pass2(e0, e7, epc, epr, 8, -20)
        f1, _ = run_cb(p0, p7, ppc, ppr, -20)
        y0, y7, ypc, ypr = run_rpg_pass2(min(95, R), R, 0, None, 8, -20)
        z0, z7, zpc, zpr = run_ecco(y0, y7, ypc, ypr, -20)
        f2, _ = run_cb(z0, z7, zpc, zpr, -20)
        assert (f1, f2) == (exp_o1, exp_o2), f"Expected pass-2 defect on raw={R}: {(f1,f2)}"
    p0, p7, ppc, ppr = run_rpg_pass2(6, 6, 0, None, 2, 0)
    _, ok6 = run_cb(p0, p7, ppc, ppr, 0)
    assert (p0, p7, ok6) == (5, 3, False), f"Expected pass-2 (5,3,False) defect: {(p0,p7,ok6)}"
    print("[MODEL] AG-01 PASS-2 defects reproduced: raw=9->9/15, raw=19->15/17, raw=20->15/18, raw=6/CH2/N=0->(5,3) CB reject")

    # 2. Full matrix: raw in -5..125, CH in 1..10, N in (0, -20), BOTH orders!
    mismatches = 0
    total_pairs = 0
    for N in (0, -20):
        for ch in range(1, 11):
            for R in range(-5, 126):
                total_pairs += 1
                a0_init = min(95, R)
                # O1: EcCo -> rpg26 -> CB
                e0, e7, epc, epr = run_ecco(a0_init, R, 0, None, N)
                r0, r7, rpc, rpr = run_rpg_pass3(e0, e7, epc, epr, ch, N)
                f1, ok1 = run_cb(r0, r7, rpc, rpr, N)
                # O2: rpg26 -> EcCo -> CB
                y0, y7, ypc, ypr = run_rpg_pass3(a0_init, R, 0, None, ch, N)
                z0, z7, zpc, zpr = run_ecco(y0, y7, ypc, ypr, N)
                f2, ok2 = run_cb(z0, z7, zpc, zpr, N)
                if not (ok1 and ok2 and f1 == f2 and (r0, r7, rpc, rpr) == (z0, z7, zpc, zpr)):
                    mismatches += 1
                    print(f"  MISMATCH N={N} CH={ch} R={R}: O1=({r0},{r7},pc={rpc},pr={rpr})->{f1} ok={ok1} | O2=({z0},{z7},pc={zpc},pr={zpr})->{f2} ok={ok2}")
    assert mismatches == 0, f"AG-01 matrix had {mismatches} mismatches!"
    print(f"[MODEL] AG-01 PASS-3 FULL MATRIX (raw -5..125 x CH 1..10 x N=0/-20): {total_pairs}/{total_pairs} pairs, 0 mismatches")

    # 3. Verify explicit reference checkpoints (incl. 9/19/20, 6/CH2/N=0, 0, -5, 77/83, 87, 15, neutral CH, excluded wpn, unknown hooks)
    checks = [
        (85, 5, -20, 65, 85, 1, 65, 77),
        (85, 8, -20, 71, 91, 1, 71, 83),
        (115, 2, -20, 92, 112, 1, 92, 87),
        (117, 1, -20, 91, 111, 1, 91, 87),
        (24, 2, -20, 1, 21, 1, 1, 15),
        (9, 8, -20, -5, 15, 1, -5, 15),
        (19, 8, -20, 5, 25, 1, 5, 17),
        (20, 8, -20, 6, 26, 1, 6, 18),
        (94, 8, -20, 80, 100, 1, 80, 87),
        (95, 8, -20, 81, 101, 1, 81, 87),
        (96, 8, -20, 82, 102, 1, 82, 87),
        (25, 2, -20, 2, 22, 1, 2, 15),
        (6, 2, 0, 5, 5, 1, 5, 5),
        (100, 2, 0, 95, 97, 1, 95, 95),
        (0, 8, -20, -20, 0, 1, -20, 0),
        (-5, 8, -20, -25, -5, 1, -25, 0),
        (0, 8, 0, 0, 0, 0, None, 0),
    ]
    for R, ch, N, ea0, ea7, epc, epr, ef in checks:
        e0, e7, epc0, epr0 = run_ecco(min(95, R), R, 0, None, N)
        r0, r7, rpc, rpr = run_rpg_pass3(e0, e7, epc0, epr0, ch, N)
        fin, ok = run_cb(r0, r7, rpc, rpr, N)
        assert (r0, r7, rpc, rpr, ok, fin) == (ea0, ea7, epc, epr, True, ef), \
            f"Checkpoint FAIL ({R},{ch},{N}): got=({r0},{r7},{rpc},{rpr},{ok},{fin}) exp=({ea0},{ea7},{epc},{epr},True,{ef})"
    # Unknown hook returning 0 vs no return vs returning 58
    u1 = run_rpg_pass3(0, 85, 1, 0, 8, -20)
    assert u1 == (0, 85, 1, 0) and not run_cb(*u1, -20)[1], "Unknown ret0=0 weakened!"
    u2 = run_rpg_pass3(58, 85, 0, None, 8, -20)
    assert u2 == (58, 85, 0, None) and not run_cb(*u2, -20)[1], "Unknown no-return weakened!"
    u3 = run_rpg_pass3(58, 85, 1, 58, 8, -20)
    assert u3 == (58, 85, 1, 58) and not run_cb(*u3, -20)[1], "Unknown ret0=58 weakened!"
    # Excluded weapon (near_mod=0) at raw=85, CH=8 -> (91, 91) -> 91
    ex = run_rpg_pass3(85, 85, 0, None, 8, 0)
    assert ex == (91, 91, 1, 91) and run_cb(*ex, 0) == (91, True)
    print(f"[MODEL] AG-01 CHECKPOINTS (17 cases incl. 0/-5/6/9/19/20/85/115/117 + ret0=0 vs none vs 58 + excl wpn): PASS")


# ===================== PART B: REAL ARTIFACTS & VFS CHECKS =====================
def test_artifacts():
    amap = json.loads((CAND_DIR / "artifact_map.json").read_text("utf-8"))
    e_vfs = build_profile_vfs(str(E_GAME))[0]

    # 1. Exact byte-for-byte parity: workspace INT == E: active DAT payload == VFS winner
    checks = [
        (r"tools\gl_rpg26.int", E_MODS / "ecco_top_compat.dat", r"scripts\gl_rpg26.int", "ecco_top_compat.dat"),
        (r"standalone_mods\party_equip\scripts\gl_party_equip.int", E_MODS / "party_equip.dat", r"scripts\gl_party_equip.int", "party_equip.dat"),
        (r"standalone_mods\combat_ballistics\scripts\gl_combat_ballistics.int", E_MODS / "combat_ballistics.dat", r"scripts\gl_combat_ballistics.int", "combat_ballistics.dat"),
        (r"standalone_mods\combat_ballistics\scripts\gl_pbs_critical_table.int", E_MODS / "combat_ballistics.dat", r"scripts\gl_pbs_critical_table.int", "combat_ballistics.dat"),
    ]
    for ws_rel, dat_p, entry, exp_src in checks:
        ws_b = (PROJ / ws_rel).read_bytes()
        d_entries = read_dat2_directory(str(dat_p))
        dat_b = extract_dat2_file(d_entries[entry])
        vfs_info = e_vfs[entry]
        vfs_b = extract_dat2_file(vfs_info)
        assert ws_b == dat_b == vfs_b, f"Parity FAIL on {entry}!"
        assert vfs_info.get("source") == exp_src, f"VFS winner FAIL: {vfs_info.get('source')} != {exp_src}"
        print(f"[ARTIFACT] {entry} -> {exp_src} SHA={sha256_bytes(ws_b)[:12]} (ws==dat==vfs)")

    # 2. Frozen release baseline A & party_equip dist mirror & E: qa_medicine & D: read-only
    cb_dist = PROJ / "standalone_mods" / "combat_ballistics" / "dist" / "combat_ballistics.dat"
    assert sha256_file(cb_dist) == amap["frozen_release_baseline_A"]["sha256"]
    assert sha256_file(D_MODS / "combat_ballistics.dat") == amap["frozen_release_baseline_A"]["sha256"]
    peq_dist = PROJ / "standalone_mods" / "party_equip" / "dist" / "party_equip.dat"
    assert sha256_file(peq_dist) == sha256_file(E_MODS / "party_equip.dat")
    assert sha256_file(E_MODS / "qa_medicine_nagor_revive.dat") == amap["isolated_qa_medicine_note"]["E_active_with_AG09_AG15_exp"]["sha256"]
    assert sha256_file(D_MODS / "qa_medicine_nagor_revive.dat") == amap["isolated_qa_medicine_note"]["D_RC195_clean_base"]["sha256"]

    # 3. Source invariants: AG-02 temp edit absent, B4 single DAM_BYPASS flag present, dude_obj filter preserved
    cb_ssl = (PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_combat_ballistics.ssl").read_text("cp1251")
    ct_ssl = (PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_pbs_critical_table.ssl").read_text("cp1251")
    assert "revive_ko" not in cb_ssl
    assert "if (effective_t != flagsTarget or effective_s != flagsSource) then return;" in cb_ssl
    assert "PERK_weapon_fast_reload" in cb_ssl and "cb_ag16_collect_reserves" in cb_ssl
    ct_code = "\n".join(ln for ln in ct_ssl.splitlines() if not ln.strip().startswith("//"))
    assert ct_code.count("DAM_BYPASS") == 1, f"Expected exactly 1 code DAM_BYPASS in CT, got {ct_code.count('DAM_BYPASS')}"
    assert "if (severity >= 4) then f186_effect := DAM_KNOCKED_DOWN bwor DAM_KNOCKED_OUT bwor DAM_BYPASS;" in ct_ssl
    assert "source != dude_obj" in ct_ssl
    print("[ARTIFACT] Frozen dist A, party_equip mirror, qa_medicine isolation, D: read-only, AG-02 revert & B4 single DAM_BYPASS: PASS")


def main():
    test_g03()
    test_ag16()
    test_ag01()
    test_artifacts()
    print("ALL READ-ONLY VERIFICATIONS PASSED.")


if __name__ == "__main__":
    main()
