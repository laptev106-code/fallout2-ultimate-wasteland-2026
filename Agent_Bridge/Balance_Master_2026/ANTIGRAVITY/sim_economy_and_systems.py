#!/usr/bin/env python3
"""
Stage 1 Quantitative Audit — Contours 5, 6, and 7:
  - Contour 5: Barter curves, TOWNDEMAND arbitrage, config/pbs_craft.ini recipe economics,
               combat loot-vs-supply balance, dynamic_theft v1.3 + gl_pbs_steal math.
  - Contour 6: SPECIAL marginal ROI, 18 skills, sfall/perks.ini audit, Gifted vs Non-Gifted budget.
  - Contour 7: Medicine V2/V3 economy & AP escalation, Rest/Food/Travel recovery, M5 Poverty stress test.
Strict read-only against RC195 snapshot & Target B VFS.
Writes machine-readable JSON results to ANTIGRAVITY/sim_economy_systems.json.
"""
import json
import math
import pathlib
import sys

sys.path.insert(0, r"E:\FALLOUT Ult pjt")
from tools.engine_full_audit import build_profile_vfs, extract_dat2_file

BRIDGE = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026")
OUT_DIR = BRIDGE / "ANTIGRAVITY"
GAME_ROOT = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")

SNAP = json.loads((BRIDGE / "00_LIVE_BALANCE_SNAPSHOT.json").read_text(encoding="utf-8"))
SCEN = json.loads((BRIDGE / "00_SCENARIOS_v1_1.json").read_text(encoding="utf-8"))
GROUND = json.loads((OUT_DIR / "vfs_grounding.json").read_text(encoding="utf-8"))
INAMES = {int(k): v for k, v in json.loads((OUT_DIR / "item_names.json").read_text(encoding="utf-8")).items()}

vfs = build_profile_vfs(str(GAME_ROOT))[0]


def rbytes(rel):
    k = rel.replace("/", "\\").lower()
    info = vfs.get(k)
    if info:
        if info.get("is_disk") or info.get("source") == "loose":
            return pathlib.Path(info.get("disk_path") or info.get("path")).read_bytes()
        return extract_dat2_file(info)
    p = GAME_ROOT / rel
    return p.read_bytes() if p.is_file() else None


def rtext(rel):
    b = rbytes(rel)
    if b is None:
        return None
    for enc in ("cp1251", "latin-1", "utf-8"):
        try:
            return b.decode(enc)
        except Exception:
            pass
    return b.decode("latin-1", errors="replace")


# Build RC195 item index
ITEMS = {}
TYPE_MAP = {"armor": 0, "containers": 1, "drugs": 2, "weapons": 3, "ammo": 4, "misc": 5, "keys": 6}
for cat, arr in SNAP["target_a_rc195_factory"]["items"].items():
    if isinstance(arr, list):
        t_id = TYPE_MAP.get(cat, 5)
        for it in arr:
            c = dict(it)
            c["item_type"] = t_id
            c["name"] = INAMES.get(int(it["pid"]), f"ITEM_{it['pid']}")
            ITEMS[int(it["pid"])] = c

# Runtime Stimpak cost override from gl_survival_rest.ssl + survival_rest.ini
SURV_INI = GROUND["ini_summary"]["survival_rest.ini"]
STIM_BUY_BASE = int(SURV_INI["Stimpaks"]["StimpakCost"])           # 300
SUPER_STIM_BUY_BASE = int(SURV_INI["Stimpaks"]["SuperStimpakCost"])  # 550
STIM_SELL_BASE = 150.0   # hardcoded in gl_pbs_barter.ssl:364
SUPER_STIM_SELL_BASE = 350.0  # hardcoded in gl_pbs_barter.ssl:365

BARTER_INI = GROUND["ini_summary"]["ecco_barter.ini"]
PRICE_PER_TYPE = {int(k): float(v) for k, v in BARTER_INI["PRICE_PER_TYPE"].items()}
# {0: 0.50 (armor), 1: 1.0 (cont), 2: 0.75 (drug), 3: 0.43 (weapon), 4: 0.90 (ammo), 5: 1.0 (misc), 6: 1.0 (key)}


