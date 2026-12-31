#!/usr/bin/env python3
"""Fallout 2 UWE: throwing matrix, 2026-12-30.

READ-ONLY simulation. This is a deterministic game-design sensitivity model,
NOT a native-engine emulator, live patch, or a recommendation about real weapons.
No external packages, filesystem reads, installation, or output files.

Facts frozen from Work_Sync p1/p2, THROWING_PROBLEM_REPORT_20261230_RU.md,
home effective PRO headers, and Work V3.2 SSL cap tables; proposals A/B/C
are separate scenarios, not claims about the concurrently edited source.
Run: python -B throwing_sim_dot.py [--csv | --crit-grid | --selftest]
All numeric fields labelled assumptions below may be changed via
--target-json or --settings-json (JSON text, not file path).
"""
from __future__ import annotations
from dataclasses import dataclass, replace, asdict
from itertools import product
from math import floor
from statistics import mean
import argparse
import csv
import json
import sys

DIST = (1, 3, 5, 7, 8, 10, 12, 14, 16, 20, 22, 25, 28)
STATES = ("stand", "KD", "KO")
ZONES = ("torso", "head", "eyes")
VARIANTS = ("work_v32", "proposal_ABC")
# Source bodypart modifiers and bonus sensitivity; direct called shots only.
BODY_PEN = {"torso": 0, "head": 40, "eyes": 60}
ZONE_CRIT = {"torso": 0, "head": 40, "eyes": 60,
             "groin": 30, "arm": 30, "leg": 20}
D_ANCHOR = (1,5,9,13,17,25,33,41,50)
G_ANCHOR = (1,50,80,90,130,160,190,210,250,300)
GAINS = (24,40,59,68,100,109,115,118,123,126)
# Work V3.2 v32_init / v32_lerp; integer SSL interpolation, scale=100.
CAP = {
    "MELEE":(64,48,32,15,5,2,2,2,2),
    "THROW":(46,38,26,15,8,2,2,2,2),
    "HAND":(56,45,33,21,13,5,2,2,2),
    "SMG":(49,39,28,17,10,3,2,2,2),
    "BUCK":(44,30,16,7,3,2,2,2,2),
    "SLUG":(48,42,33,24,16,6,2,2,2),
    "LONG":(25,38,47,48,44,31,16,6,2),
    "SCOPE":(18,30,42,49,53,45,26,10,3),
    "HEAVY":(16,28,36,37,32,21,10,3,2),
    "BOZAR":(12,25,37,44,46,36,19,7,2),
}
# Proposed B, additive cap bonus after standing calculation, not extra native raw.
POSE_D=(1,3,8,16,30)
POSE={
    "MELEE":((10,8,4,0,0),(16,14,8,0,0)),
    "THROW":((10,8,8,5,2),(16,14,14,8,3)),
    "HAND":((9,8,6,3,0),(15,14,10,5,0)),
    "SMG":((9,8,5,2,0),(15,13,9,4,0)),
    "BUCK":((8,7,3,0,0),(14,11,6,0,0)),
    "SLUG":((8,8,7,4,0),(14,14,12,8,0)),
    "LONG":((5,6,8,8,4),(9,11,14,14,7)),
    "SCOPE":((3,4,7,9,6),(6,8,13,15,10)),
    "HEAVY":((4,4,6,6,3),(8,8,11,11,5)),
    "BOZAR":((3,4,6,7,4),(6,8,11,12,6)),
}
@dataclass(frozen=True)
class Build:
    key:str; level:int; st:int; pe:int; ag:int; lk:int; skill:int
    finesse:int=0; hh:int=0; morecrit:int=0; bettercrit:int=0; pyromaniac:int=0
    base_st:int|None=None  # late PA effective ST=10, assumed underlying 8

BUILDS=(
    Build("early",2,7,5,10,8,102,1),
    Build("weak_h0",2,3,6,8,5,70,0,0),
    Build("weak_h1",2,3,6,8,5,70,0,1),
    Build("mid",10,6,7,9,6,130,0,1,1),
    Build("late",20,10,8,10,9,180,1,2,2,1,1,8),
)
@dataclass(frozen=True)
class Target:
    key:str; ac:int; dt:int; dr:int; hp:int
    ag:int; en:int; organic_human:bool; anatomy_valid:bool=True
    armor_known:bool=True
