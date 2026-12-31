#!/usr/bin/env python3
"""Exact integer-math verification suite for [ThrowingV1], FIX-210, and AI guards.

Mirrors gl_combat_ballistics.ssl and gl_pbs_ai.ssl integer truncation (SSL `/`
truncates toward zero; positive numerators match floor division).
"""

from __future__ import annotations

import pathlib
import re
import sys

SPEAR_B = (3, 4, 5, 6, 8, 9, 10, 11, 12, 13)
SPEAR_H = (5, 7, 9, 11, 13, 14, 15, 16, 16, 16)
SPEAR_PIDS = {7, 280}
EXCLUDED_PIDS = {25, 26, 27, 79, 159, 205, 365, 421, 583, 613}
ORDINARY_KNIVES = {4, 236, 319, 383}
DUAL_ROLE_THROWS = {7, 280, 611}

# pid: (base, p_hit_pp, q_dmg_pct, min_st, r_cap)
OTHER_TABLE = {
    320: (6, 6, 10, 4, 14),
    4: (4, 6, 10, 2, 10),
    236: (5, 5, 9, 2, 10),
    319: (4, 6, 10, 1, 8),
    383: (3, 7, 11, 1, 8),
    19: (5, 6, 9, 1, 15),
    423: (4, 6, 9, 2, 10),
    426: (4, 6, 9, 2, 10),
    486: (4, 6, 9, 2, 10),
    45: (9, 3, 5, 3, 22),
    611: (7, 4, 7, 5, 12),
    637: (11, 3, 4, 4, 28),
}

ATTACK_MODE_THROW = 5
ATTACK_MODE_THRUST = 4
DMG_NORMAL = 0
DMG_EXPLOSION = 6

V32_D_ANCHORS = (1, 5, 9, 13, 17, 25, 33, 41, 50)
V32_SK_ANCHORS = (1, 50, 80, 90, 130, 160, 190, 210, 250, 300)
V32_SK_GAINS = (24, 40, 59, 68, 100, 109, 115, 118, 123, 126)
V32_THROW_CURVE = (46, 38, 26, 15, 8, 2, 2, 2, 2)


def clip(v: int, lo: int, hi: int) -> int:
    return lo if v < lo else (hi if v > hi else v)


def ssl_div(a: int, b: int) -> int:
    """Truncate toward zero, matching SSL integer division."""
    return int(a / b)


def cb_throw_limit(st: int, heave_ho_ranks: int = 0) -> int:
    return 3 * clip(st + 2 * heave_ho_ranks, 0, 10)


def tv1_eval(
    pid: int,
    st: int,
    skill: int,
    dist: int,
    heave_ho: int = 0,
    attack_mode: int = ATTACK_MODE_THROW,
    dmg_type: int = DMG_NORMAL,
    enabled: bool = True,
    classic_combat: bool = False,
    min_dmg_pct: int = 25,
) -> tuple[int, int, int, int]:
    """Returns (active, hit_pen, dmg_pct, x40)."""
    if classic_combat or not enabled or dist <= 0:
        return (0, 0, 100, 0)
    if attack_mode != ATTACK_MODE_THROW or dmg_type != DMG_NORMAL or pid in EXCLUDED_PIDS:
        return (0, 0, 100, 0)
    sk = 0 if skill < 0 else skill
    if pid in SPEAR_PIDS:
        eff_st = clip(st + 2 * heave_ho, 1, 10)
        b_val = SPEAR_B[eff_st - 1]
        h_val = SPEAR_H[eff_st - 1]
        e_cap = h_val if h_val < 14 else 14
        e40 = clip(40 * b_val + clip(sk - 100, -80, 80), 40, 40 * e_cap)
        x40 = 40 * dist - e40
        if x40 <= 0:
            return (1, 0, 100, 0)
        p, q = 5, 8
    elif pid in OTHER_TABLE:
        base, p, q, min_st, r_cap = OTHER_TABLE[pid]
        step = -1 if sk < 60 else clip(ssl_div(sk - 60, 40), 0, 3)
        st_bonus = ssl_div(st - min_st, 2) if st > min_st else 0
        s_hex = clip(base + step + st_bonus + 2 * heave_ho, 1, r_cap)
        x40 = 40 * (dist - s_hex)
        if x40 <= 0:
            return (1, 0, 100, 0)
    else:
        return (0, 0, 100, 0)

    hit_pen = ssl_div(p * x40 + 20, 40)
    dmg_drop = ssl_div(q * x40 + 20, 40)
    dmg_pct = max(min_dmg_pct, 100 - dmg_drop)
    return (1, hit_pen, dmg_pct, x40)


