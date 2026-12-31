"""
Binary Fallout 2 .MAP parser (read-only) for:
- Map 064: maps\reddown.map (Redding Downtown)
- Map 009: maps\kladwtwn.map (Klamath Downtown)

Parses exact Fallout 2 MAP v19/v20 format:
- Header (236 bytes): version, name, default_pos, default_elev, default_ori, num_local_vars, script_id, map_flags, darkness, num_global_vars, map_id, timestamp
- Tiles: 100x100 roof+floor per active elevation (4 bytes each = 40,000 bytes/elev)
- Scripts: 5 groups (type 0..4), each group has count + chunks of 16 scripts + 2 ints
- Objects: total_objects, then per active elevation: count + serialized MapObject records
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

vfs, _, _, _ = efa.build_profile_vfs(GAME_DIR)

def get_vfs_bytes(rel):
    info = vfs[rel.lower()]
    if info.get("is_disk"):
        return Path(info["disk_path"]).read_bytes()
    return efa.extract_dat2_file(info)

# Load scripts.lst (1-based index)
scripts_txt, _ = efa.read_vfs_text(vfs[r"scripts\scripts.lst"])
SCRIPTS = [line.split(";")[0].strip().split()[0].lower() for line in scripts_txt.splitlines() if line.split(";")[0].strip()]

def sid_name(sid):
    if sid is None or sid < 0:
        return None
    idx = sid & 0x00FFFFFF
    if 0 <= idx < len(SCRIPTS):
        return SCRIPTS[idx]
    return f"SID_{sid}"

# Object type names from PID high byte (bits 24..27)
OBJ_TYPES = {0: "item", 1: "critter", 2: "scenery", 3: "wall", 4: "tile", 5: "misc"}

# Load PRO subtype for items/scenery if needed
PRO_CACHE = {}
def get_pro_subtype(pid):
    if pid in PRO_CACHE:
        return PRO_CACHE[pid]
    otype = (pid >> 24) & 0xF
    oid = pid & 0x00FFFFFF
    folder = {0: "items", 1: "critters", 2: "scenery", 3: "walls", 4: "tiles", 5: "misc"}.get(otype)
    lst_rel = f"proto\\{folder}\\{folder}.lst"
    PRO_CACHE[pid] = (otype, None, None)
    return PRO_CACHE[pid]

# Preload proto lsts for item & scenery subtypes
LST_MAPS = {}
for folder, otype in [("items", 0), ("critters", 1), ("scenery", 2), ("walls", 3), ("misc", 5)]:
    rel = f"proto\\{folder}\\{folder}.lst"
    if rel in vfs:
        txt, _ = efa.read_vfs_text(vfs[rel])
        LST_MAPS[otype] = [l.strip().lower() for l in txt.splitlines() if l.strip()]

PRO_SUBTYPE_CACHE = {}
def read_pro_info(pid):
    if pid in PRO_SUBTYPE_CACHE:
        return PRO_SUBTYPE_CACHE[pid]
    otype = (pid >> 24) & 0xF
    oid = pid & 0x00FFFFFF
    lst = LST_MAPS.get(otype, [])
    folder = {0: "items", 1: "critters", 2: "scenery", 3: "walls", 5: "misc"}.get(otype)
    subtype = None
    pro_file = None
    flags_ext = 0
    if folder and 1 <= oid <= len(lst):
        pro_file = lst[oid - 1]
        rel = f"proto\\{folder}\\{pro_file}"
        if rel in vfs:
            b = get_vfs_bytes(rel)
            if len(b) >= 36:
                # PRO header: pid(4), text_id(4), fid(4), light_dist(4), light_int(4), flags(4), flags_ext(4), sid(4), subtype(4)
                flags_ext = struct.unpack(">I", b[24:28])[0]
                if otype in (0, 2) and len(b) >= 36:
                    subtype = struct.unpack(">I", b[32:36])[0]
    res = (otype, subtype, pro_file, flags_ext)
    PRO_SUBTYPE_CACHE[pid] = res
    return res

def parse_object(data, off):
    # Base MapObject = 22 * 4 = 88 bytes (big-endian)
    start_off = off
    vals = struct.unpack_from(">22i", data, off)
    off += 88
    unk0, tile, x, y, sx, sy, frame, ori, fid, flags, elev, pid, cid, light_r, light_i, outline, sid_ptr, sid, inv_count, max_inv, u1, u2 = vals
    if inv_count < 0 or inv_count > 500 or tile < -1 or tile > 40000:
        raise ValueError(f"Drift at off={start_off}: tile={tile} pid={pid:#x} inv={inv_count} vals[:12]={vals[:12]}")
    # Additional fields depend on PID type & PRO subtype
    otype, subtype, pro_file, flags_ext = read_pro_info(pid)
    extra = {}
    if otype == 0:  # item
        if subtype == 3:  # weapon: ammo_count, ammo_pid
            off += 8
        elif subtype == 4:  # ammo: ammo_count
            off += 4
        elif subtype == 5:  # misc: charges
            off += 4
        elif subtype == 6:  # key: key_code
            off += 4
        # armor(0), container(1), drug(2): 0 extra bytes
    elif otype == 1:  # critter: 10 * 4 = 40 bytes (reaction, combat_flags, cur_hp, cur_rad, cur_poison, etc.)
        cvals = struct.unpack_from(">10i", data, off)
        off += 40
        extra["team"] = cvals[4]
        extra["ai_packet"] = cvals[5]
        extra["hp"] = cvals[7]
    elif otype == 2:  # scenery
        if subtype == 0:  # door: walk_thru_flag (4)
            extra["door_walk_thru"] = struct.unpack_from(">i", data, off)[0]
            off += 4
        elif subtype == 1:  # stairs: dest_tile, dest_map (8)
            off += 8
        elif subtype == 2:  # elevator: elev_type, elev_level (8)
            off += 8
        elif subtype in (3, 4):  # ladder bottom/top: dest_tile, dest_elev/map (8)
            off += 8
        # generic scenery (5): 0 bytes
    elif otype == 5:  # misc (exit grid etc.)
        # PID 0x05000010..0x05000017 exit grids have 16 bytes (map, tile, elev, ori)
        if 16 <= (pid & 0xFFFFFF) <= 23:
            off += 16

    # Inventory items (each: count(4) + recursive MapObject)
    inv = []
    for _ in range(max(0, inv_count)):
        icnt = struct.unpack_from(">i", data, off)[0]
        off += 4
        iobj, off = parse_object(data, off)
        inv.append({"count": icnt, "pid": iobj["pid"], "pro": iobj["pro"]})

    obj = {
        "tile": tile,
        "tx": tile % 200 if tile >= 0 else -1,
        "ty": tile // 200 if tile >= 0 else -1,
        "elev": elev,
        "ori": ori,
        "pid": pid,
        "otype": OBJ_TYPES.get(otype, str(otype)),
        "subtype": subtype,
        "pro": pro_file,
        "flags": flags,
        "sid": sid,
        "script": sid_name(sid),
        "inv_count": inv_count,
        "inv": inv,
        **extra,
    }
    return obj, off

def parse_map(rel):
    data = get_vfs_bytes(rel)
    version = struct.unpack_from(">I", data, 0)[0]
    name = data[4:20].split(b"\x00")[0].decode("ascii", errors="replace")
    def_pos, def_elev, def_ori, num_lvars, map_sid, map_flags = struct.unpack_from(">6i", data, 20)
    darkness, num_gvars, map_id, timestamp = struct.unpack_from(">4i", data, 44)
    # Header is 236 bytes
    off = 236
    # Global vars + Local vars (each 4 bytes)
    off += num_gvars * 4
    off += num_lvars * 4
    # Active elevations: bit 1=elev0 absent, bit 2=elev1 absent, bit 3=elev2 absent
    elevs = []
    if not (map_flags & 0x2): elevs.append(0)
    if not (map_flags & 0x4): elevs.append(1)
    if not (map_flags & 0x8): elevs.append(2)
    # Tiles: 100*100*4 = 40000 bytes per active elevation
    off += len(elevs) * 40000
    # Scripts section: 5 groups
    for g in range(5):
        cnt = struct.unpack_from(">i", data, off)[0]
        off += 4
        if cnt > 0:
            loop = cnt
            if loop % 16 > 0:
                loop += 16 - (loop % 16)
            check = 0
            for i in range(loop):
                # Script node: pid(4), next(4), ...
                spid = struct.unpack_from(">I", data, off)[0]
                stype = (spid >> 24) & 0xFF
                # Spatial(1) = 72 bytes, Timer(2) = 68 bytes, Item(3)/Critter(4)/System(0) = 64 bytes
                if stype == 1:
                    off += 72
                elif stype == 2:
                    off += 68
                else:
                    off += 64
                if (i % 16) == 15:
                    check += struct.unpack_from(">i", data, off)[0]
                    off += 8  # count_in_chunk + unknown
    # Objects section
    total_objs = struct.unpack_from(">i", data, off)[0]
    off += 4
    objs_by_elev = {}
    for e in elevs:
        ecnt = struct.unpack_from(">i", data, off)[0]
        off += 4
        objs = []
        for _ in range(ecnt):
            obj, off = parse_object(data, off)
            objs.append(obj)
        objs_by_elev[e] = objs
    return {
        "version": version,
        "name": name,
        "map_id": map_id,
        "map_sid": map_sid,
        "map_script": sid_name(map_sid),
        "elevs": elevs,
        "total_objs": total_objs,
        "objs_by_elev": objs_by_elev,
        "bytes_parsed": off,
        "bytes_total": len(data),
    }

def hex_dist(t1, t2):
    x1, y1 = t1 % 200, t1 // 200
    x2, y2 = t2 % 200, t2 // 200
    return max(abs(x1 - x2), abs(y1 - y2))

# 1. Parse REDDOWN.MAP
red = parse_map(r"maps\reddown.map")
print(f"REDDOWN.MAP: ver={red['version']} id={red['map_id']} script={red['map_script']} elevs={red['elevs']} objs={red['total_objs']} parsed={red['bytes_parsed']}/{red['bytes_total']}")
e0 = red["objs_by_elev"][0]

print("\n--- REDDOWN Elev 0: Key Critters ---")
for o in e0:
    if o["otype"] == "critter":
        if o["script"] and any(k in o["script"] for k in ("marion", "wanam", "sherif", "ascort", "lou", "fanny", "marge", "dan", "guard", "rd", "rc")):
            print(f"  tile={o['tile']} ({o['tx']},{o['ty']}) pid={o['pid']:#x} sid={o['sid']} script={o['script']} team={o.get('team')} ai={o.get('ai_packet')} inv={o['inv_count']}")

print("\n--- REDDOWN Elev 0: Objects within 10 tiles of 23286 or 22281 ---")
near_jail = [o for o in e0 if min(hex_dist(o["tile"], 23286), hex_dist(o["tile"], 22281)) <= 10]
for o in near_jail:
    if o["otype"] in ("critter", "item", "scenery") and (o["otype"] != "scenery" or o["subtype"] in (0, 1, 2, 3, 4) or o["script"]):
        print(f"  [{o['otype']} sub={o['subtype']}] tile={o['tile']} ({o['tx']},{o['ty']}) pid={o['pid']:#x} pro={o['pro']} sid={o['sid']} script={o['script']} flags={o['flags']:#x} inv={o['inv_count']}")

# Build ASCII grid around 23286 (tx=86, ty=116) and 22281 (tx=81, ty=111)
# x from 72..98, y from 104..124
grid_objs = {}
for o in e0:
    t = o["tile"]
    if t < 0: continue
    tx, ty = t % 200, t // 200
    if 70 <= tx <= 98 and 102 <= ty <= 125:
        ch = "."
        if o["otype"] == "wall": ch = "#"
        elif o["otype"] == "scenery" and o["subtype"] == 0: ch = "D"
        elif o["otype"] == "scenery": ch = "s"
        elif o["otype"] == "item" and o["subtype"] == 1: ch = "C"
        elif o["otype"] == "critter": ch = "N"
        # Priority: N > D > C > # > s
        prio = {"N": 5, "D": 4, "C": 3, "#": 2, "s": 1, ".": 0}
        if prio.get(ch, 0) > prio.get(grid_objs.get((tx, ty), "."), 0):
            grid_objs[(tx, ty)] = ch

print("\n--- REDDOWN JAIL ASCII GRID (x=72..96, y=104..123) ---")
print("Legend: #=wall D=door C=container N=critter s=scenery *=23286(jail) @=22281(exit)")
header = "     " + "".join(str((x // 10) % 10) for x in range(72, 97))
header2 = "     " + "".join(str(x % 10) for x in range(72, 97))
print(header)
print(header2)
for y in range(104, 124):
    row = []
    for x in range(72, 97):
        t = y * 200 + x
        if t == 23286: row.append("*")
        elif t == 22281: row.append("@")
        else: row.append(grid_objs.get((x, y), "."))
    print(f"y={y:3d} " + "".join(row))

# Also list containers on Elev 0 in REDDOWN
print("\n--- REDDOWN Elev 0: Containers (item subtype=1) ---")
for o in e0:
    if o["otype"] == "item" and o["subtype"] == 1:
        print(f"  tile={o['tile']} ({o['tx']},{o['ty']}) pid={o['pid']:#x} pro={o['pro']} script={o['script']} inv={o['inv_count']}")

# 2. Parse KLADWTWN.MAP
kla = parse_map(r"maps\kladwtwn.map")
print(f"\nKLADWTWN.MAP: ver={kla['version']} id={kla['map_id']} script={kla['map_script']} elevs={kla['elevs']} objs={kla['total_objs']} parsed={kla['bytes_parsed']}/{kla['bytes_total']}")
ke0 = kla["objs_by_elev"][0]
print("\n--- KLADWTWN Elev 0: Dunton brothers & stuff.int containers ---")
duntons = [o for o in ke0 if o["script"] and ("dunton" in o["script"] or "stuff" in o["script"])]
for o in duntons:
    print(f"  [{o['otype']} sub={o['subtype']}] tile={o['tile']} ({o['tx']},{o['ty']}) pid={o['pid']:#x} pro={o['pro']} sid={o['sid']} script={o['script']} inv={o['inv_count']}")
if duntons:
    dref = duntons[0]["tile"]
    print("\n--- KLADWTWN Elev 0: All containers within 18 tiles of Duntons ---")
    for o in ke0:
        if o["otype"] == "item" and o["subtype"] == 1 and hex_dist(o["tile"], dref) <= 18:
            print(f"  tile={o['tile']} ({o['tx']},{o['ty']}) dist={hex_dist(o['tile'], dref)} pid={o['pid']:#x} pro={o['pro']} script={o['script']} inv={o['inv_count']}")