# Gecko AC/DT/DR/EN/HP specified. All other AC/AG/EN deliberately synthetic.
# Normal armor only; no target-type plasma/explosion/EMP resistances supplied.
TARGETS=(
    Target("gecko",14,0,0,35,6,4,False),
    Target("bandit_leather",18,2,25,45,6,5,True),
    Target("raider_metal",22,4,30,70,6,5,True),
    Target("supermutant",18,4,30,120,6,8,False),
    Target("enclave_PA",30,12,40,150,6,8,True),
)
@dataclass(frozen=True)
class Weapon:
    pid:int; name:str; role:str; lo:int; hi:int; min_st:int
    old_r:int; old_ap:int; new_r:int; base:int; hit_pp:int; dmg_pp:int; new_ap:int
    damage_type:str="normal"
    accurate:bool=False
    aoe:bool=False
    is_throw:bool=True
    reference:bool=False
    # AP=0 is absent throwing slot (FIX-212), never treated as legal by baseline.
    # No universal grenade direct-hit chance / damage formula is asserted.

# Source PRO rows, frozen A. PIDs verified from first 4 bytes, not file names.
WEAPONS=(
    Weapon(320,"sharpened_pole","THROW",2,4,4,8,6,14,6,6,10,6),
    Weapon(7,"spear_throw","THROW",3,10,4,8,5,16,7,5,8,5),
    Weapon(280,"sharpened_spear","THROW",6,12,4,8,5,16,8,5,8,5),
    Weapon(19,"rock","THROW",1,3,1,15,4,15,5,6,9,4),
    Weapon(423,"stone","THROW",3,6,2,10,4,10,4,6,9,4),
    Weapon(426,"stone_variant","THROW",3,6,2,10,4,10,4,6,9,4),
    Weapon(486,"stone_variant2","THROW",3,6,2,10,4,10,4,6,9,4),
    Weapon(4,"knife_throw","THROW",2,6,2,0,0,10,4,6,10,5),
    Weapon(236,"combat_knife_throw","THROW",5,12,2,0,0,10,5,5,9,5),
    Weapon(319,"switchblade_throw","THROW",2,5,1,0,0,8,4,6,10,4),
    Weapon(383,"shiv_throw","THROW",1,4,1,0,0,8,3,7,11,4),
    Weapon(45,"throwing_knife","THROW",6,10,3,22,5,22,9,3,5,5),
    Weapon(611,"hatchet","THROW",10,18,5,12,5,16,7,4,7,5),
    Weapon(637,"boomerang","THROW",8,16,4,28,5,28,11,3,4,5),
    Weapon(159,"molotov","THROW",20,35,3,18,5,18,7,4,0,5,"explosive",False,True),
    Weapon(613,"improvised_grenade","THROW",20,45,3,15,4,15,7,4,0,4,"explosive",False,True),
    Weapon(25,"frag_grenade","THROW",30,70,3,25,4,25,10,3,0,4,"explosive",True,True),
    Weapon(26,"plasma_grenade","THROW",60,100,4,25,4,25,10,3,0,4,"plasma",True,True),
    Weapon(27,"EMP_grenade","THROW",100,150,4,25,4,25,10,3,0,4,"EMP",True,True),
    Weapon(421,"holy_grenade","THROW",300,500,2,30,4,30,10,3,0,4,"explosive",False,True),
    # Direct single attack reference modes. Exact small-guns/melee skills,
    # ammo, reload/burst profile not specified: equal-skill comparison.
    Weapon(7,"spear_melee","MELEE",3,10,4,2,4,2,0,0,0,4,is_throw=False,reference=True),
    Weapon(4,"knife_melee_swing","MELEE",2,6,2,1,3,1,0,0,0,3,is_throw=False,reference=True),
    Weapon(4,"knife_melee_thrust","MELEE",2,6,2,1,4,1,0,0,0,4,is_throw=False,reference=True),
    Weapon(8,"10mm_pistol","HAND",5,10,3,18,4,18,0,0,0,4,is_throw=False,reference=True),
    Weapon(9,"10mm_SMG_single","SMG",7,12,4,25,5,25,0,0,0,5,is_throw=False,reference=True),
    Weapon(10,"hunting_rifle","LONG",12,20,5,40,5,40,0,0,0,5,is_throw=False,reference=True),
    Weapon(242,"combat_shotgun_single","BUCK",15,30,5,16,5,16,0,0,0,5,is_throw=False,reference=True),
    Weapon(143,"sniper_rifle","SCOPE",28,38,5,50,6,50,0,0,0,6,is_throw=False,reference=True),
    Weapon(392,"Gauss_rifle","LONG",34,46,6,50,5,50,0,0,0,5,is_throw=False,reference=True),
)
EXCLUDED=(79,205,365,583)  # flare/plant exceptions; no new model applied
NO_BONUS={19,320,423,426,486,4,236,319,383,365,583}
DIRECT_SPECIALISTS={7,280,45,611,637}
@dataclass(frozen=True)
class Settings:
    old_bonus_base:int=15; old_bonus_luck:int=2
    new_bonus_base:int=5; new_bonus_luck:int=1
    exclude_spears:bool=True
    damage_mult_floor_pct:int=25
    melee_damage_upper_mult:float=0.7
    # Sensitivity only, not actual target crit table.
    # Critical multiplier applied before armor; bypass fraction optional.
    crit_damage_mult:float=2.0
    bypass_given_crit:float=0.0
    finesse_dr_add:int=30
    old_throw_dr_adjust:int=-20
    # C proposal: only proper spears and direct specialists retain a reduced
    # damage/armor benefit. Improvised/ordinary knives receive none.
    new_throw_dr_adjust:int=-10
    old_throw_dt_adjust:float=-2.6
    new_throw_dt_adjust:float=-1.3
    new_melee_dmg_upper_mult:float=0.4
    # Optional sensitivity: native critical time gate before day 2 on lv2
    # controls (time not supplied). Eligible EcCo reroll bypasses native gate.
    early_first_day:bool=False
    late_base_st:int=8
    strength_shortfall_penalty:int=20
    called_ap_extra:int=1
    # AoE center hit only. Damage / crit / DPA unknown for real splash.
    # No generic armor fallback will be labelled actual AoE.
    native_accuracy_bonus:int=20