def tv1_scale_damage(amount: int, dmg_pct: int, x40: int) -> int:
    if amount <= 0 or x40 <= 0 or dmg_pct >= 100:
        return amount
    return ssl_div(amount * dmg_pct + 50, 100)


def v32_lerp(xs: tuple[int, ...], ys: tuple[int, ...], x: int) -> int:
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        x1 = xs[i + 1]
        if x <= x1:
            x0, y0 = xs[i], ys[i]
            if x == x0:
                return y0
            y1 = ys[i + 1]
            if x == x1:
                return y1
            dx = x1 - x0
            return ssl_div(2 * y0 * dx + 2 * (x - x0) * (y1 - y0) + dx, 2 * dx)
    return ys[-1]


def v32_throw_zone_chance(
    *,
    d: int,
    st: int,
    pe: int,
    sk: int,
    pid: int,
    zone: str,
    raw_hit: int,
    ac: int,
    is_ko: bool = False,
    is_kd: bool = False,
    dead: bool = False,
    invuln: bool = False,
    anatomy: bool = False,
    heave_ho: int = 0,
    ag_a: int = 10,
    ag_t: int = 6,
    sharp: int = 0,
    blind: bool = False,
    arm_mod: int = 0,
    no_knock: bool = False,
    tv1_on: bool = True,
    classic_combat: bool = False,
) -> int:
    can_ko = (not dead) and (not invuln) and (not no_knock)
    ko = can_ko and is_ko
    kd = can_ko and (not ko) and is_kd
    arm_cap = 75 if arm_mod else 95
    raw_base = raw_hit - arm_mod
    reach = min(OTHER_TABLE[pid][4] if pid in OTHER_TABLE else 16, cb_throw_limit(st, heave_ho))
    legal = (not dead) and (d <= reach)
    if not legal:
        return 0
    _, hit_pen, _, _ = tv1_eval(pid, st, sk, d, heave_ho=heave_ho, enabled=tv1_on, classic_combat=classic_combat)
    zone_pen_map = {"torso": 0, "head": 40, "eyes": 60}
    pen = zone_pen_map[zone]
    if zone == "torso":
        return clip(min(raw_base + pen, 95) - hit_pen, 0, arm_cap)

    def r2_zone(base_v: int, gap: int, zpen: int, dist: int, is_blind: bool, knocked: bool, prone: bool) -> int:
        val = base_v + clip(gap, -4, 4)
        if knocked:
            if not is_blind and dist < 11:
                val += ssl_div(zpen * (11 - dist), 15)
        elif prone:
            val -= 24
            if not is_blind and dist < 7:
                val += ssl_div(zpen * (7 - dist), 24)
        return val

    raw_zone = raw_base
    if anatomy:
        raw_zone = r2_zone(raw_base, ag_a - ag_t, pen, d, blind, ko, kd)
    elif ko:
        raw_zone = max(raw_base, r2_zone(raw_base, ag_a - ag_t, pen, d, blind, True, False))

    E0 = v32_lerp(V32_D_ANCHORS, V32_THROW_CURVE, d)
    G = v32_lerp(V32_SK_ANCHORS, V32_SK_GAINS, sk)
    p = pe + 2 * sharp
    F = clip(100 + min(8 * (p - 8), 5 * (p - 8)), 44, 110)
    b = min(82, ssl_div(E0 * G * F + 5000, 10000))
    top_k = 87
    near_v = top_k - ssl_div(max(0, 130 - sk) * 2, 5) + min(4, ssl_div(max(0, sk - 130), 20))
    close_v = near_v - 31 - 3 * (d - 1)
    t_step = min(15, d - 1)
    finish_v = near_v - 3 * t_step - 3 * max(0, d - 16)
    if ko:
        eyes = max(finish_v, b + max(5, 22 - ssl_div(d, 2)))
    elif kd:
        eyes = max(close_v, b + max(3, 12 - ssl_div(d, 3)))
    else:
        eyes = b
    other = min(90, 50 + ssl_div(b, 2))
    other = max(other + (14 if ko else (8 if kd else 0)), eyes + 4)
    penalty = ssl_div(arm_mod + max(0, ac - 15) + (25 if blind else 0), 3)
    cap_v = (eyes if zone == "eyes" else other) - penalty
    pre_aim = min(raw_zone, 95)
    if not (tv1_on and not classic_combat) and zone != "eyes" and heave_ho > 0:
        if cb_throw_limit(st, heave_ho) >= (OTHER_TABLE[pid][4] if pid in OTHER_TABLE else 16):
            pre_aim += clip(2 * heave_ho, 0, 4)
    return clip(min(pre_aim, cap_v) - hit_pen, 0, arm_cap)