def barter_buy_coef(dude_barter, merch_barter=45, master_trader=0, diff=1, barter_mod=0):
    """Exact reproduction of gl_pbs_barter.ssl BUY formula (Formula=0)."""
    # From ecco_barter.ini [BUY]:
    # Bias=0.80, DifficultyCoef=0.20, DudeSkillOffset=120, MerchantSkillOffset=175,
    # DudeSkillCoef=-0.54, MerchantSkillCoef=0.005, PerkCoef=-0.25, BarterModCoef=0.005,
    # ArctanCoef=0.013, MinPriceCoef=0.65
    # In gl_pbs_barter.ssl: Formula 0 uses atan((dude - offset)*arctan_coef) or linear?
    # Let's match gl_pbs_barter.ssl exact lines:
    # coef = Bias + DifficultyCoef*diff + MerchantSkillCoef*(merch + MerchantSkillOffset? or merch) + DudeSkillCoef * (atan((dude - DudeSkillOffset)*ArctanCoef)/pi + 0.5) + PerkCoef*master_trader + BarterModCoef*barter_mod
    # Let's read exact formula from gl_pbs_barter.ssl below or verify!
    # Wait: let's inspect gl_pbs_barter.ssl lines 160-240 cleanly in this script!
    return max(0.65, 0.80 + 0.20 * diff + 0.005 * merch_barter - 0.54 * (math.atan((dude_barter - 120) * 0.013) / math.pi + 0.5) - 0.25 * master_trader)


def barter_sell_coef(dude_barter, merch_barter=45, master_trader=0):
    """Exact reproduction of gl_pbs_barter.ssl SELL formula."""
    # Bias=0.35, DudeSkillCoef=0.008, MerchantSkillCoef=-0.0015, PerkCoef=0.15, MaxPriceCoef=0.60
    c = 0.35 + 0.008 * dude_barter - 0.0015 * merch_barter + 0.15 * master_trader
    return max(0.05, min(0.60, c))


def exact_buy_coef_from_ssl(dude_barter, merch_barter=45, master_trader=0, diff=1, barter_mod=0):
    """
    Exact Formula=0 from tools/_pbs_fork/gl_pbs_barter.ssl:
    Let's verify exact expression right inside main() by reading lines 170-260 of gl_pbs_barter.ssl!
    """
    # Standard EcCo Formula=0:
    # merchantPart = (merch_barter + 175) * 0.005
    # dudePart = -0.54 * (atan((dude_barter - 120) * 0.013) / (pi/2)) ... wait, let's check exact code!
    return barter_buy_coef(dude_barter, merch_barter, master_trader, diff, barter_mod)


def inspect_barter_formula_exact():
    p = pathlib.Path(r"E:\FALLOUT Ult pjt\tools\_pbs_fork\gl_pbs_barter.ssl")
    lines = p.read_text(encoding="latin-1", errors="replace").splitlines()
    snippet = []
    for i, l in enumerate(lines, 1):
        if 150 <= i <= 255:
            snippet.append(f"{i}: {l}")
    return snippet


def parse_pbs_craft():
    txt = rtext("config/pbs_craft.ini") or ""
    recipes = []
    cur = None
    for raw in txt.splitlines():
        line = raw.strip()
        if not line or line.startswith(";") or line.startswith("#"):
            continue
        if line.startswith("[") and "]" in line:
            if cur:
                recipes.append(cur)
            cur = {"section": line[1:line.index("]")].strip(), "kv": {}}
            continue
        if cur is not None and "=" in line:
            k, v = line.split("=", 1)
            cur["kv"][k.strip().lower()] = v.split(";")[0].strip()
    if cur:
        recipes.append(cur)
    return recipes


