#!/usr/bin/env python3
"""
Extracts real VFS companions, campaign enemies (with f186 art_idx check),
remaining INI parameters (ecco_combat, ecco_barter, dynamic_theft, tactical_encounters),
sfall/perks.ini full list, and config/pbs_craft.ini recipes.
Read-only against Target B (identical to RC195).
"""
import json
import pathlib
import struct
import sys

sys.path.insert(0, r"E:\FALLOUT Ult pjt")
from tools.engine_full_audit import build_profile_vfs, extract_dat2_file

OUT_DIR = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026\ANTIGRAVITY")
GAME_ROOT = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")

vfs = build_profile_vfs(str(GAME_ROOT))[0]


def rbytes(rel):
    k = rel.replace("/", "\\").lower()
    info = vfs.get(k)
    if info:
        if info.get("is_disk") or info.get("source") == "loose":
            return pathlib.Path(info.get("disk_path") or info.get("path")).read_bytes()
        return extract_dat2_file(info)
    p = GAME_ROOT / rel
    if p.is_file():
        return p.read_bytes()
    return None


def f186_art_match(art):
    return (
        (1 <= art <= 14) or art in (26, 30, 31)
        or (33 <= art <= 45) or art in (48, 56, 57)
        or (61 <= art <= 64) or art == 69 or (71 <= art <= 74)
        or art in (77, 78) or (82 <= art <= 84)
        or (87 <= art <= 89) or (91 <= art <= 96)
        or art in (98, 130, 131, 139, 145)
    )