def ai_can_use_throw(
    *,
    is_dude: bool,
    orig_can_use: int,
    attack_mode: int,
    pid: int,
    pid_count: int,
    has_other_weapon: bool,
    ai_guards: bool = True,
    enabled: bool = True,
    classic_combat: bool = False,
) -> int:
    if classic_combat or not enabled or not ai_guards:
        return orig_can_use
    if is_dude or orig_can_use == 0 or attack_mode != ATTACK_MODE_THROW:
        return orig_can_use
    if pid in ORDINARY_KNIVES and pid_count < 2:
        return 0
    if pid in DUAL_ROLE_THROWS and pid_count < 2 and not has_other_weapon:
        return 0
    return orig_can_use


def test_spear_3010_pairs() -> None:
    count = 0
    prev_by_st: dict[int, int] = {}
    prev_by_sk: dict[int, int] = {}
    for st in range(1, 11):
        for sk in range(0, 301):
            count += 1
            b_val = SPEAR_B[st - 1]
            h_val = SPEAR_H[st - 1]
            e_cap = min(h_val, 14)
            e40 = clip(40 * b_val + clip(sk - 100, -80, 80), 40, 40 * e_cap)
            assert 40 <= e40 <= 40 * e_cap, (st, sk, e40)
            if st in prev_by_st:
                assert e40 >= prev_by_st[st], f"Non-monotonic in skill at ST={st}, K={sk}"
            prev_by_st[st] = e40
            if sk in prev_by_sk:
                assert e40 >= prev_by_sk[sk], f"Non-monotonic in ST at ST={st}, K={sk}"
            prev_by_sk[sk] = e40
            # Verify no 99->100 step jump (> 1/40)
            if sk == 100:
                e40_99 = clip(40 * b_val + clip(99 - 100, -80, 80), 40, 40 * e_cap)
                assert 0 <= e40 - e40_99 <= 1, (st, e40_99, e40)
            # Check penalty monotonicity over distance 1..h_val
            last_pen, last_pct = 0, 100
            for d in range(1, h_val + 1):
                active, pen, pct, _ = tv1_eval(7, st, sk, d)
                assert active == 1
                assert pen >= last_pen
                assert 25 <= pct <= last_pct
                last_pen, last_pct = pen, pct
    assert count == 3010
    print(f"PASS: spear monotonicity & bounds ({count} ST x skill pairs)")


