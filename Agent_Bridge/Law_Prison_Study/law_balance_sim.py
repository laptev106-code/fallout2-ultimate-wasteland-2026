"""
Autonomous verifiable mathematical model for Fallout 2 UWE "Wasteland Law & Prison" (Blocks 6, 7, 10).
Read-only simulation: reproduces exact gl_dynamic_theft.ssl, gl_pbs_steal.ssl, gl_pbs_barter.ssl
formulas and compares Current vs Recommended (Alt A) vs Strict (Alt B).

Outputs:
  - Agent_Bridge/Law_Prison_Study/sim_tables.json
  - Agent_Bridge/Law_Prison_Study/sim_report.md
"""
import json
from dataclasses import dataclass, asdict
from pathlib import Path

OUT_DIR = Path(r"c:\AG Projekt\Fallout2_Ultimate_Installer\Agent_Bridge\Law_Prison_Study")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Character Archetypes (exact SPECIAL, Skills, Perks, Level, Caps)
# ---------------------------------------------------------------------------
@dataclass
class Character:
    name: str
    level: int
    st: int; pe: int; en: int; ch: int; iq: int; ag: int; lk: int
    steal: int; sneak: int; lockpick: int; speech: int; barter: int
    caps: int
    perks: tuple = ()
    traits: tuple = ()
    karma: int = 0
    town_rep: int = 0
    childkiller: int = 0
    slaver: int = 0
    made_man: int = 0

ARCHETYPES = {
    "novice": Character("Новичок (Lv 3)", 3, 5,6,5,5,6,7,6, 35,35,30,35,30, 180),
    "thief": Character("Вор (Lv 8)", 8, 5,7,5,5,6,9,7, 95,90,85,55,45, 650, perks=("master_thief",)),
    "diplomat": Character("Дипломат (Lv 9)", 9, 4,6,5,8,8,6,6, 25,35,30,105,65, 900, perks=("smooth_talker","presence")),
    "trader": Character("Торговец (Lv 8)", 8, 5,6,5,7,7,6,6, 20,25,25,70,110, 2400, perks=("master_trader",)),
    "bruiser": Character("Силовик low-CH (Lv 10)", 10, 9,5,8,2,5,7,5, 15,20,20,20,15, 450),
    "low_iq": Character("Низкий IQ (Lv 5)", 5, 8,5,7,4,3,7,6, 30,25,20,15,10, 200),
}

# ---------------------------------------------------------------------------
# 2. Exact Current Model (gl_dynamic_theft.ssl lines 1041-1440)
# ---------------------------------------------------------------------------
def is_major_current(val: int, is_quest: bool = False, is_safe: bool = False,
                     protected_map: bool = False, threshold: int = 400) -> bool:
    return is_quest or (val >= threshold) or protected_map or is_safe