def clamp(x, lo, hi): return max(lo,min(hi,x))
def halfup(x):return floor(x+0.5)
def lerp(xs,ys,x):
    if x<=xs[0]:return ys[0]
    if x>=xs[-1]:return ys[-1]
    for i in range(len(xs)-1):
        a,b=xs[i],xs[i+1]
        if x<=b:return (2*ys[i]*(b-a)+2*(x-a)*(ys[i+1]-ys[i])+(b-a))//(2*(b-a))
    raise AssertionError
def range_limit(w,b,new):
    proto=w.new_r if new else w.old_r
    if not proto:return 0
    return min(proto,3*min(b.st+2*b.hh,10)) if w.is_throw else proto
def soft_limit(w,b,hard):
    if not w.is_throw or not hard:return hard
    return min(hard,max(1,w.base+clamp((b.skill-60)//40,-1,3)
                         +max(0,b.st-w.min_st)//2+2*b.hh))
def hand_penalty(w,d,torso,ko):
    if ko:return 0
    if w.role=="LONG":a,span=12,4
    elif w.role=="SCOPE":a,span=(16 if torso else 20),8
    elif w.role=="HEAVY":a,span=26,5
    elif w.role=="BOZAR":a,span=30,8
    else:return 0
    return a*(span+1-d)//span if d<=span else 0
def native_raw_approx(w,b,t,d,state,zone,s):
    # ASSUMPTION: clean line, no light/aim/cover/cripple/ammo modifier.
    # Throw calibration: ST7 PE5 skill102 d7 AC14 head = 60; KO = 100.
    # Other PROs use equal relative skill; actual raw needs hook telemetry.
    v=b.skill-t.ac
    if w.role!="MELEE":
        v+=8*b.pe-4*d
    if w.accurate:v+=s.native_accuracy_bonus
    v-=max(0,w.min_st-b.st)*s.strength_shortfall_penalty
    zone_pen=BODY_PEN[zone]
    if w.role=="MELEE":zone_pen//=2
    return v-zone_pen+(40 if state!="stand" else 0)

def r2_anchor(ix,sk,gain,fac,ko,kd):
    x0,extra,k0,k1,fall=((52,0,14,0,7),(46,5,13,2,4),(33,14,12,7,3),
                          (12,28,15,14,3),(3,31,12,17,3))[ix]
    u=((x0*gain*17+10*extra*clamp(sk-130,0,170))*fac+85000)//170000
    u=min(82,u)
    if ko:return min(82,u+k0+(k1*clamp(sk-130,0,60)+30)//60)
    if kd:return u+fall
    return u
def r2_scope(d,sk,gain,fac,ko,kd):
    cur=r2_anchor(0,sk,gain,fac,ko,kd)
    if d<=16:return cur
    start=16
    for ix,span in ((1,8),(2,6),(3,10),(4,10)):
        nxt=min(cur,r2_anchor(ix,sk,gain,fac,ko,kd))
        if d<=start+span:return cur-((cur-nxt)*(d-start)+span//2)//span
        start+=span;cur=nxt
    return cur
def v32_caps(w,b,t,d,state,new):
    # Baseline Work branch: old anatomy masks exclude Gecko (not all animals).
    # Supermutant control treated nonhuman kill type; real PID must be checked.
    # Proposed: all valid mobile anatomy; exclude explicit invulnerable/no-limbs
    # variants via target override, but do not infer valid flags merely from pose.
    old_ko=(state=="KO" and t.organic_human)
    old_kd=(state=="KD" and t.organic_human)
    ko=old_ko and not new;kd=old_kd and not new
    sk=b.skill;role=w.role
    f=100 if role=="MELEE" else clamp(100+min(8*(b.pe-8),5*(b.pe-8)),44,110)
    g=lerp(G_ANCHOR,GAINS,sk)
    v=(lerp(D_ANCHOR,CAP[role],d)*g*f+5000)//10000
    if role in {"LONG","HEAVY","BOZAR"} and d>=18:
        v+=(clamp(sk-130,0,120)*clamp((d-16)//2,0,12)+60)//120
    v=min(82,v)
    top={"MELEE":94,"HAND":92,"SMG":90,"BUCK":90,"SLUG":89,
         "THROW":87,"LONG":87,"SCOPE":86,"HEAVY":85,"BOZAR":85}[role]
    near=top-max(0,130-sk)*2//5+min(4,max(0,sk-130)//20)
    step=min(15,d-1)
    step1=(4*step+1)//3 if role=="SCOPE" else (2*step if role in {"LONG","HEAVY","BOZAR"} else 3*step)
    finish=near-step1-3*max(0,d-16)
    eyes=max(finish,v+max(5,22-d//2)) if ko else (
        max(near-31-3*(d-1),v+max(3,12-d//3)) if kd else v)
    head=min(90,50+v//2)
    if role in {"LONG","SCOPE"}:
        goal=85-max(0,170-sk)//5-(3 if role=="LONG" else 0)
        weight=clamp(d-4,0,8)
        head=(head*(8-weight)+goal*weight+4)//8
        if role=="SCOPE" and (d>=16 or ko):
            eyes=r2_scope(d,sk,g,f,ko,kd)
            if ko:eyes=max(finish,eyes)
    if role in {"HAND","SMG","BUCK","HEAVY","BOZAR"}:
        lim={"HAND":21,"SMG":21,"BUCK":18,"HEAVY":32,"BOZAR":40}[role]
        eyes=min(eyes,1+4*max(0,lim-d)+(5 if ko else 2 if kd else 0))
    head=max(head+(14 if ko else 8 if kd else 0),eyes+4)
    if new and state!="stand" and t.anatomy_valid:
        z=lerp(POSE_D,POSE[role][int(state=="KO")],d)
        eyes+=halfup(z*(0.75 if state=="KO" else 0.5))
        head=max(head+z,eyes+4)
    # V3.2 light/arm adjustment zero by clean controls; armor >15 reduces cap.
    penalty=max(0,t.ac-15)//3
    return {"torso":95,"head":clamp(head-penalty,0,95),"eyes":clamp(eyes-penalty,0,95)}

def hit(w,b,t,d,state,zone,new,s,raw_override=None):
    raw=native_raw_approx(w,b,t,d,state,zone,s) if raw_override is None else raw_override
    # Called shots on AoE attacks are illegal and not synthesized.
    hard=range_limit(w,b,new)
    soft=soft_limit(w,b,hard) if new else hard
    x=max(0,d-soft) if new and w.is_throw else 0
    if not hard:return 0,0,raw,0,hard,soft,x,"NO_MODE"
    if w.aoe and zone!="torso":return 0,0,raw,0,hard,soft,x,"NO_CALLED_AOE"
    if zone!="torso" and not t.anatomy_valid:return 0,0,raw,0,hard,soft,x,"NO_VALID_ZONE"
    if d>hard:return 0,0,raw,0,hard,soft,x,"OUT_OF_RANGE"
    # Baseline native raw remains; old V32 r2_zone_raw only human injury.
    # Integer AG-gap applies for aimed zones, not torso. Candidate retains
    # narrow gap but drops old KD/KO transformations to avoid double bonus.
    rr=raw
    ko=state=="KO" and (t.organic_human if not new else t.anatomy_valid)
    kd=state=="KD" and t.organic_human and not new
    if zone!="torso" and t.organic_human:
        pen=BODY_PEN[zone]//(2 if w.role=="MELEE" else 1)
        rr+=clamp(b.ag-t.ag,-4,4)
        if not new:
            if ko and d<11:rr+=pen*(11-d)//15
            elif kd:
                rr-=24
                if d<7:rr+=pen*(7-d)//24
    caps=v32_caps(w,b,t,d,state,new)
    pre=min(rr,95)-hand_penalty(w,d,zone=="torso",ko)
    result=min(pre,caps[zone])-w.hit_pp*x
    h=clamp(result,0,95)
    # Work legacy legal-eye floor; proposal forbids raising an adjusted zero.
    if not new and zone=="eyes" and t.organic_human and h<2 and caps["eyes"]>0:
        torso=clamp(native_raw_approx(w,b,t,d,state,"torso",s)
                    -hand_penalty(w,d,True,ko),0,95)
        head=clamp(native_raw_approx(w,b,t,d,state,"head",s)
                   -hand_penalty(w,d,False,ko),0,95)
        h=max(h,min(2,(torso+4)//5,caps["eyes"],head))
    ap=(w.new_ap if new else w.old_ap)+(s.called_ap_extra if zone!="torso" else 0)
    return h,ap,raw,caps[zone],hard,soft,x,"LEGAL"

def crit_conditional(h,b,w,zone,new,s,bonus_override=None):
    """Mean over U=1..H; EcCo replacement roll, not independent union.
    Source C conditional model plus margin floor; NOT engine crit-effect table.
    For AoE center hits, separate crit/impact path unknown.
    """
    if h<=0:return None
    if w.aoe:return None
    reroll=0
    if w.is_throw and w.damage_type=="normal" and w.pid not in {365,583}:
        if not new:reroll=s.old_bonus_base+s.old_bonus_luck*b.lk
        elif w.pid not in NO_BONUS and not(s.exclude_spears and w.pid in {7,280}):
            reroll=s.new_bonus_base+s.new_bonus_luck*b.lk
    if bonus_override is not None:reroll=bonus_override
    if s.early_first_day and b.level==2 and reroll==0:return 0.0
    base=b.lk+10*b.finesse+5*b.morecrit+ZONE_CRIT[zone]+reroll
    return sum(clamp(base+(h-u)//10,0,100) for u in range(1,h+1))/h/100

def damage(w,b,t,new,x,cc,s):
    """Damage expectation over exact integer base rolls with assumed crit
    multiplier/DT/DR and bypass probability. NOT a full PBs/FO engine.
    No damage numbers for unknown AoE type, splash, missed throw landing.
    """
    if w.aoe or w.damage_type!="normal":return None
    lo,hi=w.lo,w.hi
    base_st=s.late_base_st if b.level==20 else (b.base_st if b.base_st is not None else b.st)
    # Active stats.ini [11], min1,shift0=-5,multi0=2. PA effective strength
    # is not necessarily base ST; late base ST8 is a sensitivity assumption.
    melee_bonus=max(1,2*(base_st-5))
    amp=0.0; adj_dt=0.0; adj_dr=0
    # Source gl_throwing_bonus boosts upper bound only; C proposes per-PID gates.
    if w.is_throw and w.pid not in {365,583}:
        if not new:
            amp=s.melee_damage_upper_mult; adj_dt=s.old_throw_dt_adjust; adj_dr=s.old_throw_dr_adjust
        elif w.pid in DIRECT_SPECIALISTS:
            amp=s.new_melee_dmg_upper_mult; adj_dt=s.new_throw_dt_adjust; adj_dr=s.new_throw_dr_adjust
        hi+=halfup(amp*melee_bonus)
    elif w.role=="MELEE":hi+=melee_bonus
    scale=max(s.damage_mult_floor_pct,100-w.dmg_pp*x)/100 if(new and w.is_throw) else 1.0
    def dmg(n,mult,bypass):
        primary=halfup(n*mult)
        # C sensitivity: bypass leaves 20% armor *before* mode adjustment;
        # Finesse +30 DR only non-bypass, never presume all crits bypass.
        dt=max(0,t.dt*(0.2 if bypass else 1)+adj_dt)
        dr=clamp(t.dr*(0.2 if bypass else 1)+adj_dr+
                 (s.finesse_dr_add if b.finesse and not bypass else 0),0,100)
        dealt=max(0,(primary-dt)*(1-dr/100))
        return halfup(dealt*scale)
    norm=mean(dmg(n,1,False) for n in range(lo,hi+1))
    cpro=mean((1-s.bypass_given_crit)*dmg(n,s.crit_damage_mult,False)
              +s.bypass_given_crit*dmg(n,s.crit_damage_mult,True) for n in range(lo,hi+1))
    return (1-cc)*norm+cc*cpro

@dataclass(frozen=True)
class Row:
    model:str; build:str; target:str; weapon:str; pid:int
    state:str; d:int; zone:str; legal_reason:str; hard:int; soft:int
    excess:int; raw:int; cap:int; hit_pct:int; ap:int
    crit_given_hit_pct:float|None; crit_per_attempt_pct:float|None
    ED_normal_sensitivity:float|None; DPA_normal_sensitivity:float|None

def simulate(w,b,t,d,state,zone,variant,s,raw_override=None):
    new=variant=="proposal_ABC"
    h,ap,raw,cap,hard,soft,x,reason=hit(w,b,t,d,state,zone,new,s,raw_override)
    cc=crit_conditional(h,b,w,zone,new,s)
    if reason!="LEGAL" or h==0:
        ed=0.0 if not w.aoe else None
    else:
        dmg=damage(w,b,t,new,x,cc or 0,s)
        ed=None if dmg is None else h/100*dmg
    return Row(variant,b.key,t.key,w.name,w.pid,state,d,zone,reason,hard,soft,x,
               raw,cap,h,ap,None if cc is None else round(cc*100,6),
               None if cc is None else round(cc*h,6),
               None if ed is None else round(ed,6),
               None if ed is None or ap<=0 else round(ed/ap,6))

def matrix(targets=TARGETS,s=Settings()):
    for variant,b,t,d,state,zone,w in product(VARIANTS,BUILDS,targets,DIST,STATES,ZONES,WEAPONS):
        yield simulate(w,b,t,d,state,zone,variant,s)

def check(rows,s):
    assert len(rows)==len(VARIANTS)*len(BUILDS)*len(TARGETS)*len(DIST)*len(STATES)*len(ZONES)*len(WEAPONS)
    assert len({(r.model,r.build,r.target,r.weapon,r.state,r.d,r.zone) for r in rows})==len(rows)
    assert all(0<=r.hit_pct<=95 for r in rows)
    assert all(not r.hit_pct for r in rows if r.legal_reason!="LEGAL")
    assert all(r.d<=r.hard for r in rows if r.legal_reason=="LEGAL")
    assert all(r.crit_per_attempt_pct is None or r.crit_per_attempt_pct<=r.hit_pct+1e-6 for r in rows)
    for r in rows:
        if r.DPA_normal_sensitivity is not None:
            assert abs(r.ED_normal_sensitivity-r.DPA_normal_sensitivity*r.ap)<1e-5
    assert all(r.ED_normal_sensitivity is None for r in rows
               if next(w for w in WEAPONS if w.name==r.weapon).aoe)
    # Exact raw overrides demonstrate Work A8/A9 cap independent of approximations.
    b=BUILDS[0];t=TARGETS[0];w=WEAPONS[0]
    assert simulate(w,b,t,7,"stand","head","work_v32",s,60).hit_pct==59
    assert simulate(w,b,t,7,"KO","head","work_v32",s,100).hit_pct==59
    # Reference conditional replacement calculations.
    assert abs(crit_conditional(59,b,w,"head",False,s)*100-91.4576271186)<0.00001
    assert abs(crit_conditional(59,b,w,"head",True,s,0)*100-60.4576271186)<0.00001
    assert range_limit(w,b,True)==14 and soft_limit(w,b,14)==8
    a=simulate(w,b,t,8,"stand","head","proposal_ABC",s)
    b2=simulate(w,b,t,14,"stand","head","proposal_ABC",s)
    assert a.excess==0 and b2.excess==6
    assert max(25,100-10*b2.excess)==40
    assert not simulate(w,b,t,15,"stand","head","proposal_ABC",s).hit_pct

def report(rows,s):
    print("Fallout UWE STATIC SENSITIVITY ONLY; work_v32 vs proposal_ABC")
    print("Facts: V32 caps, PRO values, native hard-range rule, logged A8/A9 raw/59/59.")
    print("Assumptions: raw kernel, unknown AC/AG/EN, equal reference skill, AP+1, strength shortfall, "
          "single target normal damage only, guessed crit multipliers/armor adjustments.")
    print("No real engine/burst/AoE/crit-effect/AI/observed new runtime claims.")
    print("A6 roll=1 and D comp=2 zone=8: UNKNOWN; end-of-range native collision is hypothesis, not proof.")
    print("C conservative: proper spears receive .4 upper / -10 DR / -1.3 DT but no reroll; specialist only reroll 5+LK.")
    print("First-day native crit gate opt-in --settings-json; actual in-game date unknown. Late PA base ST8 assumed, adjustable.")
    print(f"rows={len(rows)} archetypes=4 configs={len(BUILDS)} targets={len(TARGETS)} "
          f"distances={len(DIST)} states={len(STATES)} zones={len(ZONES)} weapons={len(WEAPONS)} models=2")
    for mode in VARIANTS:
        rr=[r for r in rows if r.model==mode]
        print(mode,"legal",sum(r.legal_reason=="LEGAL" for r in rr),
              "range_block",sum(r.legal_reason=="OUT_OF_RANGE" for r in rr),
              "mode_block",sum(r.legal_reason=="NO_MODE" for r in rr),
              "AoE_called_block",sum(r.legal_reason=="NO_CALLED_AOE" for r in rr),
              "legal_zero",sum(r.legal_reason=="LEGAL" and not r.hit_pct for r in rr))
    idx={(r.model,r.build,r.target,r.weapon,r.d,r.state,r.zone):r for r in rows}
    print("model build target weapon dist state zone H/critH/critAttempt/ED/DPA limit/soft")
    cases=[
        ("early","gecko","sharpened_pole",7,"stand","head"),
        ("early","gecko","sharpened_pole",7,"KO","head"),
        ("early","gecko","sharpened_pole",8,"KD","head"),
        ("early","gecko","sharpened_pole",14,"stand","head"),
        ("weak_h0","gecko","spear_throw",12,"stand","torso"),
        ("weak_h1","gecko","spear_throw",12,"stand","torso"),
    ]
    for arche,tgt,dist,ws in [
        ("early","bandit_leather",5,("spear_throw","10mm_SMG_single","knife_throw")),
        ("mid","raider_metal",12,("throwing_knife","hatchet","boomerang","hunting_rifle","combat_shotgun_single")),
        ("late","enclave_PA",20,("throwing_knife","boomerang","sniper_rifle","Gauss_rifle","plasma_grenade"))]:
        for w in ws:cases.append((arche,tgt,w,dist,"stand","torso"))
    for b,t,w,d,st,z in cases:
        for mode in VARIANTS:
            r=idx[mode,b,t,w,d,st,z]
            f=lambda v:"NA" if v is None else f"{v:.2f}"
            print(mode,b,t,w,d,st,z,r.legal_reason,
                  "/".join(map(f,[r.hit_pct,r.crit_given_hit_pct,r.crit_per_attempt_pct,
                                  r.ED_normal_sensitivity,r.DPA_normal_sensitivity])),
                  f"{r.hard}/{r.soft}")
    # Explicit damage- and crit-branch sensitivities for a fair interpretation.
    print("Sensitivity: same scenario, change one assumption; ED/DPA not engine facts.")
    for b,t,w,d,z in [(BUILDS[0],TARGETS[1],WEAPONS[1],5,"torso"),
                      (BUILDS[3],TARGETS[2],WEAPONS[11],12,"torso"),
                      (BUILDS[4],TARGETS[4],WEAPONS[13],20,"torso")]:
        for label,ss,ww in [
            ("default",s,w),
            ("permissive_spears",replace(s,exclude_spears=False),w),
            ("critical_bypass_25pct",replace(s,bypass_given_crit=0.25),w),
            ("critical_x1.5",replace(s,crit_damage_mult=1.5),w),
            ("first_day",replace(s,early_first_day=True),w),
            ("RC2_knife_8_12",s,replace(w,lo=8,hi=12) if w.pid==45 else w)]:
            if label=="RC2_knife_8_12" and w.pid!=45:continue
            if label=="permissive_spears" and w.pid not in {7,280}:continue
            if label=="first_day" and b.level!=2:continue
            r=simulate(ww,b,t,d,"stand",z,"proposal_ABC",ss)
            print(label,b.key,w.name,r.crit_given_hit_pct,r.ED_normal_sensitivity,r.DPA_normal_sensitivity)
    print("PASS matrix bounds/range/uniqueness/no-AoE-damage/A8-A9/source-crit/soft assertions")

def crit_grid(s):
    # Independent sensitivity rows: 4 Luck x2 Finesse x3 MoreCrit x6 zones
    # x4 hit chances x3 cases (old, new specialist, no reroll).
    n=0
    print("luck,finesse,morecrit,zone,hit,case,conditional_pct,attempt_pct")
    for luck,fin,mc,z,h,case in product((4,6,8,10),(0,1),(0,1,2),ZONE_CRIT,(25,50,75,95),("old","specialist","none")):
        b=replace(BUILDS[0],lk=luck,finesse=fin,morecrit=mc)
        v=crit_conditional(h,b,WEAPONS[11],z,case!="old",s,0 if case=="none" else None)
        print(f"{luck},{fin},{mc},{z},{h},{case},{v*100:.6f},{v*h:.6f}")
        n+=1
    print(f"crit_sensitivity_rows={n}",file=sys.stderr)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    fmt=parser.add_mutually_exclusive_group()
    fmt.add_argument("--csv",action="store_true",help="full matrix to stdout")
    fmt.add_argument("--crit-grid",action="store_true",help="conditional reroll sensitivity to stdout")
    fmt.add_argument("--selftest",action="store_true",help="only validation/row count")
    parser.add_argument("--settings-json",default="{}",help="JSON overrides to Settings (text)")
    parser.add_argument("--target-json",default="{}",help="JSON keyed by target key, fields to replace")
    a=parser.parse_args()
    settings=Settings(**json.loads(a.settings_json))
    overrides=json.loads(a.target_json)
    targets=tuple(replace(t,**overrides.get(t.key,{})) for t in TARGETS)
    if a.crit_grid:crit_grid(settings);return
    rows=list(matrix(targets,settings))
    # Base control assertions always run against original settings/targets.
    check(rows if targets==TARGETS and settings==Settings() else list(matrix()),Settings())
    if a.selftest:print(f"PASS rows={len(rows)} baseline-control assertions");return
    if a.csv:
        w=csv.DictWriter(sys.stdout,fieldnames=list(Row.__dataclass_fields__))
        w.writeheader();w.writerows(asdict(x) for x in rows)
    else:report(rows,settings)
if __name__=="__main__":
    main()