def test_exact_scenarios() -> None:
    # ST=8, K=100, d=16 -> E=11, -25 pp, 60% dmg
    a, pen, pct, x40 = tv1_eval(7, st=8, skill=100, dist=16)
    assert (a, pen, pct, x40) == (1, 25, 60, 200), (a, pen, pct, x40)

    # ST=10, K=140, d=16 -> E=14, -10 pp, 84% dmg
    a, pen, pct, x40 = tv1_eval(280, st=10, skill=140, dist=16)
    assert (a, pen, pct, x40) == (1, 10, 84, 80), (a, pen, pct, x40)

    # ST=5, K=180 spear cap behavior
    a, pen, pct, _ = tv1_eval(7, st=5, skill=180, dist=10)
    assert (a, pen, pct) == (1, 0, 100)  # E=min(13,14, 8+2)=10
    a, pen, pct, _ = tv1_eval(7, st=5, skill=180, dist=11)
    assert (a, pen, pct) == (1, 5, 92)
    assert cb_throw_limit(5, 0) == 15
    assert cb_throw_limit(1, 0) == 3
    assert cb_throw_limit(2, 0) == 6
    assert cb_throw_limit(3, 0) == 9
    assert cb_throw_limit(4, 0) == 12

    # Heave Ho! rewards via E40 without double-count
    _, pen0, _, _ = tv1_eval(7, st=5, skill=100, dist=10, heave_ho=0)
    _, pen1, _, _ = tv1_eval(7, st=5, skill=100, dist=10, heave_ho=1)
    assert pen0 == 10 and pen1 == 0, (pen0, pen1)
    # ST=8, h=1 -> eff_st=10, E=13 -> d=13 has 0 pen
    _, pen_hh, _, _ = tv1_eval(7, st=8, skill=100, dist=13, heave_ho=1)
    assert pen_hh == 0

    # PID 320, ST=7, K=102: d=8 -> 0 pen/100%, d=9 -> -6pp/90%, d=14 -> -36pp/40%
    assert tv1_eval(320, st=7, skill=102, dist=8)[:3] == (1, 0, 100)
    assert tv1_eval(320, st=7, skill=102, dist=9)[:3] == (1, 6, 90)
    assert tv1_eval(320, st=7, skill=102, dist=14)[:3] == (1, 36, 40)

    # All other direct-throw table Heave Ho control rows (skill=102)
    assert tv1_eval(637, st=7, skill=102, dist=13, heave_ho=0)[:3] == (1, 0, 100)
    assert tv1_eval(637, st=7, skill=102, dist=14, heave_ho=0)[:3] == (1, 3, 96)
    assert tv1_eval(637, st=7, skill=102, dist=15, heave_ho=1)[:3] == (1, 0, 100)
    assert tv1_eval(637, st=7, skill=102, dist=17, heave_ho=2)[:3] == (1, 0, 100)
    assert tv1_eval(611, st=5, skill=102, dist=8, heave_ho=0)[:3] == (1, 0, 100)
    assert tv1_eval(611, st=5, skill=102, dist=9, heave_ho=0)[:3] == (1, 4, 93)
    assert tv1_eval(45, st=6, skill=102, dist=11, heave_ho=0)[:3] == (1, 0, 100)
    assert tv1_eval(45, st=6, skill=102, dist=12, heave_ho=0)[:3] == (1, 3, 95)

    # ClassicCombat=1 & Enabled=0 full bypass
    assert tv1_eval(7, st=8, skill=100, dist=16, classic_combat=True) == (0, 0, 100, 0)
    assert tv1_eval(320, st=7, skill=102, dist=14, enabled=False) == (0, 0, 100, 0)

    # Grenades / Molotov / flares / plant spikes untouched
    for ex_pid in EXCLUDED_PIDS:
        assert tv1_eval(ex_pid, st=10, skill=100, dist=20) == (0, 0, 100, 0)

    # Non-throw mode and non-normal damage untouched
    assert tv1_eval(7, st=8, skill=100, dist=16, attack_mode=ATTACK_MODE_THRUST) == (0, 0, 100, 0)
    assert tv1_eval(7, st=8, skill=100, dist=16, dmg_type=DMG_EXPLOSION) == (0, 0, 100, 0)

    # Damage zero stays zero, positive rounds half-up cleanly
    assert tv1_scale_damage(0, 25, 200) == 0
    assert tv1_scale_damage(10, 60, 200) == 6
    assert tv1_scale_damage(5, 90, 40) == 5   # (5*90 + 50)//100 = 500//100 = 5
    assert tv1_scale_damage(10, 25, 400) == 3  # (10*25 + 50)//100 = 300//100 = 3
    print("PASS: exact scenarios, Heave Ho!, exclusions, ClassicCombat bypass, zero damage")


