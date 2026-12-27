#!/usr/bin/env python3
"""Quick exact inspection of config/pbs_craft.ini, sfall/perks.ini, and gl_pbs_barter.ssl lines 215-260."""
import json
import pathlib
import sys

sys.path.insert(0, r"E:\FALLOUT Ult pjt")
from tools.engine_full_audit import build_profile_vfs, extract_dat2_file

OUT = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026\ANTIGRAVITY")
GAME_ROOT = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")
SNAP = json.loads((OUT.parent / "00_LIVE_BALANCE_SNAPSHOT.json").read_text(encoding="utf-8"))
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


print("=== gl_pbs_barter.ssl lines 215-260 ===")
blines = pathlib.Path(r"E:\FALLOUT Ult pjt\tools\_pbs_fork\gl_pbs_barter.ssl").read_text(encoding="latin-1", errors="replace").splitlines()
for i in range(215, 261):
    print(f"{i}: {blines[i-1]}")

print("\n=== sfall/perks.ini (FULL) ===")
print(rtext("sfall/perks.ini")[:4000])

print("\n=== config/pbs_craft.ini (first 90 lines) ===")
craft_txt = rtext("config/pbs_craft.ini")
clines = craft_txt.splitlines()
print(f"Total lines in config/pbs_craft.ini: {len(clines)}")
for l in clines[:90]:
    print(" ", l)

# Parse actual craft.ini structure and evaluate ALL recipes!
ITEMS = {}
TYPE_MAP = {"armor": 0, "containers": 1, "drugs": 2, "weapons": 3, "ammo": 4, "misc": 5, "keys": 6}
for cat, arr in SNAP["target_a_rc195_factory"]["items"].items():
    if isinstance(arr, list):
        tid = TYPE_MAP.get(cat, 5)
        for it in arr:
            c = dict(it); c["item_type"] = tid; c["name"] = INAMES.get(int(it["pid"]), f"ITEM_{it['pid']}")
            ITEMS[int(it["pid"])] = c

PRICE_PER_TYPE = {0: 0.50, 1: 1.0, 2: 0.75, 3: 0.43, 4: 0.90, 5: 1.0, 6: 1.0}


def parse_craft_kv(txt):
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
    return recs


def parse_tok_list(s):
    res = []
    for part in s.split(","):
        part = part.strip()
        if not part: continue
        # handle pid:qty or pid*qty or alternatives pid1|pid2:qty
        best = None
        for alt in part.split("|"):
            alt = alt.strip()
            if not alt: continue
            qty = 1
            if ":" in alt:
                p_s, q_s = alt.split(":", 1)
                pid, qty = int(p_s.strip()), int(q_s.strip())
            elif "*" in alt:
                p_s, q_s = alt.split("*", 1)
                pid, qty = int(p_s.strip()), int(q_s.strip())
            else:
                pid = int(alt)
            it = ITEMS.get(pid)
            c = (300 if pid == 40 else (550 if pid == 144 else (it["cost"] if it else 0)))
            if best is None or c < best[2]:
                best = (pid, qty, c)
        if best:
            res.append((best[0], best[1]))
    return res


def val_item(pid, qty, is_buy, coef):
    it = ITEMS.get(pid)
    if not it: return 0.0
    if pid == 41: return float(qty)
    if is_buy:
        base = 300.0 if pid == 40 else (550.0 if pid == 144 else float(it["cost"]))
        tmult = 1.0
    else:
        base = 150.0 if pid == 40 else (350.0 if pid == 144 else float(it["cost"]))
        tmult = PRICE_PER_TYPE.get(it["item_type"], 1.0)
    # In pbs_craft.ini, qty for ammo is usually in packs (if < pack_size? Check actual recipes!)
    return base * tmult * qty * coef


recs = parse_craft_kv(craft_txt)
print(f"\nParsed sections in pbs_craft.ini: {len(recs)}")
arbs = []
for r in recs:
    kv = r["kv"]
    in_k = kv.get("items") or kv.get("input") or kv.get("ingredients")
    out_k = kv.get("output") or kv.get("result") or kv.get("results")
    if not in_k or not out_k:
        continue
    try:
        ins = parse_tok_list(in_k)
        outs = parse_tok_list(out_k)
    except Exception:
        continue
    # Check both pack-based and round-based if ammo
    in_buy_mid = sum(val_item(p, q, True, 0.90) for p, q in ins)
    in_buy_late = sum(val_item(p, q, True, 0.65) for p, q in ins)
    out_sell = sum(val_item(p, q, False, 0.60) for p, q in outs)
    arbs.append({
        "sec": r["sec"], "name": kv.get("name", r["sec"]),
        "skills": kv.get("skills", kv.get("skill", "")),
        "ins": [(p, ITEMS.get(p, {}).get("name", str(p)), q) for p, q in ins],
        "outs": [(p, ITEMS.get(p, {}).get("name", str(p)), q) for p, q in outs],
        "in_buy_mid": round(in_buy_mid, 1), "in_buy_late": round(in_buy_late, 1),
        "out_sell": round(out_sell, 1),
        "arb_mid": round(out_sell - in_buy_mid, 1), "arb_late": round(out_sell - in_buy_late, 1),
    })

print(f"Evaluated recipes: {len(arbs)}")
arbs.sort(key=lambda x: -x["arb_late"])
print("=== TOP CRAFT ARBITRAGE CANDIDATES (Late B100+MT buy=0.65 -> sell=0.60) ===")
for a in arbs[:15]:
    print(f"  {a['sec'][:22]:22s} | In={a['ins']} -> Out={a['outs']} | BuyMid/Late={a['in_buy_mid']}/{a['in_buy_late']}c -> Sell={a['out_sell']}c | ArbMid={a['arb_mid']:+.1f}c ArbLate={a['arb_late']:+.1f}c")

(OUT / "craft_and_perks_audit.json").write_text(json.dumps({"recipes": arbs, "perks_ini_raw": rtext("sfall/perks.ini")}, ensure_ascii=False, indent=2), encoding="utf-8")
