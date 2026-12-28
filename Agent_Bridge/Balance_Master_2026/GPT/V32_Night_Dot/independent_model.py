"""Independent acceptance model for UWE 1.1.3 Night fairness (read-only).
Run from anywhere: python -B independent_model.py [--candidate PATH]
No game, no writes, no external packages. This is specification/model and
static source verification, not execution of sFall INT.
The R2 day matrix is historical; its original pins are never edited.
"""
from argparse import ArgumentParser
from bisect import bisect_left
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
OLD = HERE.parent / "V32_Rev2"
LIVE_SSL = PROJECT / "standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl"
BOUNDARIES = (26214, 39321, 52428)
VALUES = (40, 25, 10, 0)
LIGHT_MIN, LIGHT_MAX = 16384, 65536
PERK_STEP = 13107
SLAG_SIDS = frozenset((106, 108, 584, 586, 817, 818))
HUMAN_KILL_TYPES = frozenset((0, 1, 2))
NIGHT_ANIMAL_KILL_TYPES = frozenset((6, 7, 11, 13))
ROBOT_KILL_TYPE, ROBOT_BODY_TYPE, NIGHT_SIGHT_WEAPON_PERK = 10, 2, 66

HISTORICAL = {
    "comparison.csv": "202dcfc1aaf860706f18bb3d2fc91d44efff63bb60a2c2c286a09a3ddca08315",
    "verify.cjs": "74fa6eb855d14f491f5565e289eee546b496b1f75c23c2a95347ace5111a0f8c",
    "rev2.py": "4aac53854ebc520f5e56e54ba838279d3ccfdd085847e5d8b7110cca723a69a1",
    "cases.json": "02804dca49d9dd4cafb779a8c536a275145cefcc65ba5a8aba6f955e805e96c7",
    "installed.json": "70702dc4354e8640ac581865744ac4ec8ae57d9f2dc981abc1303a64b992fe64",
}
# SHA-256 from independently read installed, historical R2 SSL (2026-12-28).
R2_PROCS = {
    "v32_min": "531b188ac0ff9ee48f774088b453b51773c943f5a263848a312403e6cd983b45",
    "v32_max": "f25c7036bfcc5ca07987e3c97927cce842f86c6714d82c3ba51bc7f7c1e2e033",
    "v32_add_prof": "3d194a92c2ac7c5725e0b2647a3fdc9b9c37889fe4d5f6dc07d1491a74e0ef41",
    "v32_init": "115fa32e2eadaf27c9b03218536dadce78244c039ee08e56e37f86d2da724f8d",
    "v32_lerp": "5062ed8b3086eec07bf91c4cd5de5a45de72d4581909575877d93b8aa1c736dd",
    "v32_role": "09e20984200dc2520be4d899df9bd5484de832b5cb4007a47a123d9ae3d1c7a6",
    "v32_hand_penalty": "2d547310bfb07adb2a0afdc0d39ebdc9cdd78b0c78693bdb068ba28bcb805cd4",
    "v32_light_penalty": "ba9abd64f15f96d46ffe51d031ea643b3f09f42263d19e27bfec042f58060b4f",
    "v32_scope_delta": "a5c2c554900ca34b1fc70e575dae284de468c14560847d53519569f9c303cbc5",
    "v32_apply_cover": "7108d528fa206d7b010e44eba68c75348bd7707ec9d86263d4fec50519293e3d",
    "r2_anchor": "286e329efd70f8ac6a9ec39a561f0b7e1a2329afdd0f3fc697f7a00fac633c6d",
    "r2_scope": "1cf69e39d2d7075a6d4d63c716835cfe497e088807510eb201aff3a954b6449f",
    "r2_zone_raw": "c095af6d6c0393eabf8ead2bdab4e373397b155198beffba2fc1d76675ee7646",
    "v32_compute_tohit": "eaf4bdd74257d6aab6855a7d089b657d7042100e5173031c929f8fd6e057d21a",
}

def clip(value, lo, hi):
    return min(hi, max(lo, value))

def threshold(light):
    return VALUES[bisect_left(BOUNDARIES, light)]

def ambient_with_rank(ambient, rank):
    return clip(ambient + rank * PERK_STEP, LIGHT_MIN, LIGHT_MAX)

def reconstruct_ambient(observed, hero_rank):
    # The confirmed engine max rank is one. At saturation the lower inverse
    # bound is 52429, still the no-penalty band. Only its band is observable.
    assert hero_rank in (0, 1)
    return clip(observed - hero_rank * PERK_STEP, LIGHT_MIN, LIGHT_MAX)