def test_fix210_gecko() -> None:
    # A#8: d=7, ST=7, PE=5, Throwing=102, PID 320, head, standing, raw=60, AC=14
    a8 = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="head", raw_hit=60, ac=14)
    a9_ko = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="head", raw_hit=100, ac=14, is_ko=True)
    a9_kd = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="head", raw_hit=100, ac=14, is_kd=True)
    eyes_s = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="eyes", raw_hit=40, ac=14)
    eyes_kd = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="eyes", raw_hit=80, ac=14, is_kd=True)
    eyes_ko = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="eyes", raw_hit=80, ac=14, is_ko=True)
    assert a8 == 59, a8
    assert a9_ko >= 73 and a9_ko == 73, a9_ko
    assert a9_kd <= a9_ko and a9_kd == 67, (a9_kd, a9_ko)
    assert eyes_s <= a8 and eyes_kd <= a9_kd and eyes_ko <= a9_ko
    # Dead, INVULN, and robot/turret/NOLIMBS (no_knock) targets must not get KO/KD cap lift
    assert v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="head", raw_hit=100, ac=14, is_ko=True, dead=True) == 0
    invuln_ko = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="head", raw_hit=100, ac=14, is_ko=True, invuln=True)
    assert invuln_ko == 59, invuln_ko
    robot_ko = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="head", raw_hit=100, ac=14, is_ko=True, no_knock=True)
    robot_kd = v32_throw_zone_chance(d=7, st=7, pe=5, sk=102, pid=320, zone="head", raw_hit=100, ac=14, is_kd=True, no_knock=True)
    assert robot_ko == 59 and robot_kd == 59, (robot_ko, robot_kd)

    # P1-15 exact audit counterexample: PID 45, ST 5, Throw 80, d=11, AG 5 vs 9, raw_head=28, PE 8, AC<=15, soft=10, pen=3
    ce_stand = v32_throw_zone_chance(d=11, st=5, pe=8, sk=80, pid=45, zone="head", raw_hit=28, ac=15, ag_a=5, ag_t=9)
    ce_kd = v32_throw_zone_chance(d=11, st=5, pe=8, sk=80, pid=45, zone="head", raw_hit=28, ac=15, ag_a=5, ag_t=9, is_kd=True)
    ce_ko = v32_throw_zone_chance(d=11, st=5, pe=8, sk=80, pid=45, zone="head", raw_hit=28, ac=15, ag_a=5, ag_t=9, is_ko=True)
    assert ce_stand == 25 and ce_kd == 25 and ce_ko == 25, (ce_stand, ce_kd, ce_ko)
    assert ce_ko >= ce_kd >= ce_stand

    # Exhaustive non-human grid: AG_a, AG_t in [1..10] x d in [1..30]
    checked = 0
    for ag_a in range(1, 11):
        for ag_t in range(1, 11):
            for dist in range(1, 31):
                hs = v32_throw_zone_chance(d=dist, st=10, pe=8, sk=80, pid=45, zone="head", raw_hit=28, ac=15, ag_a=ag_a, ag_t=ag_t, anatomy=False)
                hkd = v32_throw_zone_chance(d=dist, st=10, pe=8, sk=80, pid=45, zone="head", raw_hit=28, ac=15, ag_a=ag_a, ag_t=ag_t, anatomy=False, is_kd=True)
                hko = v32_throw_zone_chance(d=dist, st=10, pe=8, sk=80, pid=45, zone="head", raw_hit=28, ac=15, ag_a=ag_a, ag_t=ag_t, anatomy=False, is_ko=True)
                assert hko >= hkd >= hs, (ag_a, ag_t, dist, hs, hkd, hko)
                checked += 1
    print(f"PASS: FIX-210 gecko A#8={a8}%, A#9(KO)={a9_ko}%, KD={a9_kd}%, eyes={eyes_s}/{eyes_kd}/{eyes_ko}%, PID45(S/KD/KO)={ce_stand}/{ce_kd}/{ce_ko}%, grid={checked}")


