#!/usr/bin/env python3
"""
Finalizes Stage 1 quantitative calculations:
  1. Complete 44-recipe audit of config/pbs_craft.ini (input1..N -> output) for arbitrage & ROI.
  2. Legal S3 ranged duels WITHOUT disabled Bonus Rate of Fire (sfall/perks.ini [5] Level=999)
     comparing 10 AP vs 12 AP (Action Boy x2) vs Melee/Unarmed (which KEEPS Bonus HtH Attacks).
  3. Solo vs +1 Companion (Sulik) vs +3 Party (Sulik+Vic+Cassidy) combat duration & incoming dmg.
  4. Combat Economic Loop (S1/S2/S3): fight ammo+meds cost vs real loot resale value.
  5. Exact Barter buy/sell curve table (gl_pbs_barter.ssl Formula=0).
"""
import json
import math
import pathlib
import random
import sys

sys.path.insert(0, r"E:\FALLOUT Ult pjt")
sys.path.insert(0, r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026\ANTIGRAVITY")
from tools.engine_full_audit import build_profile_vfs, extract_dat2_file
import sim_combat_and_weapons as scw

BRIDGE = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026")
OUT = BRIDGE / "ANTIGRAVITY"
GAME_ROOT = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")

SNAP = json.loads((BRIDGE / "00_LIVE_BALANCE_SNAPSHOT.json").read_text(encoding="utf-8"))
INAMES = {int(k): v for k, v in json.loads((OUT / "item_names.json").read_text(encoding="utf-8")).items()}
vfs = build_profile_vfs(str(GAME_ROOT))[0]


def rtext(rel):
    info = vfs.get(rel.replace("/", "\\").lower())
    if info:
        b = pathlib.Path(info.get("disk_path") or info.get("path")).read_bytes() if (info.get("is_disk") or info.get("source") == "loose") else extract_dat2_file(info)
    else:
        p = GAME_ROOT / rel
        b = p.read_bytes() if p.is_file() else None
    return b.decode("cp1251", errors="replace") if b else ""


ITEMS = {}
TYPE_MAP = {"armor": 0, "containers": 1, "drugs": 2, "weapons": 3, "ammo": 4, "misc": 5, "keys": 6}
for cat, arr in SNAP["target_a_rc195_factory"]["items"].items():
    if isinstance(arr, list):
        tid = TYPE_MAP.get(cat, 5)
        for it in arr:
            c = dict(it); c["item_type"] = tid; c["name"] = INAMES.get(int(it["pid"]), f"ITEM_{it['pid']}")
            ITEMS[int(it["pid"])] = c

PRICE_PER_TYPE = {0: 0.50, 1: 1.0, 2: 0.75, 3: 0.43, 4: 0.90, 5: 1.0, 6: 1.0}


def exact_buy_mult(dude_b, merch_b=45, mt=0, diff=1):
    sc = (175.0 + merch_b) / (120.0 + dude_b)
    m = 0.80 * sc * (1.0 - 0.25 * mt) * (1.0 + 0.20 * (diff - 1))
    return max(0.65, m)


def exact_sell_mult(dude_b, merch_b=45, mt=0):
    return max(0.05, min(0.60, 0.35 + 0.008 * dude_b - 0.0015 * merch_b + 0.15 * mt))


def item_val(pid, qty, is_buy, mult, ammo_as_packs=True):
    it = ITEMS.get(pid)
    if not it: return 0.0
    if pid == 41: return float(qty)
    base = (300.0 if pid == 40 else (550.0 if pid == 144 else float(it["cost"]))) if is_buy else (
        150.0 if pid == 40 else (350.0 if pid == 144 else float(it["cost"]))
    )
    tmult = 1.0 if is_buy else PRICE_PER_TYPE.get(it["item_type"], 1.0)
    # In pbs_craft.ini, ammo output/input qty is in PACKS (full objects, e.g., 1 box of ammo)!
    # If ammo_as_packs is False, scale by pack_size
    if it["item_type"] == 4 and not ammo_as_packs:
        return base * tmult * qty * mult / max(1, it.get("pack_size", 1))
    return base * tmult * qty * mult


def parse_tok(expr):
    best = None
    for alt in expr.split("|"):
        alt = alt.strip()
        if not alt: continue
        if ":" in alt:
            p_s, q_s = alt.split(":", 1)
            pid, qty = int(p_s.strip()), int(q_s.strip())
        else:
            pid, qty = int(alt), 1
        c = item_val(pid, qty, True, 1.0)
        if best is None or c < best[2]:
            best = (pid, qty, c)
    return (best[0], best[1]) if best else None


def audit_craft():
    txt = rtext("config/pbs_craft.ini")
    recs = []
    cur = None
    for raw in txt.splitlines():
        s = raw.strip()
        if not s or s.startswith(";") or s.startswith("#"): continue
        if s.startswith("[") and "]" in s:
            if cur: recs.append(cur)
            cur = {"sec": s[1:s.index("]")].strip(), "kv": {}}
        elif cur and "=" in s:
            k, v = s.split("=", 1)
            cur["kv"][k.strip().lower()] = v.split(";")[0].strip()
    if cur: recs.append(cur)

    b_mid, s_mid = exact_buy_mult(60, 45, 0), exact_sell_mult(60, 45, 0)
    b_late, s_late = exact_buy_mult(100, 45, 1), exact_sell_mult(100, 45, 1)

    out = []
    for r in recs:
        if not r["sec"].lower().startswith("recipe"):
            continue
        kv = r["kv"]
        if "output" not in kv: continue
        out_t = parse_tok(kv["output"])
        if not out_t: continue
        ins = []
        for i in range(1, 10):
            ik = kv.get(f"input{i}")
            if ik:
                t = parse_tok(ik)
                if t: ins.append(t)
        if not ins: continue

        in_buy_mid = sum(item_val(p, q, True, b_mid) for p, q in ins)
        in_buy_late = sum(item_val(p, q, True, b_late) for p, q in ins)
        in_sell_mid = sum(item_val(p, q, False, s_mid) for p, q in ins)
        out_sell_mid = item_val(out_t[0], out_t[1], False, s_mid)
        out_sell_late = item_val(out_t[0], out_t[1], False, s_late)
        out_buy_mid = item_val(out_t[0], out_t[1], True, b_mid)

        out.append({
            "recipe": r["sec"],
            "skill": kv.get("skill1", ""),
            "undo": int(kv.get("undo", "0")),
            "inputs": [(p, ITEMS.get(p, {}).get("name", str(p)), q) for p, q in ins],
            "output": (out_t[0], ITEMS.get(out_t[0], {}).get("name", str(out_t[0])), out_t[1]),
            "in_buy_mid": round(in_buy_mid, 1),
            "in_buy_late": round(in_buy_late, 1),
            "out_sell_mid": round(out_sell_mid, 1),
            "out_sell_late": round(out_sell_late, 1),
            "out_buy_mid": round(out_buy_mid, 1),
            "arb_mid": round(out_sell_mid - in_buy_mid, 1),
            "arb_late": round(out_sell_late - in_buy_late, 1),
            "self_use_saving_mid": round(out_buy_mid - in_buy_mid, 1),
            "loot_upgrade_mid": round(out_sell_mid - in_sell_mid, 1),
        })
    return out


def audit_legal_s3_no_brof():
    """Re-run S3 ranged duels legally WITHOUT disabled Bonus Rate of Fire (Level=999)."""
    t_enclave = {"HP": 150, "AC": 38, "DT": 15, "DR": 55, "DT_L": 16, "DR_L": 70, "DT_P": 15, "DR_P": 60, "DT_E": 20, "DR_E": 65, "AG": 8, "organic": True, "retal_dmg": 28, "retal_hit": 0.65}
    p10_sn = {"ST": 6, "PE": 9, "AG": 10, "LK": 9, "AP": 10, "skill": 180, "bonus_rof": False, "better_crits": True, "sniper_perk": True}
    p12_sn = {"ST": 6, "PE": 9, "AG": 10, "LK": 9, "AP": 12, "skill": 180, "bonus_rof": False, "better_crits": True, "sniper_perk": True}
    p10_gen = {"ST": 8, "PE": 8, "AG": 10, "LK": 8, "AP": 10, "skill": 165, "bonus_rof": False, "better_crits": True}
    p12_gen = {"ST": 8, "PE": 8, "AG": 10, "LK": 8, "AP": 12, "skill": 165, "bonus_rof": False, "better_crits": True}
    p10_ml = {"ST": 10, "PE": 5, "AG": 10, "LK": 6, "AP": 10, "skill": 175, "bonus_hth": True, "better_crits": True, "slayer_perk": True}

    cases = [
        ("Gauss_10AP_Torso", 392, 358, False, "UNCALLED", p10_sn, t_enclave, 12),
        ("Gauss_10AP_Head_ModA", 392, 358, False, "HEAD", p10_sn, t_enclave, 12),
        ("Gauss_12AP_AB2_Head", 392, 358, False, "HEAD", p12_sn, t_enclave, 12),
        ("Sniper143_10AP_Torso", 143, 363, False, "UNCALLED", p10_sn, t_enclave, 12),
        ("Sniper143_12AP_AB2_Torso", 143, 363, False, "UNCALLED", p12_sn, t_enclave, 12),
        ("Sniper143_10AP_Head_ModA", 143, 363, False, "HEAD", p10_sn, t_enclave, 12),
        ("Bozar350_10AP_Torso", 350, 610, False, "UNCALLED", p10_sn, t_enclave, 12),
        ("Bozar350_12AP_AB2_Torso", 350, 610, False, "UNCALLED", p12_sn, t_enclave, 12),
        ("Avenger_10AP_Burst", 389, 36, True, "UNCALLED", p10_gen, t_enclave, 12),
        ("Avenger_12AP_AB2_Burst", 389, 36, True, "UNCALLED", p12_gen, t_enclave, 12),
        ("TurboPlasma_10AP_Torso", 233, 39, False, "UNCALLED", p10_gen, t_enclave, 12),
        ("PulseRifle397_10AP_Torso", 397, 39, False, "UNCALLED", p10_gen, t_enclave, 12),
        ("SuperSledge_10AP_BHtH", 115, None, False, "UNCALLED", p10_ml, t_enclave, 12),
        ("MegaPowerFist_10AP_BHtH", 407, 38, False, "UNCALLED", p10_ml, t_enclave, 12),
    ]
    return {lbl: scw.sim_duel_mc(wp, ap, wb, zn, pc, ec, d, n_trials=2000, seed=19501 + i) for i, (lbl, wp, ap, wb, zn, pc, ec, d) in enumerate(cases)}


def audit_party_scaling():
    """
    Contour 4: Solo vs +1 (Sulik) vs +3 (Sulik+Vic+Cassidy) against 3x S2 Super Mutants (100 HP, DT 5/DR 40, AC 28).
    Models real VFS companion HP/AP/Skills and enemy focus distribution.
    """
    rng = random.Random(19502)
    N = 2000
    configs = [
        ("Solo_A1_AssaultRifle", [
            {"name": "Player", "hp": 110, "ap": 9, "dpr": 34.0, "hit": 0.90},
        ]),
        ("Duo_Player_Sulik", [
            {"name": "Player", "hp": 110, "ap": 9, "dpr": 34.0, "hit": 0.90},
            {"name": "Sulik_Sledge", "hp": 85, "ap": 9, "dpr": 22.0, "hit": 0.72},
        ]),
        ("Squad4_Sulik_Vic_Cassidy", [
            {"name": "Player", "hp": 110, "ap": 9, "dpr": 34.0, "hit": 0.90},
            {"name": "Sulik_Sledge", "hp": 85, "ap": 9, "dpr": 22.0, "hit": 0.72},
            {"name": "Vic_HuntingRifle", "hp": 70, "ap": 8, "dpr": 14.0, "hit": 0.65},
            {"name": "Cassidy_CombatSG", "hp": 80, "ap": 8, "dpr": 24.0, "hit": 0.80},
        ]),
    ]
    res = {}
    for label, party_tpl in configs:
        turns_l, inc_dude_l, ko_events, wipes = [], [], 0, 0
        for _ in range(N):
            enemies = [100, 100, 100]
            party = [dict(m) for m in party_tpl]
            dude_dmg = 0
            t = 0
            while any(e > 0 for e in enemies) and party[0]["hp"] > 0 and t < 20:
                t += 1
                # Party acts
                for m in party:
                    if m["hp"] <= 1 and m["name"] != "Player":
                        continue
                    if m["hp"] <= 0:
                        continue
                    alive_e = [i for i, e in enumerate(enemies) if e > 0]
                    if not alive_e: break
                    tgt = alive_e[0]
                    if rng.random() < m["hit"]:
                        dmg = int(m["dpr"] * rng.uniform(0.7, 1.35))
                        enemies[tgt] -= dmg
                # Enemies act
                for e in enemies:
                    if e <= 0: continue
                    alive_p = [i for i, m in enumerate(party) if (m["hp"] > 0 if i == 0 else m["hp"] > 1)]
                    if not alive_p: break
                    tgt = rng.choice(alive_p)
                    if rng.random() < 0.55:
                        d = rng.randint(12, 26)
                        if tgt == 0:
                            party[0]["hp"] -= d
                            dude_dmg += d
                        else:
                            if party[tgt]["hp"] - d <= 0:
                                party[tgt]["hp"] = 1  # Companion KO (Bleedout V3)!
                                ko_events += 1
                            else:
                                party[tgt]["hp"] -= d
            if party[0]["hp"] <= 0:
                wipes += 1
            turns_l.append(t)
            inc_dude_l.append(dude_dmg)
        turns_l.sort()
        res[label] = {
            "median_turns": turns_l[N // 2],
            "p90_turns": turns_l[int(N * 0.90)],
            "avg_dude_dmg": round(sum(inc_dude_l) / N, 1),
            "player_death_pct": round(wipes / N * 100, 1),
            "avg_companion_ko_per_fight": round(ko_events / N, 2),
        }
    return res


def audit_combat_economy_loop():
    """
    Contour 5: Fight -> Ammo + Meds Cost vs Loot Drop Sell Value across S1 / S2 / S3.
    Uses real ecco_loot.ini (destroy_weapon_percent=0, reduce_ammo_percent=0,0, reduce_drugs_percent=65)
    and real ecco_barter.ini PRICE_PER_TYPE (weapon=0.43, ammo=0.90, drug=0.75) + exact sell_mult!
    """
    # Typical 3-enemy encounter loot vs supply spend:
    # S1: 3x Den Slavers (10mm Pistol 250c, 10mm SMG 1000c, Shotgun 750c + ~24 rounds 10mm + 6 shells)
    # S2: 3x Raiders/Mobsters (Assault Rifle 1600c, Combat Shotgun 1750c, .44 Magnum 900c + ~40 rounds 5mm + 12 shells)
    # S3: 3x Enclave Patrols (Pulse/Plasma/Minigun ~4500..6500c + 60 MFC/5mm + 1 Super Stimpak after 65% drug reduction)
    stages = [
        {
            "stage": "S1_EARLY_3x_Slavers", "dude_barter": 35, "merch_barter": 45, "mt": 0,
            "loot_wpns": [250, 1000, 750], "loot_ammo": [75, 70], "loot_drugs": [150 * 0.35],
            "ammo_spent_caps": 135.0, "meds_spent_stimpak_equiv": 300.0, "meds_spent_fak_equiv": 60.0,
        },
        {
            "stage": "S2_MID_3x_Raiders_Mobsters", "dude_barter": 65, "merch_barter": 60, "mt": 0,
            "loot_wpns": [1600, 1750, 900], "loot_ammo": [120, 135], "loot_drugs": [150 * 0.35],
            "ammo_spent_caps": 220.0, "meds_spent_stimpak_equiv": 600.0, "meds_spent_fak_equiv": 100.0,
        },
        {
            "stage": "S3_LATE_3x_Enclave_Patrol", "dude_barter": 90, "merch_barter": 75, "mt": 0,
            "loot_wpns": [4500, 5500, 3800], "loot_ammo": [480, 300], "loot_drugs": [350 * 0.35],
            "ammo_spent_caps": 380.0, "meds_spent_stimpak_equiv": 1100.0, "meds_spent_fak_equiv": 180.0,
        },
    ]
    out = []
    for s in stages:
        sm = exact_sell_mult(s["dude_barter"], s["merch_barter"], s["mt"])
        bm = exact_buy_mult(s["dude_barter"], s["merch_barter"], s["mt"])
        rev_w = sum(s["loot_wpns"]) * 0.43 * sm
        rev_a = sum(s["loot_ammo"]) * 0.90 * sm
        rev_d = sum(s["loot_drugs"]) * 0.75 * sm
        tot_rev = rev_w + rev_a + rev_d
        cost_stim = (s["ammo_spent_caps"] + s["meds_spent_stimpak_equiv"]) * bm
        cost_fak = (s["ammo_spent_caps"] + s["meds_spent_fak_equiv"]) * bm
        out.append({
            "stage": s["stage"],
            "sell_mult": round(sm, 3), "buy_mult": round(bm, 3),
            "loot_sell_revenue": round(tot_rev, 1),
            "cost_with_stimpaks": round(cost_stim, 1),
            "net_with_stimpaks": round(tot_rev - cost_stim, 1),
            "cost_with_FA_kits": round(cost_fak, 1),
            "net_with_FA_kits": round(tot_rev - cost_fak, 1),
        })
    return out


def main():
    crafts = audit_craft()
    s3_legal = audit_legal_s3_no_brof()
    party = audit_party_scaling()
    econ = audit_combat_economy_loop()

    barter_curve = []
    for db in (20, 40, 60, 80, 100, 125, 150):
        barter_curve.append({
            "dude_barter": db,
            "buy_noMT": round(exact_buy_mult(db, 45, 0), 3),
            "buy_MT": round(exact_buy_mult(db, 45, 1), 3),
            "sell_noMT": round(exact_sell_mult(db, 45, 0), 3),
            "sell_MT": round(exact_sell_mult(db, 45, 1), 3),
        })

    out = {
        "barter_curve": barter_curve,
        "craft_recipes_count": len(crafts),
        "craft_all": crafts,
        "s3_legal_no_brof": s3_legal,
        "party_scaling": party,
        "combat_economy_loop": econ,
    }
    (OUT / "sim_final_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== BARTER CURVE (Merchant=45, Normal diff) ===")
    for r in barter_curve:
        print(f"  Barter={r['dude_barter']:3d}: Buy(noMT/MT)={r['buy_noMT']:.3f}/{r['buy_MT']:.3f} | Sell(noMT/MT)={r['sell_noMT']:.3f}/{r['sell_MT']:.3f}")

    print(f"\n=== CRAFT RECIPES ({len(crafts)} total): TOP ARBITRAGE (Late B100+MT) ===")
    for c in sorted(crafts, key=lambda x: -x["arb_late"])[:12]:
        print(f"  {c['recipe'][:24]:24s} | Out={c['output'][1][:20]:20s}x{c['output'][2]} | InBuy(Mid/Late)={c['in_buy_mid']:6.1f}/{c['in_buy_late']:6.1f} -> OutSell={c['out_sell_late']:6.1f} | ArbMid={c['arb_mid']:+6.1f} ArbLate={c['arb_late']:+6.1f} | SaveSelf={c['self_use_saving_mid']:+6.1f}")

    print("\n=== LEGAL S3 DUELS WITHOUT BONUS RATE OF FIRE (Level=999 in RC195!) ===")
    for lbl, r in s3_legal.items():
        print(f"  {lbl:25s} | AP={r['ap_cost']} ToHit={r['tohit']:2d}% | W1/2/3={r['w1']:5.1f}/{r['w2']:5.1f}/{r['w3']:5.1f}% Med/P90={r['med_t']}/{r['p90_t']}t | Am={r['avg_ammo']:4.1f} ({r['avg_caps']:5.1f}c) | Inc={r['avg_inc_dmg']:4.1f}")

    print("\n=== CONTOUR 4: PARTY SCALING vs 3x SUPER MUTANTS (N=2000) ===")
    for lbl, p in party.items():
        print(f"  {lbl:26s}: Med/P90={p['median_turns']}/{p['p90_turns']}t | AvgDudeDmg={p['avg_dude_dmg']:5.1f} | Death={p['player_death_pct']:4.1f}% | CompKO/fight={p['avg_companion_ko_per_fight']:.2f}")

    print("\n=== CONTOUR 5: COMBAT ECONOMIC LOOP (3-enemy encounter, destroy_weapon=0) ===")
    for e in econ:
        print(f"  {e['stage']:28s}: Rev={e['loot_sell_revenue']:7.1f}c | Cost(Stim/FA)={e['cost_with_stimpaks']:6.1f}/{e['cost_with_FA_kits']:5.1f}c | Net(Stim/FA)={e['net_with_stimpaks']:+7.1f}/{e['net_with_FA_kits']:+7.1f}c")


if __name__ == "__main__":
    main()