def effective_light(observed_ambient, hero_rank, party_rank, target_raw,
                    target_is_hero=False, hero_light=0):
    base = reconstruct_ambient(observed_ambient, hero_rank)
    local = target_raw - hero_light if target_is_hero else target_raw
    return min(LIGHT_MAX, max(ambient_with_rank(base, party_rank), local))

def exempt(kill_type, body_type, script_index, weapon_perk):
    return (weapon_perk == NIGHT_SIGHT_WEAPON_PERK
            or kill_type == ROBOT_KILL_TYPE or body_type == ROBOT_BODY_TYPE
            or kill_type in NIGHT_ANIMAL_KILL_TYPES
            or kill_type in HUMAN_KILL_TYPES and script_index in SLAG_SIDS)

def new_penalty(*, is_hero=False, hero_rank=0, party_rank=0,
                is_party=False, observed_ambient=16384,
                target_raw=16384, target_is_hero=False, hero_light=0,
                kill_type=0, body_type=0, script_index=-1, weapon_perk=-1):
    """Correction to uncapped engine chance: hero already handled natively."""
    if is_hero or exempt(kill_type, body_type, script_index, weapon_perk):
        return 0
    return threshold(effective_light(observed_ambient, hero_rank,
                       party_rank if is_party else 0,
                       target_raw, target_is_hero, hero_light))