def test_ai_guards() -> None:
    # Ordinary knives: NPC cannot throw last copy; player keeps full freedom; 2+ allowed
    for kpid in ORDINARY_KNIVES:
        assert ai_can_use_throw(is_dude=False, orig_can_use=1, attack_mode=ATTACK_MODE_THROW, pid=kpid, pid_count=1, has_other_weapon=True) == 0
        assert ai_can_use_throw(is_dude=False, orig_can_use=1, attack_mode=ATTACK_MODE_THROW, pid=kpid, pid_count=2, has_other_weapon=False) == 1
        assert ai_can_use_throw(is_dude=False, orig_can_use=1, attack_mode=ATTACK_MODE_THRUST, pid=kpid, pid_count=1, has_other_weapon=False) == 1
        assert ai_can_use_throw(is_dude=True, orig_can_use=1, attack_mode=ATTACK_MODE_THROW, pid=kpid, pid_count=1, has_other_weapon=False) == 1
        # Never override native denial (orig_can_use == 0)
        assert ai_can_use_throw(is_dude=False, orig_can_use=0, attack_mode=ATTACK_MODE_THROW, pid=kpid, pid_count=5, has_other_weapon=True) == 0
    # Dual-role spears/hatchets: block last copy only if no backup weapon
    for dpid in DUAL_ROLE_THROWS:
        assert ai_can_use_throw(is_dude=False, orig_can_use=1, attack_mode=ATTACK_MODE_THROW, pid=dpid, pid_count=1, has_other_weapon=False) == 0
        assert ai_can_use_throw(is_dude=False, orig_can_use=1, attack_mode=ATTACK_MODE_THROW, pid=dpid, pid_count=1, has_other_weapon=True) == 1
        assert ai_can_use_throw(is_dude=False, orig_can_use=1, attack_mode=ATTACK_MODE_THROW, pid=dpid, pid_count=2, has_other_weapon=False) == 1
    # ClassicCombat=1 disables AI guard
    assert ai_can_use_throw(is_dude=False, orig_can_use=1, attack_mode=ATTACK_MODE_THROW, pid=4, pid_count=1, has_other_weapon=False, classic_combat=True) == 1
    print("PASS: AI throwing guards (HOOK_CANUSEWEAPON semantics)")