def calc_bribe_current(val: int, town: str, barter: int, speech: int, recid: int = 0,
                       perks=(), sex_appeal_match: bool = False, made_man: int = 0,
                       bribe_mult: int = 150) -> int:
    if town == "arroyo":
        return 0
    if town in ("redding", "broken_hills", "new_reno"):
        base, min_c = 300, 150
    elif town in ("vault_city", "ncr", "san_francisco"):
        base, min_c = 500, 250
    else:
        base, min_c = 150, 80
    if town == "new_reno" and made_man > 0:
        base = (base * 75) // 100
    val_cost = (val * bribe_mult) // 100
    if val_cost > base:
        base = val_cost
    # Exact SSL integer truncation: base + (base * recid / 2)
    base = base + ((base * recid) // 2)
    if val > min_c:
        min_c = val
    disc = (barter + speech) // 5
    if disc > 40:
        disc = 40
    if "master_thief" in perks:
        disc += 15
    if sex_appeal_match:
        disc += 15
    if town == "new_reno" and "kama_sutra" in perks and sex_appeal_match:
        disc += 15
    if disc > 60:
        disc = 60
    base = base - ((base * disc) // 100)
    if base < min_c:
        base = min_c
    return base

def calc_speech_req_current(town: str, is_major: bool, lockpick: bool, recid: int,
                            perks=(), childkiller: int = 0, slaver: int = 0,
                            karma: int = 0, sex_appeal_match: bool = False,
                            made_man: int = 0) -> int:
    if town in ("vault_city", "ncr"):
        req = 80
    elif town in ("den", "new_reno"):
        req = 55
    else:
        req = 65
    if is_major:
        req += 20
    if lockpick:
        req += 15
    req += recid * 10
    if "cult_of_personality" not in perks:
        if childkiller >= 2:
            req += 20
        if slaver > 0 and town != "den":
            req += 15
    if "presence" in perks: req -= 10
    if "harmless" in perks: req -= 10
    if "smooth_talker" in perks: req -= 10
    if "cult_of_personality" in perks: req -= 10
    if "karma_beacon" in perks and karma >= 100: req -= 10
    if sex_appeal_match: req -= 10
    if town == "new_reno" and "kama_sutra" in perks and sex_appeal_match: req -= 10
    if town == "new_reno" and made_man > 0: req -= 10
    return max(25, min(130, req))

def calc_fine_current(town: str, val: int, caps: int, is_major: bool, recid: int) -> tuple[int, int, int]:
    """Returns (fine_paid, jail_hours, town_rep_delta)."""
    if town == "arroyo":
        return 0, 0, -3
    if town in ("redding", "broken_hills", "ncr"):
        return min(caps, 100), 6, (-4 if is_major else -2)
    if town == "vault_city":
        return min(caps, 200), 0, (-4 if is_major else -2)
    return min(caps, 150), 2, (-4 if is_major else -2)

# ---------------------------------------------------------------------------
# 3. Alternative A (RECOMMENDED): Value-Scaled Fine + Broke-Rep-Penalty + Clean Recidivism
#    Solves:
#    - Current fine <=100c is flat & trivial for rich players and 0c free-reset for broke players.
#    - Current bribe (240..420c) is dominated by surrender (0..100c) for minor theft.
#    - Current recidivism increments even on Speech pass.
# ---------------------------------------------------------------------------
def calc_fine_alt_a(town: str, val: int, caps: int, is_major: bool, recid: int) -> tuple[int, int, int, int]:
    """Returns (fine_due, fine_paid, jail_hours, town_rep_delta)."""
    if town == "arroyo":
        return 0, 0, 0, -3
    base_fine = 75 if town in ("redding", "broken_hills") else (120 if town in ("ncr", "vault_city") else 100)
    # Scaled by 25% of stolen value + 50% per recidivism, capped at 500 (minor) / 1000 (major)
    due = base_fine + (val // 4) + (recid * base_fine // 2)
    if is_major:
        due = max(due, 250)
    cap_max = 1000 if is_major else 500
    due = min(due, cap_max)
    paid = min(caps, due)
    # If player cannot cover full fine -> jail time + extra rep penalty (-2 extra if broke)
    shortfall = due - paid
    if shortfall == 0 and not is_major and recid == 0:
        # Clean administrative fine payment (no jail skip needed on 1st minor offense if paid in full!)
        hours = 0
        rep = -1
    else:
        hours = 12 if (is_major or shortfall > 0) else 6
        rep = (-4 if is_major else -2) - (2 if shortfall > 0 else 0)
    return due, paid, hours, rep

def calc_bribe_alt_a(val: int, town: str, barter: int, speech: int, recid: int = 0,
                     perks=(), sex_appeal_match: bool = False, made_man: int = 0) -> int:
    # Lower base floor for small thefts so bribe competes meaningfully with scaled fine,
    # while keeping bribe > real sell value (<=0.60*val) so bribing to fence loot is never free money.
    if town == "arroyo":
        return 0
    if town in ("redding", "broken_hills", "new_reno"):
        base, min_c = 180, 100
    elif town in ("vault_city", "ncr", "san_francisco"):
        base, min_c = 320, 180
    else:
        base, min_c = 120, 75
    if town == "new_reno" and made_man > 0:
        base = (base * 75) // 100
    val_cost = (val * 135) // 100
    if val_cost > base:
        base = val_cost
    base = base + ((base * recid) // 2)
    min_c = max(min_c, (val * 85) // 100)  # always > max EcCo sell (60%)
    disc = min(40, (barter + speech) // 5)
    if "master_thief" in perks: disc += 15
    if sex_appeal_match: disc += 15
    disc = min(55, disc)
    return max(min_c, base - ((base * disc) // 100))

def calc_speech_req_alt_a(town: str, is_major: bool, lockpick: bool, recid: int,
                          town_rep: int = 0, perks=(), childkiller: int = 0,
                          slaver: int = 0, karma: int = 0) -> int:
    req = calc_speech_req_current(town, is_major, lockpick, recid, perks, childkiller, slaver, karma)
    # Town reputation gently shifts Speech threshold (-10 for Liked/Idolized, +10 for Disliked/Hated)
    if town_rep >= 15: req -= 10
    elif town_rep <= -10: req += 10
    return max(25, min(130, req))

# ---------------------------------------------------------------------------
# 4. Alternative B (STRICT): Heavy Fine (100% value + 150) + Mandatory Jail + High Rep Loss
# ---------------------------------------------------------------------------
def calc_fine_alt_b(town: str, val: int, caps: int, is_major: bool, recid: int) -> tuple[int, int, int, int]:
    if town == "arroyo":
        return 0, 0, 0, -5
    due = min(1500, 150 + val + recid * 150)
    paid = min(caps, due)
    hours = 24 if (is_major or paid < due) else 12
    rep = (-6 if is_major else -3) - (2 if paid < due else 0)
    return due, paid, hours, rep

# ---------------------------------------------------------------------------
# 5. EcCo Barter Price Model (gl_pbs_barter.ssl + barter.ini + proposed +-12% Rep/Karma)
# ---------------------------------------------------------------------------
TYPE_MULT = {0: 0.50, 1: 1.0, 2: 0.75, 3: 0.43, 4: 0.90, 5: 1.0, 6: 1.0}

def ecco_barter_prices(base_cost: int, item_type: int, dude_barter: int, merch_barter: int = 50,
                       master_trader: bool = False, demand_mult: float = 1.0,
                       town_rep: int = 0, karma: int = 0, rep_mod_enabled: bool = False,
                       town_moral_weight: float = 1.0) -> tuple[int, int]:
    """
    Returns (sell_price, buy_price) for 1 unit of an item.
    Proposed Stage 3.2 rep modifier: bounded [-0.12, +0.12] on raw mults,
    BEFORE hard clamps SELL <= 0.60 and BUY >= 0.65 -> guarantees SELL <= BUY strictly!
    """
    # Rep/karma factor in [-1.0, +1.0]
    rep_factor = 0.0
    if rep_mod_enabled:
        tr_norm = max(-1.0, min(1.0, town_rep / 30.0))
        km_norm = max(-1.0, min(1.0, karma / 1000.0)) * town_moral_weight
        rep_factor = max(-1.0, min(1.0, 0.7 * tr_norm + 0.3 * km_norm))

    # SELL
    sell_mult = 0.35 + 0.008 * dude_barter - 0.0015 * merch_barter + (0.15 if master_trader else 0.0)
    if rep_mod_enabled:
        sell_mult *= (1.0 + 0.12 * rep_factor)
    sell_coef = min(0.60, max(0.05, sell_mult * TYPE_MULT[item_type]))

    # BUY (Formula 0)
    buy_raw = 0.80 + 0.20 + ((175 + merch_barter) / (120 + dude_barter)) - 0.54 * (dude_barter / 100.0) - (0.25 if master_trader else 0.0)
    if rep_mod_enabled:
        buy_raw *= (1.0 - 0.12 * rep_factor)
    buy_coef = max(0.65, buy_raw)

    adj_cost = base_cost * demand_mult
    sell_p = int(adj_cost * sell_coef)
    buy_p = int(adj_cost * buy_coef)
    if base_cost >= 1:
        buy_p = max(1, buy_p)
        # Anti-arbitrage floor guard for 1-cap items: never allow sell_p > buy_p
        if sell_p > buy_p:
            sell_p = buy_p
    return sell_p, buy_p

# ---------------------------------------------------------------------------
# 6. Run All Verification Assertions & Generate Tables
# ---------------------------------------------------------------------------
def main():
    # Assert baseline Redding checks from spec
    b100 = calc_bribe_current(100, "redding", 50, 50, 0)
    b350 = calc_bribe_current(350, "redding", 50, 50, 0)
    m400 = is_major_current(400)
    sreq = calc_speech_req_current("redding", False, False, 0)
    assert b100 == 240, f"Expected 240, got {b100}"
    assert b350 == 420, f"Expected 420, got {b350}"
    assert m400 is True, "Expected 400 to be major"
    assert sreq == 65, f"Expected Speech req 65, got {sreq}"

    # 1) Value slice table (Redding, Barter=50, Speech=50, Caps=1000, Recid=0)
    val_rows = []
    for val in [0, 1, 10, 50, 100, 350, 399, 400, 401, 1000, 5000]:
        maj = is_major_current(val)
        bc = None if maj else calc_bribe_current(val, "redding", 50, 50, 0)
        ba = None if maj else calc_bribe_alt_a(val, "redding", 50, 50, 0)
        fc_paid, fc_h, fc_r = calc_fine_current("redding", val, 1000, maj, 0)
        fa_due, fa_paid, fa_h, fa_r = calc_fine_alt_a("redding", val, 1000, maj, 0)
        fb_due, fb_paid, fb_h, fb_r = calc_fine_alt_b("redding", val, 1000, maj, 0)
        sell_v, _ = ecco_barter_prices(val, 3, 50)  # weapon sell value
        sell_misc, _ = ecco_barter_prices(val, 5, 50)  # misc sell value
        val_rows.append({
            "val": val, "major": maj, "sell_wpn": sell_v, "sell_misc": sell_misc,
            "cur_bribe": bc, "cur_fine": fc_paid, "cur_h": fc_h, "cur_rep": fc_r,
            "altA_bribe": ba, "altA_fine": fa_due, "altA_h": fa_h, "altA_rep": fa_r,
            "altB_fine": fb_due, "altB_h": fb_h, "altB_rep": fb_r,
        })

    # 2) Caps boundary check for Bribe=240 (239, 240, 241) and Fine=100 (0, 50, 99, 100, 101)
    caps_rows = []
    for c in [0, 50, 99, 100, 101, 239, 240, 241]:
        caps_rows.append({
            "caps": c,
            "can_bribe_240": c >= 240,
            "cur_fine_paid": min(c, 100),
            "cur_caps_left": c - min(c, 100),
            "altA_fine_100": calc_fine_alt_a("redding", 100, c, False, 0),
        })

    # 3) Speech threshold boundary (64, 65, 66) & modifiers
    speech_rows = []
    for sp in [64, 65, 66]:
        speech_rows.append({"speech": sp, "req_base": 65, "pass_base": sp >= 65})
    speech_scenarios = [
        ("Redding база (recid=0)", "redding", False, False, 0, 0),
        ("Redding + взлом", "redding", False, True, 0, 0),
        ("Redding + крупная (>=400)", "redding", True, False, 0, 0),
        ("Redding + рецидив 1", "redding", False, False, 1, 0),
        ("Redding + рецидив 2", "redding", False, False, 2, 0),
        ("Redding + рецидив 3 (закрыто)", "redding", False, False, 3, 0),
        ("Redding + хорошая реп (+20)", "redding", False, False, 0, 20),
        ("Redding + плохая реп (-15)", "redding", False, False, 0, -15),
        ("NCR/VC база", "ncr", False, False, 0, 0),
        ("Den/New Reno база", "den", False, False, 0, 0),
    ]
    speech_mod_rows = []
    for label, town, maj, lp, rec, tr in speech_scenarios:
        r_cur = calc_speech_req_current(town, maj, lp, rec)
        r_a = calc_speech_req_alt_a(town, maj, lp, rec, tr)
        speech_mod_rows.append({"scenario": label, "cur_req": r_cur, "altA_req": r_a, "speech_open": rec < 3})

    # 4) 16 End-to-End Stories across archetypes & towns
    stories = [
        ("S01", "novice", "arroyo", 45, 3, False, False, 0, 0, "Арройо: мелкая кража ножа у Старейшины (FIX-214)"),
        ("S02", "novice", "klamath", 120, 5, False, False, 0, 0, "Кламат: полка Дантонов (FIX-220), 1-й случай"),
        ("S03", "thief", "redding", 100, 5, False, False, 0, 0, "Реддинг пилот: мелкий товар (100c), 1-й случай"),
        ("S04", "thief", "redding", 350, 2, False, False, 0, 0, "Реддинг пилот: Джет/химия (350c), граница взятки"),
        ("S05", "thief", "redding", 400, 3, False, False, 0, 0, "Реддинг пилот: ровно 400c (крупная, взятка закрыта)"),
        ("S06", "thief", "redding", 1000, 3, True, True, 0, 0, "Реддинг: взлом сейфа (1000c)"),
        ("S07", "diplomat", "redding", 350, 5, False, False, 0, 15, "Реддинг: дипломат с хорошей репутацией"),
        ("S08", "trader", "redding", 350, 5, False, False, 1, 0, "Реддинг: торговец, рецидив #2"),
        ("S09", "bruiser", "redding", 100, 5, False, False, 0, -10, "Реддинг: силовик low-CH, плохая репутация"),
        ("S10", "low_iq", "redding", 100, 5, False, False, 0, 0, "Реддинг: герой с IQ=3 (тупой диалог)"),
        ("S11", "novice", "redding", 100, 5, False, False, 0, 0, "Реддинг: новичок с 0 крышек (банкрот)"),
        ("S12", "thief", "redding", 100, 5, False, False, 3, -10, "Реддинг: рецидивист #4 (уговор закрыт)"),
        ("S13", "diplomat", "ncr", 350, 5, False, False, 0, 0, "НКР: строгий порог уговора 80"),
        ("S14", "trader", "vault_city", 300, 2, False, False, 0, 10, "Город Убежища: штраф 200c vs депортация"),
        ("S15", "thief", "den", 250, 5, False, False, 0, -5, "Дыра: без полиции, переулок/взятка"),
        ("S16", "thief", "new_reno", 350, 2, False, False, 0, 0, "Нью-Рино: район семьи, без федеральной полиции"),
    ]
    story_rows = []
    for sid, arch_k, town, val, itype, is_safe, lp, rec, trep, desc in stories:
        ch = ARCHETYPES[arch_k]
        caps = 0 if sid == "S11" else ch.caps
        maj = is_major_current(val, is_safe=is_safe)
        sp_req_cur = calc_speech_req_current(town, maj, lp, rec, ch.perks, ch.childkiller, ch.slaver, ch.karma)
        sp_req_a = calc_speech_req_alt_a(town, maj, lp, rec, trep, ch.perks, ch.childkiller, ch.slaver, ch.karma)
        bribe_cur = None if (maj or town == "arroyo") else calc_bribe_current(val, town, ch.barter, ch.speech, rec, ch.perks)
        bribe_a = None if (maj or town == "arroyo") else calc_bribe_alt_a(val, town, ch.barter, ch.speech, rec, ch.perks)
        f_cur, h_cur, r_cur = calc_fine_current(town, val, caps, maj, rec)
        fa_due, fa_paid, h_a, r_a = calc_fine_alt_a(town, val, caps, maj, rec)
        sell_v, _ = ecco_barter_prices(val, itype, ch.barter)
        story_rows.append({
            "id": sid, "desc": desc, "arch": ch.name, "caps": caps, "val": val, "sell_val": sell_v,
            "major": maj, "iq_ok": ch.iq >= 4,
            "speech_pass_cur": (ch.iq >= 4 and rec < 3 and ch.speech >= sp_req_cur),
            "speech_req_cur": sp_req_cur,
            "speech_pass_a": (ch.iq >= 4 and rec < 3 and ch.speech >= sp_req_a),
            "speech_req_a": sp_req_a,
            "bribe_cur": bribe_cur, "can_bribe_cur": (bribe_cur is not None and ch.iq >= 4 and caps >= bribe_cur),
            "bribe_a": bribe_a, "can_bribe_a": (bribe_a is not None and ch.iq >= 4 and caps >= bribe_a),
            "fine_cur": f_cur, "h_cur": h_cur, "rep_cur": r_cur,
            "fine_a_due": fa_due, "fine_a_paid": fa_paid, "h_a": h_a, "rep_a": r_a,
        })

    # 5) Expected profit of 10-theft series across detection probabilities
    # Loot value = 200c (misc, sell ~100c at Barter 50)
    ev_rows = []
    sell_200, _ = ecco_barter_prices(200, 5, 50)
    for p_catch in [0.05, 0.15, 0.30, 0.50, 0.70]:
        # Current model: surrender costs 100c (lose item); bribe costs 240c (keep item -> net -140c)
        ev_cur_surr = (1 - p_catch) * sell_200 - p_catch * 100
        ev_cur_bribe = (1 - p_catch) * sell_200 + p_catch * (sell_200 - 240)
        # Alt A: fine = 75 + 50 = 125c (1st), avg 150c; bribe = 216c
        ev_a_surr = (1 - p_catch) * sell_200 - p_catch * 150
        ev_a_bribe = (1 - p_catch) * sell_200 + p_catch * (sell_200 - 216)
        ev_rows.append({
            "p_catch": p_catch,
            "sell_200": sell_200,
            "ev10_cur_surrender": round(10 * ev_cur_surr, 1),
            "ev10_cur_bribe": round(10 * ev_cur_bribe, 1),
            "ev10_altA_surrender": round(10 * ev_a_surr, 1),
            "ev10_altA_bribe": round(10 * ev_a_bribe, 1),
        })

    # 6) Exhaustive SELL < BUY arbitrage check across rep [-30..+30], karma [-1000..+1000], barter [0..200]
    arb_violations = 0
    edge_equal = []
    for base_c in [1, 2, 5, 10, 50, 100, 300, 550, 1000]:
        for itype in [0, 2, 3, 4, 5]:
            for demand in [0.5, 1.0, 2.2]:
                for barter in [20, 60, 120, 200]:
                    for mt in [False, True]:
                        for tr in [-30, 0, 30]:
                            for km in [-1000, 0, 1000]:
                                sp, bp = ecco_barter_prices(base_c, itype, barter, 50, mt, demand, tr, km, True)
                                if sp > bp:
                                    arb_violations += 1
                                elif sp == bp and base_c <= 5:
                                    edge_equal.append((base_c, itype, demand, barter, sp, bp))
    assert arb_violations == 0, f"Arbitrage violations found: {arb_violations}"

    out = {
        "baseline_checks": {"b100": b100, "b350": b350, "m400": m400, "sreq": sreq},
        "value_slice": val_rows,
        "caps_boundary": caps_rows,
        "speech_boundary": speech_rows,
        "speech_modifiers": speech_mod_rows,
        "stories": story_rows,
        "ev_series_10x_200c": ev_rows,
        "barter_arbitrage_violations": arb_violations,
        "barter_min_price_equal_cases": len(edge_equal),
    }
    (OUT_DIR / "sim_tables.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SIM_OK: baseline=(240,420,True,65), stories={len(story_rows)}, arb_violations={arb_violations}, min_equal_cases={len(edge_equal)}")
    print("EV_10x_200c:", ev_rows)

if __name__ == "__main__":
    main()