def cover_x2(chance, cover, torso):
    # Exact current V2 guard: at most B//3, never push through threshold 15.
    if chance <= 0 or cover <= 0:
        return chance
    nominal = (2 * cover + 1) // 3 if torso else cover
    return chance - clip(min(nominal, chance // 3, chance - 15), 0, chance)

def cqb(chance, handling_cost, ai_guard):
    return chance if chance <= ai_guard else clip(chance - handling_cost, ai_guard, chance)

def old_v2(raw, near, arm, bonus, cap, cover, torso, floor,
           handling_cost=0, ai_guard=15):
    """Independent old daylight outcome for verified direct path.
    A nonzero handling_cost selects the existing normalized CQB route."""
    base = clip(min(raw + near - arm + bonus, cap), 0, 95)
    if handling_cost:
        # FIX-193 removes old EcCo near term before using new handling cost.
        base = cqb(clip(min(raw - arm + bonus, cap), 0, 95), handling_cost, ai_guard)
    return max(cover_x2(base, cover, torso), clip(floor, 0, 95))

def new_v2(raw, near, arm, bonus, cap, cover, torso, floor, darkness,
           handling_cost=0, ai_guard=15, legal=True):
    """Desired NPC path. Darkness is applied to raw, not already capped chance.
    Existing injury/prone/CQB/cover math runs once; only intentional prone
    floor is reduced. An explicitly illegal shot NEVER acquires a floor."""
    if not legal:
        return 0
    return old_v2(raw-darkness, near, arm, bonus, cap, cover, torso,
                  max(0, floor-darkness), handling_cost, ai_guard)

def raw_only(raw, darkness, capped, known=True):
    # Known no-distance native path must not enter called/cover/AI logic.
    return min(raw-darkness, 95) if known and darkness else capped

def test_threshold_and_vision():
    count = 0
    for level in range(0, 100001):
        expected = 0 if level > 52428 else 10 if level > 39321 else 25 if level > 26214 else 40
        assert threshold(level) == expected
        count += 1
    # Inversion of the actual engine perk-clamp may not recover exact
    # ambient, but must recover the correct penalty band for all inputs.
    for ambient, hero_rank, party_rank in product(range(LIGHT_MIN, LIGHT_MAX+1), (0,1), (0,1)):
        observed = ambient_with_rank(ambient, hero_rank)
        for t in (0, 16384, 26214, 26215, 39321, 39322, 52428, 52429, 65536, 110000):
            for hero_target, self_light in ((False, 0), (False, 65536), (True, 32768), (True, 65536)):
                expected_light = max(ambient_with_rank(ambient, party_rank), t - (self_light if hero_target else 0))
                actual = effective_light(observed, hero_rank, party_rank, t, hero_target, self_light)
                assert threshold(actual) == threshold(expected_light), (ambient, hero_rank, party_rank, t)
                count += 1
    # Saturated local tile: subtract personal light before clamping.
    assert effective_light(16384, 0, 0, 110000, True, 65536) == 44464
    assert threshold(effective_light(16384, 0, 0, 110000, True, 65536)) == 10
    assert new_penalty(target_raw=65536, target_is_hero=True, hero_light=65536) == 40
    assert new_penalty(target_raw=65536, target_is_hero=False, hero_light=65536) == 0
    assert new_penalty(is_hero=True) == 0
    assert new_penalty(observed_ambient=29491, hero_rank=1, party_rank=1, is_party=False) == 40
    assert new_penalty(observed_ambient=29491, hero_rank=1, party_rank=1, is_party=True) == 25
    assert new_penalty(observed_ambient=65536, hero_rank=1) == 0
    return count + 7

def test_exceptions():
    count = 0
    for kill, body, sid, perk in product(range(-1, 21), range(-1, 5),
                (-1, 0, 102, 106, 108, 584, 586, 817, 818, 819, 65535),
                (-1, 58, 64, 65, 66, 67)):
        expected = (perk == 66 or body == 2 or kill == 10 or kill in (6,7,11,13)
                    or kill in (0,1,2) and sid in (106,108,584,586,817,818))
        assert exempt(kill,body,sid,perk) == expected
        count += 1
    for kill, sid in product((0,1,2,3,4,5,8,9,12,14,15,16), (102,105,107,583,585,816,819)):
        assert new_penalty(kill_type=kill, script_index=sid) == 40
        count += 1
    assert new_penalty(weapon_perk=64) == 40  # normal scope != night sight
    assert new_penalty(weapon_perk=66) == 0
    return count + 2

def test_pipeline():
    count = 0
    # Includes KD/KO (shared F196 enemy or separate party bonuses), eyes/torso
    # caps, strength -40, blinded -25, arm cap75, cover V2, CQB handling,
    # nonpositive values and raw >95. Do not equate lighting fairness to
    # equal final chance for different actors or weapons.
    for raw, near, arm, bonus, cap, cover, torso, floor in product(
            (-150,-100,-50,-1,0,1,2,15,30,40,41,75,94,95,96,110,135,140,200,300),
            (0,-20), (0,20), (0,10,15,25,35,40), (2,25,65,75,95,999),
            (0,6,12,15), (False,True), (0,2,5,10,15,20,25)):
        if arm and cap > 75:
            continue
        args = (raw,near,arm,bonus,cap,cover,torso,floor)
        for hand, guard in ((0,15),(4,15),(11,35),(20,95)):
            results = [new_v2(*args,l,hand,guard) for l in (0,10,25,40)]
            assert results[0] == old_v2(*args,hand,guard)
            assert all(0 <= a <= 95 for a in results)
            assert results == sorted(results, reverse=True), (args,hand,guard,results)
            if results[0] == 0:
                assert not any(results)
            # If impossible, no borrowed lucky hit or minimum floor.
            assert new_v2(*args,40,hand,guard,legal=False) == 0
            count += 5
    def simple(raw, p):
        return new_v2(raw,0,0,0,95,0,True,0,p)
    for raw,result in ((140,95),(135,95),(110,70),(80,40),(30,0),(0,0),(-50,0)):
        assert simple(raw,40) == result
        count += 1
    assert simple(135,40) != max(0,min(135,95)-40)
    for raw in range(-150,301):
        capped = min(raw,95)
        for L in (0,10,25,40):
            assert raw_only(raw,L,capped) == min(raw-L,95)
            assert raw_only(raw,L,capped,False) == capped
            count += 2
    return count + 1

def old_unclassified(raw, near, cover, torso, algo, capped=None):
    """Existing native/EcCo + FIX185/FIX187 contract, before night fairness."""
    if capped is None:
        capped = clip(raw+near,-100,95) if near else min(raw,95)
    if cover <= 0:
        return capped
    if algo == 2:
        if capped <= 0 or capped != clip(raw,0,95):
            return capped
        return cover_x2(capped,cover,torso)
    return clip(raw-cover,0,95)

def corrected_unclassified(raw, near, cover, torso, algo, darkness, capped=None):
    """Acceptance oracle: preserve exactly the old COVER eligibility gate,
    not an eligibility gate recomputed after adding the darkness penalty."""
    expected_capped = clip(raw+near,-100,95) if near else min(raw,95)
    if capped is None:
        capped = expected_capped
    if darkness == 0 or capped != expected_capped:
        return old_unclassified(raw,near,cover,torso,algo,capped)
    # Legacy FIX185 explicitly used raw-cover and ignored EcCo's near term
    # when positive cover was an active feature. Do not repair old math here.
    if algo != 2 and cover > 0:
        return clip(raw-darkness-cover,0,95)
    adjusted = min(raw+near-darkness,95)
    # Nonpositive native results are not a positive hit; the original
    # near-adjusted capped chance additionally has lower clamp at -100.
    if near:
        adjusted = max(-100,adjusted)
    if algo == 2 and cover > 0 and capped > 0 and capped == clip(raw,0,95):
        return cover_x2(adjusted,cover,torso)
    return adjusted

def test_unclassified():
    count = 0
    # P1 reproducer: old branch never enabled cover for raw100/near-20.
    for torso, expected in ((True,70),(False,70)):
        assert old_unclassified(100,-20,12,torso,2,80) == 80
        assert corrected_unclassified(100,-20,12,torso,2,10,80) == expected
        assert corrected_unclassified(100,-20,12,torso,2,40,80) == 40
        count += 3
    # Original cap happens to agree even with the EcCo near term.
    assert old_unclassified(120,-20,12,True,2,95) == 87
    assert corrected_unclassified(120,-20,12,True,2,10,95) == 82
    assert corrected_unclassified(120,-20,12,False,2,10,95) == 78
    # Legacy FIX185 cover: raw-D-cover, never near.
    assert old_unclassified(100,-20,12,True,1,80) == 88
    assert corrected_unclassified(100,-20,12,True,1,10,80) == 78
    assert corrected_unclassified(20,0,12,True,1,40,20) == 0
    assert corrected_unclassified(-10,0,12,False,1,40,-10) == 0
    # Unknown upstream -> unchanged prior where CoverV2 had skipped.
    assert corrected_unclassified(100,-20,12,True,2,10,79) == 79
    # No-cover native/EcCo negative contract, no artificial positive floor.
    assert corrected_unclassified(-95,-20,0,True,2,25,-100) == -100
    assert corrected_unclassified(-95,0,0,True,2,25,-95) == -120
    assert corrected_unclassified(20,0,12,True,2,10,20) == 10
    assert corrected_unclassified(20,0,12,True,2,25,20) <= 0
    count += 12
    for raw, near, cover, torso, algo in product(range(-150,301), (-30,-20,0),
                                                 (0,6,12,15), (False,True), (1,2)):
        cases = [corrected_unclassified(raw,near,cover,torso,algo,L) for L in (0,10,25,40)]
        assert cases[0] == old_unclassified(raw,near,cover,torso,algo)
        assert cases == sorted(cases,reverse=True), (raw,near,cover,torso,algo,cases)
        if cases[0] <= 0:
            assert max(cases) <= 0
        count += len(cases)
    return count

def source_acceptance(candidate):
    assert PROJECT.is_dir() and LIVE_SSL.is_file(), PROJECT
    for filename,digest in HISTORICAL.items():
        assert sha256((OLD/filename).read_bytes()).hexdigest() == digest, filename
    data = candidate.read_bytes()
    chunks = re.finditer(rb'(?m)^[ \t]*procedure (v32_\w+|r2_\w+)(?:\([^\r\n]*?\))? begin\r?\n.*?^end[ \t]*\r?\n',data,re.M|re.S)
    actual = {m.group(1).decode():sha256(m.group()).hexdigest() for m in chunks}
    assert all(actual.get(k) == v for k,v in R2_PROCS.items()), [k for k,v in R2_PROCS.items() if actual.get(k) != v]
    print(f"PASS historical matrices and {len(R2_PROCS)} R2 procedure byte hashes")
    # Execute the existing independent verifier with the candidate SSL in
    # memory. No temporary copy and no mutation of the verified .cjs.
    harness = """
const fs=require('node:fs'),path=require('node:path');
const saved=fs.readFileSync,candidate=process.argv[2],verify=process.argv[1];
fs.readFileSync=function(file,...args){
  if(typeof file==='string' && path.normalize(file)===path.normalize('standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl'))
     return saved.call(fs,candidate,...args);
  return saved.call(fs,file,...args);
};
require(verify);
"""
    subprocess.run(["node","-e",harness,str(OLD/"verify.cjs"),str(candidate.resolve())],
                   cwd=PROJECT,check=True)
    print("SOURCE_SHA256", sha256(data).hexdigest())

def main():
    parser = ArgumentParser()
    parser.add_argument("--candidate",type=Path,default=LIVE_SSL)
    args = parser.parse_args()
    source_acceptance(args.candidate)
    results = [("light+vision",test_threshold_and_vision()),
               ("exceptions",test_exceptions()),("pipeline",test_pipeline()), ("unclassified",test_unclassified())]
    for name,count in results:
        print("PASS",name,count)
    print("PASS TOTAL MODEL CHECKS",sum(n for _,n in results))
    print("LIMIT: independent mathematical acceptance and static checks; not INT execution, game runtime, or a full audit of all hook branches.")

if __name__ == "__main__":
    main()

