#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Independent Mathematical & Balance Arbitration Script for Fallout 2: UWE 2026
Compares:
  1. Current live FIX-195/196 (local RC195 + hotfix 62d321bac98f)
  2. Previous Antigravity Draft (§9 of PATCH_1_1_2_PLAN.md)
  3. GPT Codex Model (uwe_aim_math.h / Antigravity-UWE-1.1.2.html)
  4. New Synthesized Model: UWE-Bal-V3 (fixes flaws of BOTH drafts)

Saves CSVs, stress-test matrix, DPT/OD economy, and SVG comparison charts
into C:\AI\Fallout2_Ultimate_Research\Agent_Bridge\Balance_Master_2026\Ballistics_Final_Arbitration\
Does NOT touch any game files.
"""
import csv, math, pathlib, struct, zlib

OUT = pathlib.Path(r"C:\AI\Fallout2_Ultimate_Research\Agent_Bridge\Balance_Master_2026\Ballistics_Final_Arbitration")
CHARTS = OUT / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

def clip(x, lo=0, hi=95):
    return hi if x > hi else (lo if x < lo else x)

def lerp(x, a, b, l, r):
    return (l * (b - x) + r * (x - a) + (b - a) // 2) // (b - a)

ANCHORS = [1, 5, 9, 13, 17, 25, 41]

def interp_curve(d, pts):
    if d <= ANCHORS[0]:
        return pts[0]
    for i in range(1, len(ANCHORS)):
        if d <= ANCHORS[i]:
            return lerp(d, ANCHORS[i-1], ANCHORS[i], pts[i-1], pts[i])
    return pts[-1]

# Weapon catalog (verified via items.lst in active VFS C:\AI\Fallout2_Ultimate\Fallout2_Gameplay)
# Fields: pid, name, role_v3, role_gpt, role_old, rng, ap, dmg_min, dmg_max, dmg_type, perk, ammo_pid, ac_mod, dr_mod, mult, div, mag, anim, is_2h, is_melee
WEAPONS = [
    dict(pid=0,   name="Кулак",                role="melee", gpt="melee", old="melee", rng=1,  ap=3, dmin=1,  dmax=3,  dt=0, perk=-1, ammo=0,   ac=0,   dr=0,   dm=1, dd=1, mag=0,  anim=0, melee=True),
    dict(pid=4,   name="Нож",                  role="melee", gpt="melee", old="melee", rng=1,  ap=3, dmin=1,  dmax=6,  dt=0, perk=-1, ammo=0,   ac=0,   dr=0,   dm=1, dd=1, mag=0,  anim=1, melee=True),
    dict(pid=7,   name="Копьё (укол)",         role="melee", gpt="melee", old="melee", rng=2,  ap=4, dmin=3,  dmax=10, dt=0, perk=-1, ammo=0,   ac=0,   dr=-20, dm=1, dd=1, mag=0,  anim=4, melee=True),
    dict(pid=45,  name="Метательный нож",      role="throw", gpt="throw", old="throw", rng=22, ap=5, dmin=8,  dmax=12, dt=0, perk=-1, ammo=0,   ac=0,   dr=-20, dm=1, dd=1, mag=0,  anim=1, melee=False, is_throw=True),
    dict(pid=8,   name="Пистолет 10 мм",       role="hand",  gpt="hand",  old="hand",  rng=18, ap=4, dmin=5,  dmax=10, dt=0, perk=-1, ammo=29,  ac=0,   dr=10,  dm=3, dd=2, mag=10, anim=5, melee=False),
    dict(pid=241, name=".223 Pistol",          role="hand",  gpt="hand",  old="hand",  rng=25, ap=5, dmin=24, dmax=32, dt=0, perk=61, ammo=34,  ac=0,   dr=-10, dm=1, dd=1, mag=5,  anim=5, melee=False),
    dict(pid=394, name="PPK12 Gauss Pistol",   role="hand",  gpt="hand",  old="hand",  rng=30, ap=4, dmin=24, dmax=34, dt=0, perk=-1, ammo=358, ac=-20, dr=-50, dm=1, dd=1, mag=10, anim=5, melee=False),
    dict(pid=16,  name="Лазерный пистолет",    role="hand",  gpt="hand",  old="hand",  rng=30, ap=4, dmin=10, dmax=22, dt=1, perk=59, ammo=38,  ac=0,   dr=-10, dm=1, dd=1, mag=12, anim=5, melee=False),
    dict(pid=9,   name="ПП 10 мм (один.)",    role="smg",   gpt="smg",   old="hand",  rng=25, ap=5, dmin=7,  dmax=12, dt=0, perk=-1, ammo=29,  ac=0,   dr=10,  dm=3, dd=2, mag=24, anim=6, melee=False),
    dict(pid=283, name="Tommy Gun (один.)",   role="smg",   gpt="smg",   old="long",  rng=32, ap=5, dmin=9,  dmax=20, dt=0, perk=-1, ammo=357, ac=0,   dr=0,   dm=1, dd=1, mag=50, anim=8, melee=False),
    dict(pid=94,  name="Дробовик (картечь 95)",role="buck",  gpt="buck",  old="buck",  rng=24, ap=5, dmin=14, dmax=26, dt=0, perk=-1, ammo=95,  ac=-20, dr=20,  dm=5, dd=4, mag=2,  anim=7, melee=False),
    dict(pid=94,  name="Дробовик (жекан 614)", role="slug",  gpt="slug",  old="buck",  rng=24, ap=5, dmin=14, dmax=26, dt=0, perk=-1, ammo=614, ac=0,   dr=-20, dm=1, dd=1, mag=2,  anim=7, melee=False),
    dict(pid=242, name="Combat Shotgun (95)",  role="buck",  gpt="buck",  old="buck",  rng=26, ap=5, dmin=14, dmax=26, dt=0, perk=-1, ammo=95,  ac=-20, dr=20,  dm=5, dd=4, mag=9,  anim=7, melee=False),
    dict(pid=268, name="H&K CAWS (614)",       role="slug",  gpt="slug",  old="buck",  rng=28, ap=5, dmin=20, dmax=34, dt=0, perk=-1, ammo=614, ac=0,   dr=-20, dm=1, dd=1, mag=9,  anim=7, melee=False),
    dict(pid=10,  name="Hunting Rifle",        role="long",  gpt="long",  old="long",  rng=40, ap=5, dmin=12, dmax=20, dt=0, perk=58, ammo=34,  ac=0,   dr=-10, dm=1, dd=1, mag=10, anim=13,melee=False),
    dict(pid=23,  name="Assault Rifle (один.)",role="long", gpt="long",  old="long",  rng=40, ap=5, dmin=10, dmax=16, dt=0, perk=58, ammo=35,  ac=0,   dr=5,   dm=4, dd=3, mag=24, anim=7, melee=False),
    dict(pid=351, name="FN FAL (один.)",       role="long",  gpt="long",  old="long",  rng=40, ap=5, dmin=18, dmax=26, dt=0, perk=-1, ammo=363, ac=0,   dr=-10, dm=1, dd=1, mag=20, anim=7, melee=False),
    dict(pid=403, name="FN FAL Night Sight",   role="long",  gpt="long",  old="long",  rng=40, ap=5, dmin=18, dmax=26, dt=0, perk=66, ammo=363, ac=0,   dr=-10, dm=1, dd=1, mag=20, anim=7, melee=False),
    dict(pid=118, name="Laser Rifle",          role="long",  gpt="long",  old="long",  rng=45, ap=5, dmin=30, dmax=50, dt=1, perk=58, ammo=39,  ac=0,   dr=-10, dm=1, dd=1, mag=12, anim=7, melee=False),
    dict(pid=233, name="Turbo Plasma Rifle",   role="long",  gpt="long",  old="long",  rng=35, ap=4, dmin=35, dmax=65, dt=3, perk=58, ammo=39,  ac=0,   dr=-10, dm=1, dd=1, mag=30, anim=8, melee=False),
    dict(pid=392, name="M72 Gauss Rifle",      role="long",  gpt="long",  old="long",  rng=50, ap=5, dmin=34, dmax=46, dt=0, perk=58, ammo=358, ac=-20, dr=-50, dm=1, dd=1, mag=10, anim=8, melee=False),
    dict(pid=643, name="Cowboy Repeater",      role="long",  gpt="long",  old="long",  rng=30, ap=5, dmin=16, dmax=24, dt=0, perk=59, ammo=111, ac=0,   dr=-20, dm=1, dd=1, mag=12, anim=7, melee=False),
    dict(pid=287, name="Scoped Hunting Rifle", role="scope", gpt="scope", old="scope", rng=40, ap=5, dmin=12, dmax=20, dt=0, perk=64, ammo=34,  ac=0,   dr=-10, dm=1, dd=1, mag=10, anim=13,melee=False),
    dict(pid=143, name="Sniper Rifle",         role="scope", gpt="scope", old="scope", rng=50, ap=6, dmin=28, dmax=38, dt=0, perk=64, ammo=363, ac=0,   dr=-10, dm=1, dd=1, mag=6,  anim=13,melee=False),
    dict(pid=350, name="Bozar (UWE single)",   role="bozar", gpt="bozar", old="heavy", rng=40, ap=6, dmin=55, dmax=90, dt=0, perk=64, ammo=610, ac=0,   dr=-20, dm=1, dd=1, mag=5,  anim=9, melee=False),
    dict(pid=355, name="LSW (один.)",          role="heavy", gpt="heavy", old="heavy", rng=40, ap=5, dmin=16, dmax=26, dt=0, perk=58, ammo=34,  ac=0,   dr=-10, dm=1, dd=1, mag=40, anim=9, melee=False),
    dict(pid=387, name="M60 (один.)",          role="heavy", gpt="heavy", old="heavy", rng=40, ap=5, dmin=22, dmax=30, dt=0, perk=-1, ammo=363, ac=0,   dr=-10, dm=1, dd=1, mag=100,anim=9, melee=False),
]

# Zone indices: 0=Eyes, 1=Head, 2=Arms, 3=Legs, 4=Groin, 5=Torso
ZONE_PEN = [-60, -40, -30, -20, -30, 0]
ZONE_NAME = ["Глаза", "Голова", "Руки", "Ноги", "Пах", "Торс"]

# GPT eye base curves (anchors: 1, 5, 9, 13, 17, 25, 41)
GPT_E = {
    "melee": [68, 48, 28, 8,  2,  2,  2],
    "throw": [42, 32, 16, 6,  2,  2,  2],
    "hand":  [60, 40, 24, 12, 6,  2,  2],
    "smg":   [52, 36, 20, 10, 5,  2,  2],
    "buck":  [40, 24, 8,  3,  2,  2,  2],
    "slug":  [46, 40, 30, 20, 12, 4,  2],
    "long":  [24, 40, 44, 38, 30, 14, 2],
    "scope": [8,  24, 44, 56, 56, 40, 8],
    "heavy": [16, 28, 34, 30, 22, 10, 2],
    "bozar": [8,  20, 36, 48, 48, 32, 6],
}
GPT_H = { # (torso_d1, aimed_d1)
    "melee": (0, 0), "throw": (0, 0), "hand": (0, 0), "smg": (0, 0),
    "buck": (0, 0), "slug": (0, 0),
    "long": (4, 8), "scope": (4, 16), "heavy": (12, 24), "bozar": (12, 24),
}

# UWE-Bal-V3 (Synthesized model fixing flaws of BOTH Antigravity & GPT!)
# Key improvements:
#   1. Balanced optical ceiling: SCOPE peaks at 48% (d=13..17), BOZAR at 42%, LONG at 42% (d=9) -> gap 6-10 pp instead of 18 pp!
#   2. Smooth optical range_mod that starts at +8 (d=1) -> +56 (d=16), NOT +44 (d=1) which inflated torso to 91% at Skill 80%!
#   3. Separate KO (unconscious) handling removal & motionless execution floor -> NO absurd 10% point-blank sniper KO!
#   4. Keeps small AG-difference bonus (ag_a - ag_t, clamped -4..+4) for aimed shots (dropped by GPT).
#   5. Applies handling BEFORE 95 clamp so master skill > 120% genuinely offsets CQB clumsiness.
#   6. Relative mastery tail from 210% -> 300% (+0..+6% multiplicative) so late-game progression never hits a dead wall.
#   7. 2% lucky eye floor everywhere (agreeing with GPT's cumulative probability math).
V3_E = {
    "melee": [68, 48, 28, 8,  2,  2,  2],
    "throw": [40, 30, 15, 6,  2,  2,  2],
    "hand":  [58, 40, 24, 12, 6,  2,  2],
    "smg":   [50, 34, 19, 9,  4,  2,  2],
    "buck":  [40, 24, 9,  3,  2,  2,  2],
    "slug":  [46, 38, 28, 19, 11, 4,  2],
    "long":  [28, 40, 42, 37, 29, 14, 3],
    "scope": [14, 28, 42, 48, 48, 36, 10],
    "heavy": [18, 28, 33, 29, 21, 10, 2],
    "bozar": [10, 22, 34, 42, 42, 28, 6],
}
# CQB handling penalty (torso_d1, aimed_d1) smoothed with (5-d)/4 for d=1..4; ZERO at d>=5
V3_H = {
    "melee": (0, 0), "throw": (0, 0), "hand": (0, 0), "smg": (0, 0),
    "buck": (0, 0), "slug": (0, 0),
    "long": (4, 10), "scope": (10, 18), "heavy": (12, 22), "bozar": (14, 24),
}
# Motionless KO point-blank execution ceiling (d=1) — smoothly fades with distance
V3_KO_EXEC = {
    "melee": 82, "throw": 58, "hand": 76, "smg": 68, "buck": 64, "slug": 68,
    "long": 66, "scope": 58, "heavy": 56, "bozar": 52,
}

def engine_range_mod(w, d, pe, mode="native", blind=False):
    if w["melee"]:
        return 0
    if w["perk"] == 64: # scope_range
        if mode == "native":
            r = -4 * (d + 8) if d < 8 else min(8 * pe, 4 * (5 * (pe - 2) - d))
        elif mode == "gpt":
            r = min(8 * pe, 8 * (pe - 2) - 4 * d + min(5 * (d - 1), 12 * max(0, pe - 2)))
        else: # v3 smooth scope: starts at +8 (d=1, PE=8) instead of +44! No +80pp torso jump!
            base_low = 8 * max(0, pe - 7) # +8 at PE=8, 0 at PE=7
            target = min(8 * pe, 4 * (5 * (pe - 2) - d))
            if d <= 16:
                # Linearly ramp from base_low at d=1 up to 8*pe at d=16 (or target if smaller)
                ramp = base_low + ((8 * pe - base_low) * (d - 1) + 7) // 15
                r = min(target, ramp)
            else:
                r = target
    elif w["perk"] == 58: # long_range
        r = min(8 * pe, 4 * (4 * (pe - 2) - d))
    else:
        r = min(8 * pe, 4 * (2 * (pe - 2) - d))
    if blind and r < 0:
        r *= 3
    return r

def native_tohit(w, d, skill, pe, state, zone, ac=15, st=8, ag_diff=0, light_pen=0, blind=False, sharp=0, r_mode="native"):
    # state: 0=STAND, 1=KD, 2=KO
    peff = pe + 2 * sharp
    rm = engine_range_mod(w, d, peff, r_mode, blind)
    acc = 20 if w["perk"] == 59 else 0
    ac_eff = max(0, ac + w["ac"])
    zp = ZONE_PEN[zone] // (2 if w["melee"] else 1)
    st_pen = 20 * max(0, 5 - st) if (w["pid"] in (143, 350, 355, 387) and st < 6) else 0
    prone_bon = 40 if state in (1, 2) else 0
    bl_pen = 25 if blind else 0
    return skill + rm + acc - ac_eff + zp + prone_bon - light_pen - st_pen - bl_pen

def model_fix196(w, d, skill, pe, state, zone, ac=15, **kw):
    if d > w["rng"]: return None
    raw = native_tohit(w, d, skill, pe, state, zone, ac=ac, r_mode="native", **kw)
    near = -30 if (d == 1 and w["anim"] in (7,8,9,10,13) and w["pid"] not in (385,11,400)) else 0
    eye = (zone == 0)
    tor = (zone == 5)
    c = w["old"]
    if tor:
        return clip(raw + near)
    aa = clip(int((skill - 100) / 25), -2, 4) + (pe - 6) + clip(kw.get("ag_diff", 0), -4, 4)
    k_map = {"hand":(8,2),"buck":(6,3),"scope":(22,1),"heavy":(18,1),"long":(16,1),"throw":(7,3),"melee":(2,0)}
    k, b = k_map[c]
    e = max(0, (d - k) * b)
    j = e // 2
    if eye:
        cap = (72 if d==1 else 55 if d==2 else 0) if c=="melee" else (52-12*(d-1) if c=="hand" and d<=3 else 52-12*(d-1) if c=="buck" and d<=2 else 52 if c=="long" and d==1 else 0)
    elif zone == 1: cap = max(32, (88 if c=="scope" else 82 if c=="heavy" else 84) - j)
    elif zone == 2: cap = max(40, 88 - j)
    elif zone == 3: cap = max(48, 92 - j)
    else: cap = max(18, 76 - e)
    delta = [aa - 4*(d-1), aa - e, 6 + aa - e, 8 + aa - e, 4 + aa - 2*e, 0][zone]
    lo = (5 if (d<=3 or c=="melee") else 2) if eye else 0
    if state in (1, 2):
        if c == "melee":
            bon, mn, ec = (35,25,90) if d==1 else ((25,15,75) if d==2 else (0,0,0))
        elif c == "throw":
            bon, mn, ec = (20,10,50) if d<=3 else (10,0,10)
        elif d <= 3:
            bon, mn, ec = 25, [0,20,15,10][d], [0,75,65,50][d]
        elif d <= 10:
            bon, mn, ec = 15, 5, (25 if d<=6 else 15)
        else:
            bon, mn, ec = 10, (3 if eye else 0), (10 if d<=16 else 5)
        delta += bon
        lo = max(lo, mn)
        if eye: cap = max(cap, ec)
        elif bon and not (c=="throw" and d>3):
            cap = max(cap, (90 if d<=10 else 88) if (zone==1 and not w["melee"] and c!="throw" and d>3) else 95)
    x = clip(min(raw + near + delta, max(lo, cap)))
    # CQB FIX-193
    if c == "heavy" and d <= 2: pen = 30 if d==1 else 14
    elif c in ("long", "scope") and d <= 2: pen = 16 if d==1 else 4
    else: pen = 0
    if pen and x > 15:
        x = max(15, x - pen)
    return max(lo, x)

def model_gpt(w, d, skill, pe, state, zone, ac=15, **kw):
    if d > w["rng"]: return None
    raw = native_tohit(w, d, skill, pe, state, zone, ac=ac, r_mode="gpt", **kw)
    c = w["gpt"]
    tor = (zone == 5)
    eye = (zone == 0)
    h1 = GPT_H[c][0 if tor else 1]
    h = (h1 * max(0, 5 - d)) // 4
    # Exact reproduction of uwe_aim_math.h L122 & L138 (note clip BEFORE subtracting h!)
    if not tor and state == 1:
        raw -= 24
    if tor:
        return max(0, clip(raw) - h)
    e = interp_curve(d, GPT_E[c])
    q = clip((skill + 10) // 2 + (0 if c=="melee" else 2 * (pe - 8)), 40, 100)
    extra = min(22, (2 * e) // 3) if state == 2 else (min(8, e // 4) if state == 1 else 0)
    if eye:
        cap = (e * q) // 100 + extra
    else:
        base = (2 * e) // 3 + extra
        cap = [0, min(90, 42+base), min(93, 50+base), min(95, 54+base), min(88, 38+base)][zone]
    res = clip(clip(raw) - h, 0, min(cap, 95))
    return max(2 if eye else 0, res)

def model_v3(w, d, skill, pe, state, zone, ac=15, **kw):
    if d > w["rng"]: return None
    raw = native_tohit(w, d, skill, pe, state, zone, ac=ac, r_mode="v3", **kw)
    c = w["role"]
    tor = (zone == 5)
    eye = (zone == 0)
    h1 = V3_H[c][0 if tor else 1]
    # KO removes close-range clumsiness (target is unconscious/motionless on the ground!)
    h_scale = 0 if (state == 2 and d <= 3) else 1
    h = ((h1 * max(0, 5 - d)) // 4) * h_scale
    if tor:
        return clip(raw - h) # Fix order: apply handling BEFORE 95 clamp!
    # Keep AG-difference bonus from old aa (clamped -4..+4)
    ag_bon = clip(kw.get("ag_diff", 0), -4, 4)
    raw += ag_bon
    # State raw adjustment: engine already gives +40 for KD & KO; pull KD down to +16 total
    if state == 1:
        raw -= 24
    # Mastery Q: reaches 100% at skill=210 (PE=8), plus multiplicative +0..+6% tail from 210..300%
    q_base = 50 + ((skill - 90) * 5) // 12 + (0 if c=="melee" else 2 * (pe - 8))
    q = clip(q_base, 40, 100)
    tail_pct = clip((skill - 210) // 15, 0, 6) if skill > 210 else 0
    e = interp_curve(d, V3_E[c])
    # KO point-blank execution override (smoothly blended across d=1..6 so no jump!)
    if state == 2:
        exec_pt = V3_KO_EXEC[c]
        if d <= 6:
            ko_cap_floor = lerp(d, 1, 6, exec_pt, max(e, exec_pt // 2))
        else:
            ko_cap_floor = min(95, e + min(22, (2 * e) // 3))
        extra = min(22, (2 * e) // 3)
    elif state == 1:
        ko_cap_floor = 0
        extra = min(10, e // 3)
    else:
        ko_cap_floor = 0
        extra = 0
    if eye:
        cap = (e * q) // 100 + extra
        cap = (cap * (100 + tail_pct)) // 100
        if state == 2 and ko_cap_floor > cap:
            # KO execution also scales gently with skill (never free 76% at 50% skill)
            cap = (ko_cap_floor * clip(q + 20, 65, 100)) // 100
    else:
        base = (2 * e) // 3 + extra
        cap = [0, min(90, 44+base), min(93, 52+base), min(95, 56+base), min(88, 40+base)][zone]
        cap = (cap * (100 + tail_pct)) // 100
        if state == 2 and d <= 3:
            cap = max(cap, 80 if zone==1 else 90)
    res = clip(raw - h, 0, min(cap, 95))
    return max(2 if eye else 0, res)

def model_ag_old(w, d, skill, pe, state, zone, ac=15, **kw):
    # Previous Antigravity §9 (standing eye caps only, for clean comparison)
    if d > w["rng"] or zone != 0 or state != 0: return None
    c = w["role"]
    if c in ("heavy", "bozar"): return None
    tbl = {
        "melee": [70, 55],
        "throw": [35, 25, 12, 5, 2, 2],
        "hand":  [55, 40, 22, 10, 3, 2],
        "smg":   [48, 36, 18, 8,  2, 2],
        "buck":  [50, 32, 12, 3,  2, 2],
        "slug":  [50, 32, 20, 3,  2, 2],
        "long":  [40, 44, 34, 22, 10, 3],
        "scope": [20, 30, 40, 44, 24, 12],
    }[c]
    cuts = [1, 2] if c=="melee" else [1, 4, 8, 14, 22, 99]
    idx = next((i for i, v in enumerate(cuts) if d <= v), len(tbl)-1)
    cap = tbl[idx] + clip((skill - 100) // 15, 0, 8)
    raw = native_tohit(w, d, skill, pe, state, zone, ac=ac, r_mode="native", **kw)
    return max(3 if d<=3 else 2, min(raw, cap))

# 1. Generate full arbitration_grid.csv (all distances 1..25 + 30/35/40)
grid_dists = [1,2,3,5,8,12,16,22]
rows = []
for w in WEAPONS:
    for z in [0, 1, 2, 3, 4, 5]:
        for st_i, st_n in [(0,"STAND"), (1,"KD"), (2,"KO")]:
            for pe in [7, 8]:
                for sk in [80, 130, 190]:
                    for m_name, fn in [("FIX196", model_fix196), ("GPT", model_gpt), ("V3", model_v3)]:
                        vals = [fn(w, d, sk, pe, st_i, z) for d in grid_dists]
                        rows.append([w["pid"], w["name"], w["role"], ZONE_NAME[z], st_n, pe, sk, m_name] + ["" if v is None else v for v in vals])

with open(OUT / "arbitration_grid.csv", "w", newline="", encoding="utf-8-sig") as f:
    cw = csv.writer(f, delimiter=";")
    cw.writerow(["PID","Weapon","Role","Zone","State","PE","Skill","Model"] + [f"d={d}" for d in grid_dists])
    cw.writerows(rows)

# 2. Print key comparison metrics & max per-hex jumps
print("=== MAX PER-HEX JUMP (EVERY HEX 1..min(rng,30), EYES, SKILL=130/190, PE=8) ===")
for m_name, fn in [("FIX196", model_fix196), ("GPT", model_gpt), ("V3", model_v3)]:
    worst_stand = (0, "", 0, 0, 0)
    worst_ko = (0, "", 0, 0, 0)
    for w in WEAPONS:
        maxd = min(w["rng"], 30)
        for sk in [130, 190]:
            for d in range(1, maxd):
                a, b = fn(w, d, sk, 8, 0, 0), fn(w, d+1, sk, 8, 0, 0)
                if a is not None and b is not None and abs(b - a) > worst_stand[0]:
                    worst_stand = (abs(b-a), w["name"], d, a, b)
                a2, b2 = fn(w, d, sk, 8, 2, 0), fn(w, d+1, sk, 8, 2, 0)
                if a2 is not None and b2 is not None and abs(b2 - a2) > worst_ko[0]:
                    worst_ko = (abs(b2-a2), w["name"], d, a2, b2)
    print(f"  {m_name:<6} | STAND max jump: {worst_stand[0]:>2}pp ({worst_stand[1]} d={worst_stand[2]}->{worst_stand[2]+1}: {worst_stand[3]}->{worst_stand[4]}%) | KO max jump: {worst_ko[0]:>2}pp ({worst_ko[1]} d={worst_ko[2]}->{worst_ko[2]+1}: {worst_ko[3]}->{worst_ko[4]}%)")

# 3. Print Sniper 143 control table (Skill 80/130/190, PE=7/8, STAND/KD/KO, Eyes + Torso d=1)
sniper = next(w for w in WEAPONS if w["pid"] == 143)
print("\n=== SNIPER 143 EYES: GPT vs V3 vs FIX196 (PE=8) ===")
for sk in [80, 90, 130, 190, 250]:
    for st_i, st_n in [(0,"STAND"),(1,"KD"),(2,"KO")]:
        if sk in (90, 250) and st_i != 0: continue
        g = [model_gpt(sniper, d, sk, 8, st_i, 0) for d in grid_dists]
        v = [model_v3(sniper, d, sk, 8, st_i, 0) for d in grid_dists]
        f = [model_fix196(sniper, d, sk, 8, st_i, 0) for d in grid_dists]
        print(f"  SK={sk:>3} {st_n:<5} GPT: {g}")
        print(f"  SK={sk:>3} {st_n:<5} V3 : {v}")
        if sk in (80, 130, 190) and st_i == 0:
            print(f"  SK={sk:>3} {st_n:<5} 196: {f}")

print("\n=== SNIPER 143 TORSO d=1 (CHECK NOVICE 80%, PE=7) ===")
for sk in [80, 130, 190]:
    print(f"  SK={sk:>3} PE=7 d=1 TORSO -> FIX196={model_fix196(sniper,1,sk,7,0,5)}% | GPT={model_gpt(sniper,1,sk,7,0,5)}% | V3={model_v3(sniper,1,sk,7,0,5)}%")

# 4. Stress test matrix (Skill=50/90/220/250/300, PE=4/6/9/10, AC=0/25/40, dark, blind, ag_diff)
print("\n=== STRESS TESTS: SNIPER 143 (d=12, EYES, STAND) ===")
for label, kw in [
    ("Base SK=130 PE=8 AC=15", dict(skill=130, pe=8, ac=15)),
    ("SK=50 PE=8 AC=15",       dict(skill=50, pe=8, ac=15)),
    ("SK=90 PE=8 AC=15 (d=8)", dict(skill=90, pe=8, ac=15, d=8)),
    ("SK=220 PE=8 AC=15",      dict(skill=220, pe=8, ac=15)),
    ("SK=300 PE=8 AC=40 Dark", dict(skill=300, pe=8, ac=40, light_pen=40)),
    ("SK=130 PE=4 AC=15",      dict(skill=130, pe=4, ac=15)),
    ("SK=130 PE=10 AC=15",     dict(skill=130, pe=10, ac=15)),
    ("SK=130 PE=8 Dark(-40)",  dict(skill=130, pe=8, ac=15, light_pen=40)),
    ("SK=130 PE=8 Blind",      dict(skill=130, pe=8, ac=15, blind=True)),
    ("SK=130 PE=8 Sharp(+2PE)",dict(skill=130, pe=8, ac=15, sharp=1)),
    ("SK=130 PE=8 AG+3",       dict(skill=130, pe=8, ac=15, ag_diff=3)),
    ("SK=130 PE=8 AG-3",       dict(skill=130, pe=8, ac=15, ag_diff=-3)),
]:
    d = kw.pop("d", 12)
    sk = kw.pop("skill")
    pe = kw.pop("pe")
    ac = kw.pop("ac")
    print(f"  {label:<26} | GPT={model_gpt(sniper,d,sk,pe,0,0,ac=ac,**kw):>2}% | V3={model_v3(sniper,d,sk,pe,0,0,ac=ac,**kw):>2}%")

# 5. DPT (Expected Damage per Turn & per AP) against 3 armors (Light/Combat/Power)
# Accounts for: EcCo DT/DR (negative dr uses dt_mode_negative=1 -> dt + 0.1*dr*1.3), FIX-193 AimedNormalBonus (+30% cap 12 Head, +45% cap 15 Eyes at d=1 only),
# simplified expected crit mult (Lk=6, base 6% + zone bonus 40/60% for Head/Eyes)
ARMORS = [
    ("Light(Leather)", 2, 25),
    ("Mid(Combat)",    5, 40),
    ("Heavy(Power)",   12, 40),
]

def avg_dmg_after_armor(w, dt, dr, zone, d, model_name="V3", crit_table="B4"):
    base = (w["dmin"] + w["dmax"]) / 2.0
    # Shotgun 95 falloff (FIX-186)
    if w["ammo"] == 95:
        pct = 1.0 if d<=4 else (0.75 if d<=8 else (0.45 if d<=12 else (0.20 if d<=16 else 0.10)))
        base *= pct
    elif w["ammo"] == 614:
        pct = 1.0 if d<=10 else (0.75 if d<=16 else (0.50 if d<=22 else 0.25))
        base *= pct
    base *= w["dm"] / w["dd"]
    dr_adj = w["dr"]
    # EcCo linear DT reduction on negative DR_adjust (simplified)
    eff_dt = max(0.0, dt + (0.1 * dr_adj * 1.3 if dr_adj < 0 else 0.0))
    eff_dr = clip(dr + dr_adj, 0, 90)
    norm_dmg = max(0.0, (base - eff_dt) * (1.0 - eff_dr / 100.0))
    # FIX-193 AimedNormalBonus (head +30% cap 12, eyes +45% cap 15 at d=1 if cb_eye_limit/new > 0)
    if zone == 1 and not w["melee"]:
        norm_dmg += min(12.0, round(0.30 * norm_dmg))
    elif zone == 0 and d == 1:
        norm_dmg += min(15.0, round(0.45 * norm_dmg))
    # Expected crit probability & mult (approximate: Lk=6 base 6%, +zone_pen negated bonus)
    crit_p = 0.06 + (0.40 if zone==1 else 0.60 if zone==0 else 0.0)
    crit_p = min(0.95, crit_p)
    if zone == 0:
        cmult = 2.25
        cdmg = max(0.0, (base * cmult - 0.0) * (1.0 - eff_dr * 0.4 / 100.0)) # mostly bypass
    elif zone == 1:
        cmult = 2.0
        if crit_table == "B4":
            # ~10% extra bypass at mod 0 -> slightly higher expected dmg vs heavy armor
            cdmg = 0.7 * max(0.0, (base * cmult - eff_dt) * (1.0 - eff_dr / 100.0)) + 0.3 * (base * cmult)
        else:
            cdmg = max(0.0, (base * cmult - eff_dt) * (1.0 - eff_dr / 100.0))
    else:
        cmult = 1.5
        cdmg = max(0.0, (base * cmult - eff_dt) * (1.0 - eff_dr / 100.0))
    return (1 - crit_p) * norm_dmg + crit_p * cdmg

dpt_rows = []
for pid in [8, 394, 94, 10, 392, 143, 350]:
    w = next(x for x in WEAPONS if x["pid"] == pid and (pid != 94 or x["ammo"] == 95))
    for armor_name, dt, dr in ARMORS:
        for d in [1, 8, 16]:
            for zone in [5, 1, 0]: # Torso, Head, Eyes
                ap = w["ap"] + (0 if zone==5 else 1) # aimed costs +1 AP in FO2
                for m_name, fn in [("GPT", model_gpt), ("V3", model_v3)]:
                    p_hit = fn(w, d, 130, 8, 0, zone)
                    if p_hit is None: continue
                    dmg_hit = avg_dmg_after_armor(w, dt, dr, zone, d, m_name, "B4")
                    dpap = (p_hit / 100.0) * dmg_hit / ap
                    # Expected DPT at 10 AP (no reload amort)
                    shots_10 = 10 // ap
                    dpt_10 = shots_10 * (p_hit / 100.0) * dmg_hit
                    dpt_rows.append([w["name"], armor_name, d, ZONE_NAME[zone], m_name, ap, shots_10, p_hit, round(dmg_hit,1), round(dpap,2), round(dpt_10,1)])

with open(OUT / "dpt_economy.csv", "w", newline="", encoding="utf-8-sig") as f:
    cw = csv.writer(f, delimiter=";")
    cw.writerow(["Weapon","Armor","Dist","Zone","Model","AP","Shots10AP","HitPct","AvgDmgOnHit","DPAP","DPT10AP"])
    cw.writerows(dpt_rows)

# Print snapshot of DPT at 10 AP vs Mid(Combat) armor (Skill=130, PE=8)
print("\n=== DPT SNAPSHOT (10 AP, Mid Combat Armor, Skill=130, PE=8, B4) ===")
for r in dpt_rows:
    if r[1] == "Mid(Combat)" and r[4] == "V3" and r[3] in ("Торс","Глаза"):
        print(f"  {r[0]:<24} d={r[2]:>2} {r[3]:<5} | {r[6]}x{r[5]}AP | hit={r[7]:>2}% | dmg={r[8]:>5} | DPAP={r[9]:>5} | DPT={r[10]:>5}")

# 6. Generate 3 crisp vector SVG comparison charts
def write_svg_chart(path, title, series, dists):
    W, H, ML, MR, MT, MB = 860, 420, 62, 210, 52, 48
    pw, ph = W - ML - MR, H - MT - MB
    dmin, dmax = min(dists), max(dists)
    def sx(d): return ML + (d - dmin) / (dmax - dmin) * pw
    def sy(v): return MT + ph - (v / 100.0) * ph
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="background:#0f1419;font-family:Segoe UI,Arial,sans-serif">']
    out.append(f'<text x="{ML}" y="30" fill="#e6edf3" font-size="16" font-weight="600">{title}</text>')
    # grid
    for y in range(0, 101, 20):
        yy = sy(y)
        out.append(f'<line x1="{ML}" y1="{yy:.1f}" x2="{ML+pw}" y2="{yy:.1f}" stroke="#27313d" stroke-width="1"/>')
        out.append(f'<text x="{ML-10}" y="{yy+4:.1f}" fill="#8b949e" font-size="11" text-anchor="end">{y}%</text>')
    for d in [1, 5, 8, 12, 16, 20, 25]:
        if d <= dmax:
            xx = sx(d)
            out.append(f'<line x1="{xx:.1f}" y1="{MT}" x2="{xx:.1f}" y2="{MT+ph}" stroke="#1c242d" stroke-width="1"/>')
            out.append(f'<text x="{xx:.1f}" y="{MT+ph+18}" fill="#8b949e" font-size="11" text-anchor="middle">d={d}</text>')
    out.append(f'<text x="{ML+pw/2}" y="{H-10}" fill="#8b949e" font-size="12" text-anchor="middle">Дистанция (гексы)</text>')
    # series
    for idx, (label, color, dash, pts) in enumerate(series):
        coords = " ".join(f"{sx(d):.1f},{sy(v):.1f}" for d, v in pts if v is not None)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.4"{da} points="{coords}"/>')
        ly = MT + 18 + idx * 22
        out.append(f'<line x1="{ML+pw+16}" y1="{ly-4}" x2="{ML+pw+38}" y2="{ly-4}" stroke="{color}" stroke-width="2.6"{da}/>')
        out.append(f'<text x="{ML+pw+46}" y="{ly}" fill="#c9d1d9" font-size="12">{label}</text>')
    out.append('</svg>')
    path.write_text("\n".join(out), encoding="utf-8")

dd = list(range(1, 26))
write_svg_chart(
    CHARTS / "sniper_143_eyes_compare.svg",
    "Sniper Rifle 143 · Глаза (Стоит, SK=130%, PE=8, AC=15)",
    [
        ("FIX-196 (сейчас)",   "#f85149", "5,4", [(d, model_fix196(sniper,d,130,8,0,0)) for d in dd]),
        ("GPT (uwe_aim_math)", "#58a6ff", "",    [(d, model_gpt(sniper,d,130,8,0,0)) for d in dd]),
        ("UWE-Bal-V3 (итог)",  "#3fb950", "",    [(d, model_v3(sniper,d,130,8,0,0)) for d in dd]),
    ],
    dd
)
write_svg_chart(
    CHARTS / "sniper_143_ko_compare.svg",
    "Sniper Rifle 143 · Глаза по KO (Вырублен, SK=130%, PE=8, AC=15)",
    [
        ("FIX-196 (сейчас)",   "#f85149", "5,4", [(d, model_fix196(sniper,d,130,8,2,0)) for d in dd]),
        ("GPT (uwe_aim_math)", "#58a6ff", "",    [(d, model_gpt(sniper,d,130,8,2,0)) for d in dd]),
        ("UWE-Bal-V3 (итог)",  "#3fb950", "",    [(d, model_v3(sniper,d,130,8,2,0)) for d in dd]),
    ],
    dd
)
pistol = next(w for w in WEAPONS if w["pid"] == 8)
buck = next(w for w in WEAPONS if w["pid"] == 94 and w["ammo"] == 95)
slug = next(w for w in WEAPONS if w["pid"] == 94 and w["ammo"] == 614)
rifle = next(w for w in WEAPONS if w["pid"] == 10)
bozar = next(w for w in WEAPONS if w["pid"] == 350)
write_svg_chart(
    CHARTS / "v3_weapon_roles_eyes.svg",
    "UWE-Bal-V3 · Роли оружия в глаза (Стоит, SK=130%, PE=8, AC=15)",
    [
        ("Пистолет 10мм",  "#d29922", "", [(d, model_v3(pistol,d,130,8,0,0)) for d in range(1,19)]),
        ("Картечь 95",     "#f85149", "", [(d, model_v3(buck,d,130,8,0,0)) for d in range(1,25)]),
        ("Жекан 614",      "#db61a2", "", [(d, model_v3(slug,d,130,8,0,0)) for d in range(1,25)]),
        ("Hunting Rifle",  "#a371f7", "", [(d, model_v3(rifle,d,130,8,0,0)) for d in dd]),
        ("Sniper 143",     "#3fb950", "", [(d, model_v3(sniper,d,130,8,0,0)) for d in dd]),
        ("Bozar 350",      "#58a6ff", "", [(d, model_v3(bozar,d,130,8,0,0)) for d in dd]),
    ],
    dd
)
print(f"\nSAVED CSVs & 3 SVG charts to: {OUT}")