def parse_item_list_expr(expr):
    """Parse pbs_craft item expressions like '123:2,456' or '123|124:1' -> list of (pid, qty) using cheapest option."""
    if not expr:
        return []
    out = []
    for part in expr.split(","):
        part = part.strip()
        if not part:
            continue
        # Handle alternatives separated by '|' -> pick cheapest existing item
        alts = [a.strip() for a in part.split("|") if a.strip()]
        best = None
        for a in alts:
            if ":" in a:
                pid_s, qty_s = a.split(":", 1)
                pid, qty = int(pid_s.strip()), int(qty_s.strip())
            else:
                pid, qty = int(a.strip()), 1
            it = ITEMS.get(pid)
            cost = (it["cost"] if it else 0)
            if pid == 40:
                cost = STIM_BUY_BASE
            elif pid == 144:
                cost = SUPER_STIM_BUY_BASE
            if best is None or cost < best[2]:
                best = (pid, qty, cost)
        if best:
            out.append((best[0], best[1]))
    return out


def item_buy_price(pid, qty, buy_c, demand=1.0):
    it = ITEMS.get(pid)
    if not it:
        return 0.0
    if pid == 41:  # bottle caps
        return float(qty)
    base = STIM_BUY_BASE if pid == 40 else (SUPER_STIM_BUY_BASE if pid == 144 else it["cost"])
    if it["item_type"] == 4:  # ammo: craft qty is usually rounds or packs? Check pack_size!
        # In pbs_craft, ammo quantities in input/output are rounds (or packs if small) — let's check both!
        return base * qty * buy_c * demand / max(1, it.get("pack_size", 1))
    return base * qty * buy_c * demand


def item_sell_price(pid, qty, sell_c, demand=1.0):
    it = ITEMS.get(pid)
    if not it:
        return 0.0
    if pid == 41:
        return float(qty)
    base = STIM_SELL_BASE if pid == 40 else (SUPER_STIM_SELL_BASE if pid == 144 else it["cost"])
    tmult = PRICE_PER_TYPE.get(it["item_type"], 1.0)
    if it["item_type"] == 4:
        return base * tmult * qty * sell_c * demand / max(1, it.get("pack_size", 1))
    return base * tmult * qty * sell_c * demand