def main():
    raw_msg = rbytes("text/russian/game/pro_crit.msg") or rbytes("text/english/game/pro_crit.msg") or b""
    txt = raw_msg.decode("cp1251", errors="replace")
    names = {}
    for line in txt.splitlines():
        if line.startswith("{") and "}{" in line:
            p = line.split("}{")
            if len(p) >= 3:
                try:
                    mid = int(p[0][1:])
                    if mid % 100 == 0:
                        names[mid // 100] = p[2].split("}")[0]
                except Exception:
                    pass

    lst = (rbytes("proto/critters/critters.lst") or b"").decode("latin-1", errors="replace").splitlines()
    fnames = [l.strip().split()[0] for l in lst if l.strip()]

    def parse_cr(idx):
        d = rbytes(f"proto/critters/{fnames[idx - 1]}")
        if not d or len(d) < 0x1A0:
            return None
        text_id = struct.unpack(">i", d[0x04:0x08])[0]
        fid = struct.unpack(">I", d[0x08:0x0C])[0]
        ai = struct.unpack(">i", d[0x24:0x28])[0]
        team = struct.unpack(">i", d[0x28:0x2C])[0]
        cr_fl = struct.unpack(">I", d[0x2C:0x30])[0]
        bs = struct.unpack(">35i", d[0x30:0x30 + 140])
        bn = struct.unpack(">35i", d[0xBC:0xBC + 140])
        tot = [bs[i] + bn[i] for i in range(35)]
        sk = struct.unpack(">18i", d[0x148:0x148 + 72])
        bt = struct.unpack(">i", d[0x190:0x194])[0]
        xp = struct.unpack(">i", d[0x194:0x198])[0]
        kt = struct.unpack(">i", d[0x198:0x19C])[0]
        st, pe, en, ch, iq, ag, lk = tot[0:7]
        art = fid & 0xFFF
        is_f186 = (
            (not (cr_fl & (0x40 | 0x80)))
            and kt in (0, 1)
            and bt == 0
            and f186_art_match(art)
        )
        # Note: in FO2 critters, max_hp = 15 + ST + 2*EN + bonus[7] (base[7] is cached max_hp or 0)
        hp_calc = 15 + st + 2 * en + bn[7]
        # Effective skills = base_formula(SPECIAL) + sk[i]
        sk_sg_eff = 4 * ag + sk[0]
        sk_bg_eff = 2 * ag + st + sk[1]
        sk_ew_eff = 2 * ag + iq + sk[2]
        sk_ua_eff = 30 + 2 * (ag + st) + sk[3]
        sk_ml_eff = 20 + 2 * (ag + st) + sk[4]
        sk_th_eff = 15 + 4 * ag + pe + sk[5]
        return {
            "idx": idx, "pid": 0x01000000 + idx, "text_id": text_id,
            "name": names.get(text_id // 100, names.get(idx, f"CR_{idx}")),
            "art": art, "ai": ai, "team": team, "bt": bt, "kt": kt, "cr_fl": cr_fl, "xp": xp,
            "is_f186": is_f186,
            "ST": st, "PE": pe, "EN": en, "CH": ch, "IN": iq, "AG": ag, "LK": lk,
            "hp_base_stat7": bs[7], "hp_bonus_stat7": bn[7], "hp_calc": hp_calc,
            "ap_calc": 5 + ag // 2 + bn[8],
            "ac": ag + bn[9],
            "seq": 2 * pe + bn[13],
            "dt_n": tot[17], "dr_n": tot[24], "dt_p": tot[20], "dr_p": tot[27],
            "dt_l": tot[18], "dr_l": tot[25], "dt_e": tot[23], "dr_e": tot[30],
            "sk_sg": sk_sg_eff, "sk_bg": sk_bg_eff, "sk_ew": sk_ew_eff,
            "sk_ua": sk_ua_eff, "sk_ml": sk_ml_eff, "sk_th": sk_th_eff,
            "sk_raw": list(sk),
        }

    print("=== COMPANIONS (data/party.txt) ===")
    comp_data = []
    for idx in [97, 62, 89, 161, 107, 160, 152, 79, 342, 471, 136, 164]:
        c = parse_cr(idx)
        if c:
            comp_data.append(c)
            print(
                f"idx={idx:3d} {c['name'][:22]:22s} | HP={c['hp_calc']:3d} AP={c['ap_calc']:2d} AC={c['ac']:2d} "
                f"EN={c['EN']:2d} AG={c['AG']:2d} PE={c['PE']:2d} ST={c['ST']:2d} art={c['art']:3d} "
                f"f186={int(c['is_f186'])} ai={c['ai']:3d} sk(SG/BG/EW/UA/ML)={c['sk_sg']}/{c['sk_bg']}/{c['sk_ew']}/{c['sk_ua']}/{c['sk_ml']}"
            )

    print("\n=== CAMPAIGN ENEMIES SAMPLE (REAL VFS PROs + f186 CHECK) ===")
    targets = [
        "анклав", "хорриг", "гекко", "скорпион", "рейдер", "работорг",
        "мутант", "коготь", "турель", "мафи", "гангст", "бандит",
        "наемн", "метцгер", "ванаминго", "разбойник", "солдат", "охран",
    ]
    enemies = []
    for idx in range(1, len(fnames) + 1):
        c = parse_cr(idx)
        if not c:
            continue
        nm = c["name"].lower()
        if any(t in nm for t in targets):
            if c["hp_calc"] >= 25:
                enemies.append(c)

    # Print key distinct archetypes
    seen = set()
    for c in enemies:
        key = (c["name"], c["hp_calc"], c["dt_n"], c["dr_n"], c["art"])
        if key in seen:
            continue
        seen.add(key)
        nm = c["name"].lower()
        if any(k in nm for k in ("анклав", "хорриг", "гекко", "скорпион", "рейдер", "метцгер", "работорг", "ванаминго", "турель", "коготь", "мутант")):
            print(
                f"idx={c['idx']:3d} {c['name'][:26]:26s} | HP={c['hp_calc']:4d} AP={c['ap_calc']:2d} AC={c['ac']:2d} "
                f"DT/DR(N)={c['dt_n']:2d}/{c['dr_n']:2d} (P)={c['dt_p']:2d}/{c['dr_p']:2d} art={c['art']:3d} "
                f"f186={int(c['is_f186'])} kt={c['kt']} bt={c['bt']} EN={c['EN']:2d} AG={c['AG']:2d} PE={c['PE']:2d} ai={c['ai']:3d} xp={c['xp']}"
            )

    # Print full ecco_combat.ini, ecco_barter.ini, tactical_encounters.ini, dynamic_theft.ini
    g = json.loads((OUT_DIR / "vfs_grounding.json").read_text(encoding="utf-8"))
    for nm in ["ecco_combat.ini", "ecco_barter.ini", "tactical_encounters.ini", "dynamic_theft.ini"]:
        print(f"\n=== {nm} ===")
        d = g["ini_summary"].get(nm) or {}
        for sec, kv in d.items():
            print(f"  [{sec}] {kv}")

    # Save enriched enemies/companions for sims
    (OUT_DIR / "vfs_entities.json").write_text(
        json.dumps({"companions": comp_data, "enemies": enemies}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
