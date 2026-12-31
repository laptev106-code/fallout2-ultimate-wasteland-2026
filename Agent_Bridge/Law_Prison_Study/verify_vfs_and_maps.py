"""
Read-only VFS & Fallout 2 .MAP binary geometry verifier for Law & Prison Study.
Verifies:
1. Active VFS winners for key scripts & maps in C:\AG Projekt\Fallout2_Ultimate\Fallout2_Gameplay
2. Binary .MAP parsing of REDDOWN.MAP (Map 064) and KLADWTWN.MAP (Klamath Downtown)
   - Elevation 0 objects: critters, containers, doors, walls around key tiles
   - ASCII tile grid around Redding jail (23286 / 22281) and Dunton shop
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, r"c:\AG Projekt\Fallout2_Ultimate_Installer")
import tools.engine_full_audit as efa

GAME_DIR = r"C:\AG Projekt\Fallout2_Ultimate\Fallout2_Gameplay"
OUT_DIR = Path(r"c:\AG Projekt\Fallout2_Ultimate_Installer\Agent_Bridge\Law_Prison_Study")
OUT_DIR.mkdir(parents=True, exist_ok=True)

vfs, collisions, order, stats = efa.build_profile_vfs(GAME_DIR)

def read_vfs_bytes(rel):
    info = vfs.get(rel.lower())
    if not info:
        return None, None
    data, _ = efa.read_vfs_bytes(info) if hasattr(efa, "read_vfs_bytes") else (None, None)
    if data is None:
        # fallback: inspect info structure
        src = info[0] if isinstance(info, (list, tuple)) else info
        return None, str(src)
    return data, str(info)

# Check what helper functions efa provides
print("EFA_HELPERS:", [x for x in dir(efa) if "vfs" in x.lower() or "read" in x.lower() or "dat" in x.lower()])

KEY_PATHS = [
    r"scripts\gl_dynamic_theft.int",
    r"scripts\gl_pbs_steal.int",
    r"scripts\gl_pbs_barter.int",
    r"scripts\gl_quick_pickup.int",
    r"scripts\acelder.int",
    r"scripts\acmorlis.int",
    r"scripts\kcdunton.int",
    r"scripts\stuff.int",
    r"scripts\rcmarion.int",
    r"scripts\rcsherif.int",
    r"maps\reddown.map",
    r"maps\kladwtwn.map",
    r"data\maps.txt",
    r"scripts\scripts.lst",
]

print("\n=== ACTIVE VFS WINNERS ===")
winners = {}
for kp in KEY_PATHS:
    info = vfs.get(kp.lower())
    winners[kp] = str(info) if info else "NOT_IN_VFS"
    print(f"  {kp:<36} -> {winners[kp]}")

# Parse scripts.lst
scripts_info = vfs.get(r"scripts\scripts.lst")
scripts_txt, _ = efa.read_vfs_text(scripts_info)
script_list = []
for line in scripts_txt.splitlines():
    s = line.split(";")[0].strip()
    if s:
        script_list.append(s.split()[0].lower())

print(f"\nLoaded scripts.lst: {len(script_list)} entries")
for target in ["kcdunton.int", "stuff.int", "acelder.int", "acmorlis.int", "rcmarion.int", "rcsherif.int", "rcwanam.int"]:
    idxs = [i + 1 for i, name in enumerate(script_list) if name == target]
    print(f"  SID({target}) = {idxs}")

# Parse maps.txt for Map 064 and Klamath/Arroyo
maps_txt, _ = efa.read_vfs_text(vfs.get(r"data\maps.txt"))
import re
print("\n=== MAPS.TXT EXCERPTS (Arroyo / Klamath / Redding) ===")
for m in re.finditer(r"\[Map\s*(\d+)\]([^\[]+)", maps_txt, re.IGNORECASE):
    mid = int(m.group(1))
    body = m.group(2)
    if mid in (3, 4, 9, 10, 62, 63, 64, 65) or "redding" in body.lower() or "kladwtwn" in body.lower():
        name_m = re.search(r"map_name\s*=\s*([^\r\n]+)", body, re.I)
        lookup_m = re.search(r"lookup_name\s*=\s*([^\r\n]+)", body, re.I)
        scr_m = re.search(r"script\s*=\s*([^\r\n]+)", body, re.I)
        print(f"  Map {mid:03d}: map_name={name_m.group(1).strip() if name_m else '?'} | lookup={lookup_m.group(1).strip() if lookup_m else '?'} | script={scr_m.group(1).strip() if scr_m else '?'}")