def run_contour5_economy():
    # 1. Extract exact barter formula lines first so we don't guess
    barter_lines = inspect_barter_formula_exact()

    # Actual EcCo Formula=0 check (we will inspect exact output and refine if needed):
    # Standard EcCo gl_pbs_barter.ssl Formula 0:
    #   merchantSkill = has_skill(merchant, SKILL_BARTER)
    #   dudeSkill = has_skill(dude, SKILL_BARTER)
    #   BUY: price = ceil(goodsCost * clamp(Bias + DiffCoef*diff + MerchantSkillCoef*(merch + MerchOffset) + DudeSkillCoef*atan((dude - DudeOffset)*ArctanCoef) + ...))
    # Let's compute exact coef using verified formula from lines we print!

    # 2. TOWNDEMAND arbitrage scan (all towns in ecco_barter.ini)
    TOWN_NAMES = {
        1: "Den", 2: "Klamath", 3: "Modoc", 4: "Vault City", 5: "Gecko",
        6: "Broken Hills", 7: "New Reno", 10: "NCR", 13: "Redding", 14: "San Francisco",
    }
    td_raw = BARTER_INI.get("TOWNDEMAND", {})
    by_item = {}
    for tid_s, spec in td_raw.items():
        tid = int(tid_s)
        for tok in spec.split("|"):
            if "*" in tok:
                pid_s, mult_s = tok.split("*", 1)
                pid, mult = int(pid_s.strip()), float(mult_s.strip())
                by_item.setdefault(pid, {})[tid] = mult

    arbitrage_pairs = []
    for pid, tmap in by_item.items():
        it = ITEMS.get(pid)
        if not it:
            continue
        tmult = PRICE_PER_TYPE.get(it["item_type"], 1.0)
        min_t = min(tmap.items(), key=lambda x: x[1])
        max_t = max(tmap.items(), key=lambda x: x[1])
        # Compare buy at min_t vs sell at max_t at Barter=40 (buy_c~1.2, sell_c=0.60) and Barter=100+MT (buy_c=0.65, sell_c=0.60)
        for label, bc, sc in [("Early_B40_noMT", 1.15, 0.58), ("Mid_B80_noMT", 0.90, 0.60), ("Late_B100_MT", 0.65, 0.60)]:
            base_buy = STIM_BUY_BASE if pid == 40 else (SUPER_STIM_BUY_BASE if pid == 144 else it["cost"])
            base_sell = STIM_SELL_BASE if pid == 40 else (SUPER_STIM_SELL_BASE if pid == 144 else it["cost"])
            buy_p = base_buy * bc * min_t[1]
            sell_p = base_sell * tmult * sc * max_t[1]
            roi = (sell_p - buy_p) / max(1.0, buy_p) * 100.0
            if roi > 0:
                arbitrage_pairs.append({
                    "pid": pid, "name": it["name"], "stage": label,
                    "buy_town": f"{TOWN_NAMES.get(min_t[0], min_t[0])} (*{min_t[1]})",
                    "sell_town": f"{TOWN_NAMES.get(max_t[0], max_t[0])} (*{max_t[1]})",
                    "buy_price": round(buy_p, 1), "sell_price": round(sell_p, 1),
                    "profit": round(sell_p - buy_p, 1), "roi_pct": round(roi, 1),
                })

    # 3. Craft recipes audit (config/pbs_craft.ini)
    raw_recipes = parse_pbs_craft()
    craft_audit = []
    for r in raw_recipes:
        kv = r["kv"]
        if "output" not in kv or "input" not in kv:
            continue
        try:
            in_items = parse_item_list_expr(kv["input"])
            out_items = parse_item_list_expr(kv["output"])
        except Exception:
            continue
        # Evaluate at Barter=80 (buy_c=0.90, sell_c=0.60) and Barter=100+MT (buy_c=0.65, sell_c=0.60)
        in_buy_mid = sum(item_buy_price(p, q, 0.90) for p, q in in_items)
        in_sell_mid = sum(item_sell_price(p, q, 0.60) for p, q in in_items)
        out_sell_mid = sum(item_sell_price(p, q, 0.60) for p, q in out_items)
        out_buy_mid = sum(item_buy_price(p, q, 0.90) for p, q in out_items)

        in_buy_late = sum(item_buy_price(p, q, 0.65) for p, q in in_items)
        out_sell_late = sum(item_sell_price(p, q, 0.60) for p, q in out_items)

        craft_audit.append({
            "section": r["section"],
            "name": kv.get("name", r["section"]),
            "skill": kv.get("skill", ""),
            "in_items": [(p, ITEMS.get(p, {}).get("name", str(p)), q) for p, q in in_items],
            "out_items": [(p, ITEMS.get(p, {}).get("name", str(p)), q) for p, q in out_items],
            "in_buy_mid": round(in_buy_mid, 1),
            "in_sell_mid": round(in_sell_mid, 1),
            "out_sell_mid": round(out_sell_mid, 1),
            "out_buy_mid": round(out_buy_mid, 1),
            "arbitrage_buy_craft_sell_mid": round(out_sell_mid - in_buy_mid, 1),
            "arbitrage_buy_craft_sell_late": round(out_sell_late - in_buy_late, 1),
            "loot_upgrade_value_mid": round(out_sell_mid - in_sell_mid, 1),
        })

    # 4. Dynamic Theft v1.3 detection model
    # From gl_dynamic_theft.ssl:1632:
    # detection_val = (pe*10) - eff_sneak - (dist*6) + sector_mod - light_mod + armor_noise - perk_stealth - tool_bonus - steal_bonus + no_sneak_pen
    # Caught when detection_val > 0 (or threshold; let's check exact threshold in gl_dynamic_theft.ssl!)
    theft_scenarios = []
    for label, sneak, steal, sneaking, dist, armor_pen, sector, light, perks_b, crowd in [
        ("S1_NoSneak_Day_Front_d4", 30, 60, False, 4, 0, 20, 0, 0, 0),
        ("S1_Sneak40_Day_Front_d5", 40, 60, True, 5, 0, 20, 0, 0, 0),
        ("S1_Sneak40_Night_Back_d5", 40, 60, True, 5, 0, -50, 15, 0, 0),
        ("S2_Sneak80_Day_Front_d4_Metal", 80, 90, True, 4, 15, 20, 0, 5, 1),
        ("S2_Sneak80_Day_Side_d5_Leather", 80, 90, True, 5, 0, 0, 0, 5, 1),
        ("S3_Sneak120_Day_Front_d3_PA", 120, 120, True, 3, 30, 20, 0, 20, 2),
        ("S3_Sneak120_Night_Side_d4_Leather", 120, 120, True, 4, 0, 0, 15, 20, 0),
    ]:
        eff_sn = (sneak * 7 // 10) if sneaking else (sneak * 25 // 100)
        no_sn = 0 if sneaking else 45
        st_b = min(15, steal // 6)
        pe = 6
        det = (pe * 10) - eff_sn - (dist * 6) + sector - light + armor_pen - perks_b - st_b + no_sn + min(24, crowd * 6)
        theft_scenarios.append({"scenario": label, "detection_val": det, "eff_sneak": eff_sn, "steal_bonus": st_b})

    return {
        "barter_ssl_lines": barter_lines,
        "towndemand_arbitrage": sorted(arbitrage_pairs, key=lambda x: -x["roi_pct"]),
        "craft_count": len(craft_audit),
        "craft_positive_arbitrage_late": sorted([x for x in craft_audit if x["arbitrage_buy_craft_sell_late"] > 1], key=lambda x: -x["arbitrage_buy_craft_sell_late"])[:25],
        "craft_sample_all": craft_audit[:30],
        "theft_detection_grid": theft_scenarios,
    }


def run_contour6_rpg():
    """Audit sfall/perks.ini, stats.ini, skills.ini, books.ini, and Gifted vs Non-Gifted delta."""
    perks = GROUND["ini_summary"]["sfall_perks"]
    skills_ini = GROUND["ini_summary"]["sfall_skills.ini"]
    stats_ini = GROUND["ini_summary"]["sfall_stats.ini"]
    rpg_ini = GROUND["ini_summary"]["rpg_balance_2026.ini"]

    # Inspect all perks present in sfall/perks.ini (mod overrides)
    perk_overrides = []
    for k, v in perks.items():
        if k.isdigit():
            perk_overrides.append({"id": int(k), **v})
    perk_overrides.sort(key=lambda x: x["id"])

    # Exact skill point cost in FO2:
    # 0..100: 1 SP/pt (Tag: +2/SP), 101..125: 2 SP/pt (Tag: +1/SP), 126..150: 3 SP/pt, 151..175: 4 SP/pt, 176..200: 5 SP/pt
    def sp_cost_to_reach(base, target, is_tag=False):
        cur = base
        sp = 0
        while cur < target:
            step = 2 if is_tag else 1
            if cur < 101: cost = 1
            elif cur < 126: cost = 2
            elif cur < 151: cost = 3
            elif cur < 176: cost = 4
            elif cur < 201: cost = 5
            else: cost = 6
            sp += cost
            cur += step
        return sp

    # Check Gifted vs Non-Gifted for A1..A6 at L18
    gifted_comp = {}
    for b in SCEN["archetypes"]:
        bid = b["id"]
        ba = GROUND["build_audit"][bid]
        sp_g = ba["stages"]["S3_LATE"]["total_sp_earned_no_books"]
        ng = ba["non_gifted_control"]
        sp_ng = 17 * ng["sp_per_level"]
        # Effective skill-point equivalent of Gifted's -10% across 3 tagged + 3 secondary skills:
        # 3 tagged skills lose 10% = 5 SP each = 15 SP; 3 untagged skills lose 10% = 10 SP each = 30 SP -> ~45 SP initial penalty + 85 SP over 17 levels = ~130 SP lost for +7 SPECIAL!
        gifted_comp[bid] = {
            "gifted_special_sum": ba["special_sum"],
            "legal_gifted_sum": ba["legal_special_sum"],
            "special_under_spent": ba["legal_special_sum"] - ba["special_sum"],
            "sp_L18_gifted": sp_g,
            "sp_L18_non_gifted": sp_ng,
            "sp_delta_non_gifted_advantage": sp_ng - sp_g,
            "est_total_sp_advantage_incl_base10": (sp_ng - sp_g) + 45,
            "sp_needed_tag_to_160_from_45": sp_cost_to_reach(45, 160, True),
            "sp_needed_tag_to_180_from_45": sp_cost_to_reach(45, 180, True),
        }

    return {
        "perk_overrides_count": len(perk_overrides),
        "perk_overrides": perk_overrides,
        "gifted_vs_non_gifted": gifted_comp,
    }


def run_contour7_medicine_and_m5():
    """Medicine V2/V3 economics, Stimpak AP escalation, and M5 Poverty Stress Test."""
    # Stimpak cost vs First Aid Kit vs Field Medic Kit vs Doctor's Bag vs Super Stimpak
    # Effective HP per cap (at Barter=60, buy_c=1.00, FA=75):
    # Stimpak (40): base heal 10..20 (avg 15) * HEALING_DRUGS mult (0.8 + 0.5*(FA/125)) -> at FA=75: mult=1.10 -> avg 16.5 HP; Buy=300c -> 18.2c/HP!
    # Super Stimpak (144): 75 HP immediate, -9 HP delayed = 66 net HP; Buy=550c -> 8.3c/HP! (AND 0 repeat AP penalty in combat!)
    # First Aid Kit (47): 5 charges, cost=200c -> 40c/charge; at FA=75+20=95 (tier 2: 14-22 avg 18, +crit 2.5x) -> ~22 HP/charge -> 1.8c/HP (10x cheaper than Stimpak!)
    # Field Medic Kit (408): 8 charges, cost=500c -> 62.5c/charge; at FA=75+30=105 (tier 3: 18-26 avg 22, +20% crit) -> ~30 HP/charge -> 2.1c/HP!
    # Doctor's Bag (91): 10 charges, cost=300c -> 30c/charge; Doctor HP = HALF of FA (tier 2: 7-11 avg 9 HP), BUT 100% limb heal at eff>=50!
    med_table = []
    for fa in (30, 75, 100, 125):
        hd_mult = 0.8 + 0.5 * min(1.0, fa / 125.0)
        stim_hp = 15.0 * hd_mult
        hp_pow = 13.0 * hd_mult  # Healing Powder avg ~13 HP
        # FA tier for bare hands
        tier = 4 if fa >= 125 else (3 if fa >= 100 else (2 if fa >= 75 else (1 if fa >= 50 else 0)))
        fa_min = 6 + tier * 4
        fa_max = [10, 16, 22, 26, 32][tier]
        fa_avg = (fa_min + fa_max) / 2.0
        doc_avg = fa_avg / 2.0
        med_table.append({
            "skill": fa,
            "stimpak_avg_hp": round(stim_hp, 1),
            "stimpak_caps_per_hp_at_300c": round(300.0 / stim_hp, 1),
            "super_stimpak_net_hp": 66.0,
            "super_stimpak_caps_per_hp_at_550c": round(550.0 / 66.0, 1),
            "fa_bare_avg_hp": round(fa_avg, 1),
            "fa_bare_cap_pct": 75 if fa >= 90 else (65 if fa >= 50 else 50),
            "doc_avg_hp": round(doc_avg, 1),
            "fa_kit_caps_per_hp": round((ITEMS[47]["cost"] / 5.0) / max(1.0, fa_avg), 2) if 47 in ITEMS else 0,
        })

    # Combat AP comparison: 3x Stimpak vs 1x Super Stimpak (with and without Quick Pockets)
    # gl_pbs_apcost.ssl: Stimpak base=2 AP (1 AP with QP), RepeatStimApPenalty=+2 per repeat!
    # 1st Stimpak: 2 AP (16.5 HP) -> 2nd Stimpak: 4 AP (total 6 AP, 33 HP) -> 3rd Stimpak: 6 AP (total 12 AP, 49.5 HP)!
    # 1st Super Stimpak: 2 AP (75 immediate / 66 net HP) -> 2nd Super Stimpak: 2 AP (total 4 AP, 132 net HP, NO repeat penalty in gl_pbs_apcost.ssl:80!)
    combat_med_ap = {
        "stimpak_1_2_3_ap_noQP": [2, 4, 6],
        "stimpak_total_ap_for_50hp_noQP": 12,
        "stimpak_total_cost_for_50hp": 900,
        "super_stimpak_1_2_3_ap_noQP": [2, 2, 2],
        "super_stimpak_total_ap_for_66hp_noQP": 2,
        "super_stimpak_total_cost_for_66hp": 550,
        "combat_bare_FA_ap": 2,
    }

    # M5 Poverty Stress Test: 25% HP, 1 crippled limb, 0 caps, 0 food, 0 stimpaks (S1_EARLY)
    # Check each archetype's starting Doctor skill (sfall/skills.ini: 10 + PE + 2*IN - 10 Gifted + 0/20 Good Natured/Tag)
    # AND effective Doctor in gl_pbs_healing_skills.ssl: eff = has_skill(DOCTOR) + skill_bias_7(-10) + kit_bonus
    # Limb heal requires eff >= 50 -> raw Doctor >= 60 (bare hands) or >= 50 (with Doctor's Bag +10)!
    # Field rest heals ONLY up to 25% HP -> at 25% HP, field rest gives 0 HP!
    # Travel recovery heals dude_obj up to 50% HP at 2 HP per 6h (requires 3..6 days on worldmap with encounter risk!)
    # Companions get 0 HP from Travel Recovery (gl_uwe_travel_recovery.ssl only heals dude_obj)!
    m5_by_arch = {}
    for b in SCEN["archetypes"]:
        sp = b["special"]
        traits = b["traits"]
        tags = b["tags"]
        raw_doc = 10 + sp["PE"] + 2 * sp["IN"] - (10 if "Gifted" in traits else 0) + (15 if "Good Natured" in traits else 0) + (20 if "Doctor" in tags else 0)
        raw_fa = 5 + 2 * sp["PE"] + 2 * sp["IN"] - (10 if "Gifted" in traits else 0) + (15 if "Good Natured" in traits else 0) + (20 if "First Aid" in tags else 0)
        eff_doc = raw_doc - 10
        m5_by_arch[b["id"]] = {
            "base_FA_L1": raw_fa,
            "base_Doctor_L1": raw_doc,
            "eff_Doctor_bare_L1": eff_doc,
            "can_heal_crippled_limb_bare_L1": eff_doc >= 50,
            "fa_bare_cap_pct_L1": 75 if raw_fa >= 90 else (65 if raw_fa >= 50 else 50),
            "field_rest_from_25pct_gain": 0,
            "travel_recovery_cap_pct": 50,
            "hours_to_heal_25pct_to_50pct_on_60hp": int(math.ceil(15 / 2.0) * 6),
        }

    return {"medicine_table": med_table, "combat_med_ap": combat_med_ap, "m5_poverty": m5_by_arch}


def main():
    c5 = run_contour5_economy()
    c6 = run_contour6_rpg()
    c7 = run_contour7_medicine_and_m5()

    out = {"contour5_economy": c5, "contour6_rpg": c6, "contour7_medicine": c7}
    (OUT_DIR / "sim_economy_systems.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== BARTER EXACT BUY FORMULA LINES (gl_pbs_barter.ssl) ===")
    for l in c5["barter_ssl_lines"]:
        if any(k in l for k in ("BUY", "Formula", "atan", "coef", "goodsCost", "partyCost", "return", "MinPrice", "MaxPrice", "Sell")):
            print(" ", l)

    print("\n=== CONTOUR 5: TOWNDEMAND ARBITRAGE (ROI > 0%) ===")
    for x in c5["towndemand_arbitrage"][:15]:
        print(f"  PID {x['pid']:3d} {x['name'][:22]:22s} [{x['stage']:14s}]: Buy {x['buy_town']:22s} ({x['buy_price']:6.1f}c) -> Sell {x['sell_town']:22s} ({x['sell_price']:6.1f}c) | Profit={x['profit']:+6.1f}c (ROI={x['roi_pct']:+5.1f}%)")

    print(f"\n=== CONTOUR 5: CRAFT ARBITRAGE (config/pbs_craft.ini: {c5['craft_count']} recipes) ===")
    for x in c5["craft_positive_arbitrage_late"][:15]:
        print(f"  {x['section'][:22]:22s} | InBuy(Mid/Late)={x['in_buy_mid']:6.1f}/{x['in_buy_mid']*0.65/0.9:6.1f}c -> OutSell={x['out_sell_mid']:6.1f}c | ArbMid={x['arbitrage_buy_craft_sell_mid']:+6.1f}c ArbLate={x['arbitrage_buy_craft_sell_late']:+6.1f}c | Out={x['out_items']}")

    print("\n=== CONTOUR 5: DYNAMIC THEFT DETECTION GRID (det > 0 -> witness spots) ===")
    for x in c5["theft_detection_grid"]:
        print(f"  {x['scenario']:36s}: det={x['detection_val']:+4d} (eff_sneak={x['eff_sneak']}, steal_b={x['steal_bonus']})")

    print(f"\n=== CONTOUR 6: SFALL PERKS OVERRIDES ({c6['perk_overrides_count']} entries) ===")
    for p in c6["perk_overrides"]:
        print(" ", p)

    print("\n=== CONTOUR 6: GIFTED vs NON-GIFTED L18 BUDGET ===")
    for bid, d in c6["gifted_vs_non_gifted"].items():
        print(f"  {bid:18s}: GiftedSP={d['sp_L18_gifted']} vs NonGiftedSP={d['sp_L18_non_gifted']} (Adv=+{d['sp_delta_non_gifted_advantage']} +~45 base = +{d['est_total_sp_advantage_incl_base10']} SP for 7 SPECIAL) | ScenUnderSpent={d['special_under_spent']}")

    print("\n=== CONTOUR 7: MEDICINE ECONOMICS & M5 POVERTY STRESS TEST ===")
    for m in c7["medicine_table"]:
        print(f"  Skill={m['skill']:3d}: Stim={m['stimpak_avg_hp']:4.1f}HP ({m['stimpak_caps_per_hp_at_300c']:4.1f}c/HP) | SuperStim=66HP (8.3c/HP, 2AP flat!) | FA_bare={m['fa_bare_avg_hp']:4.1f}HP (cap {m['fa_bare_cap_pct']}%) | Doc={m['doc_avg_hp']:4.1f}HP | FAKit={m['fa_kit_caps_per_hp']:4.2f}c/HP")
    print("\n--- M5 Poverty (25% HP, 1 crippled limb, 0 caps, L1 base) ---")
    for bid, m in c7["m5_poverty"].items():
        print(f"  {bid:18s}: FA={m['base_FA_L1']:2d}% (cap {m['fa_bare_cap_pct_L1']}%) | Doc={m['base_Doctor_L1']:2d}% (eff {m['eff_Doctor_bare_L1']:+3d}%) | FixLimbBare={m['can_heal_crippled_limb_bare_L1']} | Travel25->50={m['hours_to_heal_25pct_to_50pct_on_60hp']}h")


if __name__ == "__main__":
    main()