def test_source_invariants(gameplay_dir=None) -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    cb_ssl = (root / "standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl").read_text(encoding="utf-8", errors="replace")
    ai_ssl = (root / "standalone_mods/combat_ballistics/scripts/gl_pbs_ai.ssl").read_text(encoding="utf-8", errors="replace")
    ini = (root / "standalone_mods/combat_ballistics/combat_ballistics.ini").read_text(encoding="utf-8", errors="replace")

    assert "[ThrowingV1]" in ini and "Enabled=1" in ini and "AiGuards=1" in ini and "MinDamagePct=25" in ini
    # Verify our ThrowingV1 blocks do not reference arg12 (pre-existing lines 374/910/991 untouched)
    tv1_start = cb_ssl.index("procedure tv1_init begin")
    tv1_end = cb_ssl.index("procedure v32_lerp")
    assert "get_sfall_arg_at(12)" not in cb_ssl[tv1_start:tv1_end], "Forbidden arg12 in tv1_* procs"
    cd_start = cb_ssl.index("procedure combatdamage_falloff_handler begin")
    cd_end = cb_ssl.index("if (cfg_sg_enabled == 0) then return;", cd_start)
    assert "get_sfall_arg_at(12)" not in cb_ssl[cd_start:cd_end] and "arg12" not in cb_ssl[cd_start:cd_end], "Forbidden arg12 in ThrowingV1 damage block"
    assert "HOOK_CANUSEWEAPON" in ai_ssl
    assert "orig_can_use == 0" in ai_ssl
    assert "ClassicCombat" in cb_ssl and "tv1_init" in cb_ssl
    # P1-09, P1-11, P1-12, P1-13 Option B, P1-15, P1-16 source invariants
    assert "event_type == 2 and not loaded_in_combat and critter != 0 and critter == cb_turn" in cb_ssl
    assert "procedure cb_no_knock_target" in cb_ssl and "CR_BODY_ROBOTIC" in cb_ssl and "CFLG_NOLIMBS" in cb_ssl
    assert "v32_max(raw_base, r2_zone_raw(raw_base, ag_a - ag_t, pen, d, blind, 1, 0))" in cb_ssl
    assert "variable tv1_base := sfall_func1(\"get_sfall_return\", 0) if (prior_count > 0) else amountTarget;" in cb_ssl
    assert "procedure is_alt_weapon_usable" in ai_ssl and "has_reserve_ammo_for_weapon" in ai_ssl
    assert "bestweapon_ap(weapon1) <= 0 or bestweapon_ap(weapon2) <= 0" in ai_ssl
    assert not re.search(r"write_(byte|short|int)\s*\(\s*0x4", cb_ssl), "Forbidden raw x86 write"
    assert not re.search(r"write_(byte|short|int)\s*\(\s*0x4", ai_ssl), "Forbidden raw x86 write"

    # P2-03: Verify compiled INT artifacts inside live combat_ballistics.dat + dist mirror + VFS order awareness.
    sys.path.insert(0, str(root / "tools"))
    import engine_full_audit as efa
    from _uwe_paths import resolve_gameplay_dir
    import hashlib
    gp_mods = resolve_gameplay_dir(gameplay_dir) / "mods"
    live_dat = gp_mods / "combat_ballistics.dat"
    dist_dat = root / "standalone_mods/combat_ballistics/dist/combat_ballistics.dat"
    assert live_dat.is_file(), f"Missing live DAT: {live_dat}"
    live_bytes = live_dat.read_bytes()
    d = efa.read_dat2_directory(str(live_dat))
    assert len(d) == 22, f"Expected 22 entries in combat_ballistics.dat, got {len(d)}"
    for rel_int in (
        r"scripts\gl_combat_ballistics.int",
        r"scripts\gl_uwe_range.int",
        r"scripts\gl_pbs_ai.int",
    ):
        disk_int = root / "standalone_mods/combat_ballistics" / rel_int.replace("\\", "/")
        dat_int = efa.extract_dat2_file(d[rel_int.lower()])
        assert dat_int == disk_int.read_bytes(), f"{rel_int} in DAT differs from disk!"
        # Compiled bytecode size sanity + real string-table markers
        assert len(dat_int) > 10000 and dat_int[:4] != b"\x00\x00\x00\x00"
    cb_int = efa.extract_dat2_file(d[r"scripts\gl_combat_ballistics.int"])
    assert b"BaseChance" in cb_int and b"Initiative|MaxChance" in cb_int, "FIX-216 missing in compiled INT!"
    assert b"ThrowingV1|Enabled" in cb_int, "ThrowingV1 missing in compiled INT!"
    ai_int = efa.extract_dat2_file(d[r"scripts\gl_pbs_ai.int"])
    assert b"ecco_config\\combat.ini|AMMOCOST|" in ai_int, "P1-11 AMMOCOST check missing in compiled AI INT!"
    mods_order = (gp_mods / "mods_order.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    active = [ln.strip().lower() for ln in mods_order if ln.strip() and not ln.strip().startswith(";")]
    vfs_state = "ACTIVE" if "combat_ballistics.dat" in active else "COMMENTED_OUT_IN_MODS_ORDER"
    assert dist_dat.is_file(), (
        f"Live DAT OK ({hashlib.sha256(live_bytes).hexdigest()[:12]}, 22 entries, VFS={vfs_state}), "
        f"but dist mirror is missing: {dist_dat} (do not fake PASS when dist mirror is absent)"
    )
    assert live_bytes == dist_dat.read_bytes(), "Live and dist combat_ballistics.dat differ!"
    print(f"PASS: compiled INTs, DAT mirror ({hashlib.sha256(live_bytes).hexdigest()[:12]}), 22 entries, VFS={vfs_state}")


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Verify UWE throwing ballistics and DAT artifacts")
    parser.add_argument("--gameplay", default=None, help="Explicit Fallout2_Gameplay directory")
    args = parser.parse_args()
    test_spear_3010_pairs()
    test_exact_scenarios()
    test_fix210_gecko()
    test_ai_guards()
    test_source_invariants(args.gameplay)
    print("ALL THROWING BALLISTICS TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
