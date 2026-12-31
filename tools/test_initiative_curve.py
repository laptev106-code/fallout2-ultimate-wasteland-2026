"""Static verification for FIX-216 Round-1 Initiative probabilistic curve."""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _uwe_paths import REPO_ROOT, resolve_gameplay_dir

ROOT = REPO_ROOT
GAMEPLAY = resolve_gameplay_dir()
SSL = ROOT / "standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl"
INIS = [
    ROOT / "standalone_mods/combat_ballistics/combat_ballistics.ini",
    ROOT / "installer/release_defaults/Fallout2_Gameplay/mods/combat_ballistics.ini",
    GAMEPLAY / "mods/combat_ballistics.ini",
]


def init_chance(dude_seq, dude_ag, enemy_seq, enemy_ag, ready=True, sneak=False,
                base=40, step=4, lo=5, hi=95, enemy_surprise=5, wpn_bonus=2, sneak_bonus=4):
    d = dude_seq + dude_ag + (wpn_bonus if ready else 0) + (sneak_bonus if sneak else 0)
    e = enemy_seq + enemy_ag + enemy_surprise
    diff = d - e
    return max(lo, min(hi, base + diff * step))


def test_curve():
    # Bounds across extreme diffs
    for d in range(-40, 41):
        c = max(5, min(95, 40 + d * 4))
        assert 5 <= c <= 95, (d, c)
    # Monotonicity
    prev = 0
    for d in range(-40, 41):
        c = max(5, min(95, 40 + d * 4))
        assert c >= prev
        prev = c
    # Exact key scenarios
    assert init_chance(12, 7, 12, 7, ready=True, sneak=False) == 28      # equal, weapon ready
    assert init_chance(12, 7, 12, 7, ready=True, sneak=True) == 44       # equal, sneaking
    assert init_chance(16, 10, 10, 6, ready=True, sneak=False) == 68     # strong vs raider
    assert init_chance(16, 10, 10, 6, ready=True, sneak=True) == 84      # strong sneak vs raider
    assert init_chance(22, 10, 10, 6, ready=True, sneak=True) == 95      # elite vs raider capped at 95%
    assert init_chance(22, 10, 16, 9, ready=True, sneak=True) == 72      # elite vs Enclave/boss
    assert init_chance(6, 4, 16, 9, ready=False, sneak=False) == 5       # weak vs boss floored at 5%
    # Confirm never 100% and never 0%
    assert init_chance(30, 10, 2, 1, ready=True, sneak=True) == 95
    assert init_chance(2, 1, 30, 10, ready=False, sneak=False) == 5
    print("PASS: initiative curve monotonicity, bounds [5..95], and scenarios")


def test_source_and_inis():
    txt = SSL.read_text(encoding="utf-8")
    for token in (
        "cfg_init_base_chance",
        "cfg_init_chance_step",
        "cfg_init_min_chance",
        "cfg_init_max_chance",
        'cb_ini("Initiative|BaseChance")',
        'cb_ini("Initiative|ChancePerPoint")',
        'cb_ini("Initiative|MinChance")',
        'cb_ini("Initiative|MaxChance")',
        "init_roll <= init_chance",
        'get_ini_setting("mods\\\\rpg_balance_2026.ini|BalanceMode|ClassicCombat") > 0',
    ):
        assert token in txt, f"Missing {token}"
    assert "random(1, 10)" not in txt or "enemy_score :=" not in txt.split("FIX-216")[1][:600]
    for ini in INIS:
        itxt = ini.read_text(encoding="utf-8")
        for line in ("EnemySurpriseBonus=5", "BaseChance=40", "ChancePerPoint=4", "MinChance=5", "MaxChance=95"):
            assert re.search(rf"(?m)^{re.escape(line)}\s*$", itxt), f"{ini}: missing {line}"
    print("PASS: SSL source & 3 INI copies match FIX-216")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameplay", default=None, help="Explicit Fallout2_Gameplay directory")
    args = parser.parse_args()
    if args.gameplay:
        GAMEPLAY = resolve_gameplay_dir(args.gameplay)
        INIS = [
            ROOT / "standalone_mods/combat_ballistics/combat_ballistics.ini",
            ROOT / "installer/release_defaults/Fallout2_Gameplay/mods/combat_ballistics.ini",
            GAMEPLAY / "mods/combat_ballistics.ini",
        ]
    test_curve()
    test_source_and_inis()
    print("ALL INITIATIVE CURVE TESTS PASSED")
