#!/usr/bin/env python3
"""Deterministic boundary tests for FIX-219 Day-1 critical cap in gl_throwing_bonus."""

import argparse
import hashlib
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _uwe_paths import REPO_ROOT, resolve_gameplay_dir
from engine_full_audit import read_dat2_directory

ROOT = REPO_ROOT
LIVE = resolve_gameplay_dir()
SSL = ROOT / "tools/_pbs_fork/gl_throwing_bonus.ssl"
INT = ROOT / "tools/_pbs_fork/gl_throwing_bonus.int"
DAT = LIVE / "mods/ecco_top_compat.dat"

ONE_GAME_DAY = 864000
ROLL_CRITICAL_FAILURE = 0
ROLL_FAILURE = 1
ROLL_SUCCESS = 2
ROLL_CRITICAL_SUCCESS = 3
NO_BONUS_PIDS = {365, 583, 4, 236, 319, 383}


def sim_roll_chain(
    *,
    game_time: int,
    remove_crit_timelimits: int,
    delta: int,
    base_crit_chance: int,
    luck: int,
    is_throw_normal: bool,
    pid: int,
    r_engine: int,
    r_hook: int,
) -> int:
    """Exact mirror of random.cc:101-131 + MiscHs.cpp:738-740 + gl_throwing_bonus.ssl."""
    # 1. Vanilla randomTranslateRoll (random.cc:110-128)
    if delta < 0:
        roll = ROLL_FAILURE
        if remove_crit_timelimits == 1 or (game_time // ONE_GAME_DAY) >= 1:
            if r_engine <= (-delta) // 10:
                roll = ROLL_CRITICAL_FAILURE
    else:
        roll = ROLL_SUCCESS
        if remove_crit_timelimits == 1 or (game_time // ONE_GAME_DAY) >= 1:
            if r_engine <= (delta // 10) + base_crit_chance:
                roll = ROLL_CRITICAL_SUCCESS

    # 2. HOOK_ROLLCHECK: gl_throwing_bonus.ssl (FIX-219 Day-1 guard)
    if remove_crit_timelimits != 1 and game_time < ONE_GAME_DAY:
        return roll
    if delta >= 0 and is_throw_normal and pid not in NO_BONUS_PIDS:
        bonus = base_crit_chance + 15 + luck * 2
        if r_hook <= (delta // 10) + bonus:
            roll = ROLL_CRITICAL_SUCCESS
        else:
            roll = ROLL_SUCCESS
    return roll


def main() -> None:
    global LIVE, DAT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameplay", default=None, help="Explicit Fallout2_Gameplay directory")
    args = parser.parse_args()
    if args.gameplay:
        LIVE = resolve_gameplay_dir(args.gameplay)
        DAT = LIVE / "mods/ecco_top_compat.dat"
    # 1. Source & compiled INT match winning entry in ecco_top_compat.dat
    assert SSL.is_file() and INT.is_file(), "Missing gl_throwing_bonus source or .int"
    src = SSL.read_text("utf-8")
    assert "RemoveCriticalTimelimits" in src and "game_time < ONE_GAME_DAY" in src
    ents = read_dat2_directory(DAT)
    assert "scripts\\gl_throwing_bonus.int" in ents, "gl_throwing_bonus.int missing from ecco_top_compat.dat"
    m = ents["scripts\\gl_throwing_bonus.int"]
    raw = DAT.read_bytes()
    chunk = raw[m["offset"] : m["offset"] + m["pack_size"]]
    packed = zlib.decompress(chunk) if m["packed"] == 1 else chunk
    assert packed == INT.read_bytes(), "Packed gl_throwing_bonus.int != compiled .int"

    # 2. Day 1 (RemoveCriticalTimelimits=0): 0% crits even with r_hook=1, LK=10, Spear PID=7
    for gt in (0, 100, ONE_GAME_DAY - 1):
        for r in (1, 10, 50, 100):
            res = sim_roll_chain(
                game_time=gt, remove_crit_timelimits=0, delta=50, base_crit_chance=10,
                luck=10, is_throw_normal=True, pid=7, r_engine=1, r_hook=r,
            )
            assert res == ROLL_SUCCESS, f"Day-1 cap bypassed at gt={gt}, r={r}: {res}"

    # 3. Day 1 with RemoveCriticalTimelimits=1: bonus crit applies
    res_unlim = sim_roll_chain(
        game_time=0, remove_crit_timelimits=1, delta=50, base_crit_chance=5,
        luck=5, is_throw_normal=True, pid=7, r_engine=99, r_hook=35,
    )
    assert res_unlim == ROLL_CRITICAL_SUCCESS

    # 4. Day 2+ (game_time >= ONE_GAME_DAY): exact single-roll p1 = delta/10 + base + 15 + 2*LK
    # For delta=50, base=5, LK=5: threshold = 5 + 5 + 15 + 10 = 35
    crits = sum(
        1 for r in range(1, 101)
        if sim_roll_chain(
            game_time=ONE_GAME_DAY, remove_crit_timelimits=0, delta=50, base_crit_chance=5,
            luck=5, is_throw_normal=True, pid=7, r_engine=1, r_hook=r,
        ) == ROLL_CRITICAL_SUCCESS
    )
    assert crits == 35, f"Expected exact 35/100 single-roll crit rate, got {crits}"

    # 5. Miss (delta < 0), melee thrust, and no_bonus_weapon_pids (PID 4 knife) untouched
    assert sim_roll_chain(
        game_time=ONE_GAME_DAY, remove_crit_timelimits=0, delta=-10, base_crit_chance=5,
        luck=10, is_throw_normal=True, pid=7, r_engine=50, r_hook=1,
    ) == ROLL_FAILURE
    assert sim_roll_chain(
        game_time=ONE_GAME_DAY, remove_crit_timelimits=0, delta=50, base_crit_chance=5,
        luck=10, is_throw_normal=False, pid=7, r_engine=50, r_hook=1,
    ) == ROLL_SUCCESS
    assert sim_roll_chain(
        game_time=ONE_GAME_DAY, remove_crit_timelimits=0, delta=50, base_crit_chance=5,
        luck=10, is_throw_normal=True, pid=4, r_engine=50, r_hook=1,
    ) == ROLL_SUCCESS

    print(f"PASS: gl_throwing_bonus Day-1 cap & crit chain verified (int={hashlib.sha256(packed).hexdigest()[:12]}, Day1=0%, Day2+=35%)")


if __name__ == "__main__":
    main()
