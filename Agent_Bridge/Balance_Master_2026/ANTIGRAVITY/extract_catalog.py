#!/usr/bin/env python3
import json
import pathlib
import sys

sys.path.insert(0, r"E:\FALLOUT Ult pjt")
from tools.engine_full_audit import build_profile_vfs, extract_dat2_file

OUT = pathlib.Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Balance_Master_2026\ANTIGRAVITY")
GAME_ROOT = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay")
SNAP = json.loads((OUT.parent / "00_LIVE_BALANCE_SNAPSHOT.json").read_text(encoding="utf-8"))

vfs = build_profile_vfs(str(GAME_ROOT))[0]


def rbytes(rel):
    info = vfs.get(rel.replace("/", "\\").lower())
    if not info:
        return None
    if info.get("is_disk") or info.get("source") == "loose":
        return pathlib.Path(info.get("disk_path") or info.get("path")).read_bytes()
    return extract_dat2_file(info)


msg = (rbytes("text/english/game/pro_item.msg") or rbytes("text/russian/game/pro_item.msg") or b"").decode("cp1251", errors="replace")
inames = {}
for l in msg.splitlines():
    if l.startswith("{") and "}{" in l:
        p = l.split("}{")
        if len(p) >= 3:
            try:
                mid = int(p[0][1:])
                if mid % 100 == 0:
                    inames[mid // 100] = p[2].split("}")[0]
            except Exception:
                pass

(OUT / "item_names.json").write_text(json.dumps(inames, ensure_ascii=False, indent=2), encoding="utf-8")

all_it = []
for k, v in SNAP["target_a_rc195_factory"]["items"].items():
    if isinstance(v, list):
        all_it.extend(v)
wpns = [x for x in all_it if "dmg_min" in x]
ammos = [x for x in all_it if "pack_size" in x]
armors = [x for x in all_it if "ac" in x and "dr" in x]

print("=== KEY WEAPONS ===")
key_pids = [
    8, 9, 10, 11, 12, 13, 15, 16, 18, 22, 23, 24, 25, 26, 28, 45, 94, 115, 116, 118, 122,
    143, 160, 233, 234, 235, 241, 242, 268, 280, 283, 287, 296, 300, 313, 332, 350, 351,
    352, 353, 354, 355, 385, 388, 389, 391, 392, 394, 395, 396, 397, 398, 399, 400, 401,
    402, 404, 405, 406, 407, 617, 637, 648
]
for pid in key_pids:
    w = next((x for x in wpns if x["pid"] == pid), None)
    if w:
        nm = inames.get(pid, "?")[:24]
        print(
            f"{pid:3d} {nm:24s} | dmg={w['dmg_min']:2d}-{w['dmg_max']:3d} dt={w['dmg_type']} "
            f"ap={w['ap1']}/{w['ap2']} m={w['attack_mode1']}/{w['attack_mode2']} "
            f"br={w['burst_rounds']:2d} mag={w['mag_size']:3d} am={w['ammo_pid']:3d} "
            f"rng={w['range1']:2d}/{w['range2']:2d} anim={w['anim_code']:2d} 2h={int(w['two_handed'])} pk={w['perk']:2d} cost={w['cost']:5d}"
        )

print("\n=== ALL AMMO (33) ===")
for a in sorted(ammos, key=lambda x: x["pid"]):
    nm = inames.get(a["pid"], "?")[:24]
    cpr = a["cost"] / max(1, a["pack_size"])
    print(
        f"{a['pid']:3d} {nm:24s} | cal={a['caliber']:2d} pack={a['pack_size']:2d} "
        f"cost={a['cost']:4d} ({cpr:5.1f}/r) ac={a['ac_mod']:+3d} dr={a['dr_mod']:+4d} mult={a['dmg_mult']}/{a['dmg_div']}"
    )

print("\n=== ALL ARMOR (23) ===")
for a in sorted(armors, key=lambda x: x["cost"]):
    nm = inames.get(a["pid"], "?")[:26]
    print(
        f"{a['pid']:3d} {nm:26s} | cost={a['cost']:5d} ac={a['ac']:2d} "
        f"N={a['dt']['normal']:2d}/{a['dr']['normal']:2d} L={a['dt']['laser']:2d}/{a['dr']['laser']:2d} "
        f"P={a['dt']['plasma']:2d}/{a['dr']['plasma']:2d} E={a['dt']['explode']:2d}/{a['dr']['explode']:2d} pk={a['perk']}"
    )
