#!/usr/bin/env python3
"""Build a hard-allowlisted Canon subset, never importing a Gameplay script list or EcCo code."""

import argparse
import configparser
import hashlib
import json
import os
import re
import struct
import sys
import zlib
from pathlib import Path

if not __debug__:
    raise RuntimeError("No optimized mode")
sys.dont_write_bytecode = True
Q = Path(__file__).resolve().parent
P = Q.parents[2]
assert Q == P / "Agent_Bridge" / "Turn07" / "Quest"
sys.path.insert(0, str(P))
from tools.engine_full_audit import build_profile_vfs as vfs
from tools.engine_full_audit import extract_dat2_file as get
from tools.engine_full_audit import read_dat2_directory as cat


def sha(data):
    return hashlib.sha256(data).hexdigest()


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--hd", type=Path, default=Path(r"E:\Games\Fallout2_Ultimate\Fallout2_HD")
)
parser.add_argument("--common", type=Path, default=Q / "turn07_quests.dat")
parser.add_argument("--verify-overlay", type=Path)
parser.add_argument("--installed", action="store_true")
args = parser.parse_args()
root = args.hd.resolve()
dest = Q / "turn07_hd_quests.dat"
assert root.name.lower() == "fallout2_hd"
if args.installed:
    assert args.verify_overlay is not None
v, c, o, _ = vfs(str(root))
assert not any("ecco" in name.lower() for name in o)
skip = {dest.name.lower()}
if args.verify_overlay:
    skip.add(args.verify_overlay.name.lower())


def data(info):
    if info.get("is_disk"):
        return Path(info["disk_path"]).read_bytes()
    return get(info)


def donor(k):
    i = v[k]
    if i["source"].lower() not in skip:
        return i["source"], data(i)
    s = next(x for x in reversed(c[k]) if x.lower() not in skip)
    f = root / "mods" / s
    return s, get(cat(f)[k]) if f.is_file() else (f / k).read_bytes()


manifest = json.loads((Q / "quest_verification.json").read_text("ascii"))
assert (
    manifest["candidate"]["sha256"]
    == "e57e4557cd68fb10ab4942fe51130b58541e1b13d896579a3e26e076ce9069b5"
)
if args.common.resolve() == Q / "turn07_quests.dat":
    assert sha(args.common.read_bytes()) == manifest["candidate"]["sha256"]
base = cat(args.common)
safe = {
    r"art\heads\heads.lst": "qa_phase4_fidgets.dat",
    r"maps\epasl.map": "rpu.dat",
    r"scripts\animfrvr.int": "rpu.dat",
    r"scripts\eastereg.int": "rpu.dat",
}
out = {}
for k, archive in safe.items():
    src, b = donor(k)
    m = manifest["files"][k]
    assert src == archive == m["donor"] and sha(b) == m["before"]
    assert not (root / "DATA" / k).is_file()
    out[k] = get(base[k])
    assert sha(out[k]) == m["sha256"]
assert (
    sha((root / "fallout2.exe").read_bytes())
    == "b3b100fd6fe447bd187604ebb516edfbde767340c3695d22327227d33cac80ae"
)
assert (
    sha(donor(r"scripts\scripts.lst")[1])
    == "49cc9c1e23301a88d4cd4f545e8b4cd66c91fb7932866f49069cd18440b6c67b"
)
maps = donor(r"data\maps.txt")[1]
assert sha(maps) == "0730a15e50ce39b97b00de0af43f342db2ae70428025f365031d13a8604d155a"
for n, name in [(158, "EPAMain"), (159, "epasl"), (170, "EPAMain1")]:
    assert (
        f"map_name={name}\r\n".encode()
        in maps.split(f"[Map {n}]".encode())[1].split(b"[Map ")[0]
    )
assert (
    sha(donor(r"maps\epamain1.map")[1])
    == "229e049caec977cd7974dcf12ac4a05213f78fe0d6c6e2e33bc4dc59db60a4a1"
)
assert r"maps\epamain.map" not in v
elev = configparser.ConfigParser(strict=False, interpolation=None)
elev.read(root / "mods" / "elevators.ini", encoding="latin1")
assert [
    elev.getint("28", k)
    for k in ("ID1", "Elevation1", "Tile1", "ID2", "Elevation2", "Tile2")
] == [170, 1, 30062, 159, 0, 33102]
art = {}
for archive in ["master.dat", "CRITTER.DAT", "sfall.dat"]:
    art.update(
        {k: i for k, i in cat(root / archive).items() if k.startswith("art\\heads\\")}
    )
art.update(
    {k: i for k, i in v.items() if k.startswith("art\\heads\\") and k.endswith(".frm")}
)
assert r"maps\epamain.map" not in cat(root / "master.dat")
lines = out[r"art\heads\heads.lst"].split(b"\n")
assert len(lines) == 249
checked = 0
for key, row in manifest["heads"].items():
    i = int(key)
    assert lines[i].strip().decode() == row
    base_name, g, n, b = row.split(",")
    for prefix, declared in zip("gnb", (g, n, b), strict=True):
        for idx in (1, 2, 3):
            name = f"art\\heads\\{base_name}{prefix}f{idx}.frm"
            assert (name in art) == (idx <= int(declared)) and not (
                root / "DATA" / name
            ).is_file()
            if name not in art:
                continue
            frm = data(art[name])
            w, h, sz = struct.unpack_from(">HHI", frm, 62)
            assert (
                struct.unpack_from(">I", frm)[0] == 4
                and w * h == sz > 0
                and 74 + sz <= len(frm)
            )
            checked += 1
assert checked == 60


def pack(records):
    disk = bytearray()
    directory = bytearray(struct.pack("<I", len(records)))
    for k, b in sorted(records.items()):
        name = k.encode("ascii")
        z = zlib.compress(b, 9)
        directory += (
            struct.pack("<I", len(name))
            + name
            + struct.pack("<BIII", 1, len(b), len(z), len(disk))
        )
        disk += z
    return bytes(
        disk
        + directory
        + struct.pack("<II", len(directory), len(disk) + len(directory) + 8)
    )


# Correct the original RPU door in situ, never substitute the larger EcCo script.
def procs(b):
    n = struct.unpack_from(">I", b, 42)[0]
    names = 46 + 24 * n
    result = {}
    for i in range(n):
        name, _flags, _t, _cond, start, _argc = struct.unpack_from(
            ">6I", b, 46 + i * 24
        )
        s = b[names + name :].split(b"\0")[0].decode("ascii", "replace")
        result[s] = start
    return result


def ops(b, pos, end):
    while pos < end:
        op = struct.unpack_from(">H", b, pos)[0]
        size = 6 if op & 0x4000 or op & 0x1000 or op & 0x2000 else 2
        arg = struct.unpack_from(">I", b, pos + 2)[0] if size == 6 else None
        yield pos, op, arg
        pos += size


rx = re.compile(rb"\{(\d+)\}\{([^}]*)\}\{([^}]*)\}", re.DOTALL)


def recs(b):
    return [(int(a), b, t) for a, b, t in rx.findall(b)]


def entries(b):
    return {a: (b, t) for a, b, t in recs(b)}


def msg(loc, sub, s):
    return "text\\" + loc + "\\" + sub + "\\" + s + ".msg"


def en(s):
    return msg("english", "dialog", s)


def ms(s):
    return [
        msg(l, su, s)
        for l in ("english", "russian")
        for su in ("dialog", "dialog_female")
    ]


hnames = [
    "acklint",
    "fcronmey",
    "hcjacob",
    "hcsteve",
    "mcmiria",
    "ncftully",
    "nckitty",
    "ncliljes",
    "ncmason",
    "ncrenesc",
    "ncsalvat",
    "ncstulit",
    "scwestin",
    "vcbarkus",
    "vcdrtroy",
    "vcgreg",
    "vcstark",
    "vcwalace",
]
targets = {k for s in hnames + ["vcconnar"] for k in ms(s)}
targets.update(k for s in ["dcvic", "ncalgern"] for k in ms(s)[2:])
targets.update([r"scripts\nibasdor.int", r"scripts\scwestin.int"])
pins = json.loads((Q / "pins_hd.json").read_text("ascii"))
assert targets == set(pins)
records = {}
for k, (expected, signature) in pins.items():
    src, content = donor(k)
    assert src == expected and sha(content) == signature and "ecco" not in src.lower()
    records[k] = content
door = r"scripts\nibasdor.int"
h = bytes.fromhex
nib = records[door]
assert sha(nib) == "eca608b8eaac2910fb49ad83a1f96d68627e09f2566fd8476cd9aad12b348c53"
assert procs(nib)["map_enter_p_proc"] == 0xCAC and procs(nib)["Disarm_Traps"] == 0x1EC2
assert nib[0xCB4:0xCD4] == h(
    "c0010000000380c1c001000000008033802fc00100000003c0010000000180c2"
)
assert nib[0x1F38:0x1F60] == h(
    "c0010000000680c1c001000000008033802fc00100000006c0010000000180c2c0010000001980a1"
)


def refs(b):
    seq = list(ops(b, min(procs(b).values()), len(b)))
    result = []
    for i, (p, op, _arg) in enumerate(seq):
        if op not in (0x80C1, 0x80C2):
            continue
        index = seq[i - (1 if op == 0x80C1 else 2)]
        assert index[1] == 0xC001
        result.append((p, index[2]))
    return result


assert [(p, k) for p, k in refs(nib) if k in (3, 6)] == [
    (0xCBA, 3),
    (0xCD2, 3),
    (0x1F3E, 6),
    (0x1F56, 6),
]
# Same certified comparison and assignment as the compiled "if LVAR3 == 1: LVAR3 := 2" probe.
replacement = h(
    "c0010000000380c1c001000000018033802fc00100000003c0010000000280c2c0010000001980a1"
)
out[door] = nib[:0x1F38] + replacement + nib[0x1F60:]
assert all(0 <= idx <= 5 for _, idx in refs(out[door]))
assert procs(out[door]) == procs(nib) and len(nib) == len(out[door])
assert [i for i, (a, b) in enumerate(zip(nib, out[door], strict=True)) if a != b] == [
    0x1F3D,
    0x1F45,
    0x1F4F,
    0x1F55,
]
# Self-contained 4-way HD tag restore; no Gameplay text import, even for equal SHA.
tag_count = 0
for s in hnames:
    keys = ms(s)
    m, f, r, rf = [entries(records[k]) for k in keys]
    assert set(m) == set(f) and set(r) == set(rf)
    mods = {}
    for i, (tag, t) in m.items():
        ft, txt = f[i]
        if ft == tag:
            continue
        assert not tag and ft and ft == r[i][0] == rf[i][0] and t == txt
        mods[i] = ft
    assert mods
    tag_count += len(mods)

    def replace(match, mods=mods):
        idx = int(match[1])
        if idx not in mods:
            return match[0]
        return b"{" + match[1] + b"}{" + mods[idx] + b"}{" + match[3] + b"}"

    k = keys[0]
    val = rx.sub(replace, records[k])
    assert [t for _, _, t in recs(val)] == [t for _, _, t in recs(records[k])]
    assert all(entries(val)[i][0] == f[i][0] for i in m)
    if s == "scwestin":
        assert records[r"scripts\scwestin.int"][0x3082:0x3090] == h(
            "c001000001d7c00100001e14811e"
        )
        assert (
            set(r) - set(m) == {7700} and r[7700] == rf[7700] and r[7700][0] == b"WEST9"
        )
        line = b"{7700}{WEST9}{All right, then. You do the job, I pay you. Turn me down and you won't walk out of here alive. So, what'll it be?}"
        assert records[keys[1]].endswith(b"\r\r\n") and val.endswith(b"\r\n")
        val += line + b"\r\n"
        out[keys[1]] = records[keys[1]] + line + b"\r\r\n"
    out[k] = val
assert tag_count == 871
assert entries(out[en("vcdrtroy")])[117][0] == b"TROY1"
assert len(entries(out[en("vcdrtroy")])) == 312
assert entries(out[en("scwestin")])[7700][0] == b"WEST9"
assert 813 not in entries(records[en("vcconnar")])
cleaned = 0
for s in ("dcvic", "ncalgern"):
    m, k = ms(s)[2:]
    male = entries(records[m])

    def cleanup(match, male=male):
        t = match[3]
        if not t.startswith(b"{"):
            return match[0]
        assert male[int(match[1])] == (match[2], t[1:])
        return b"{" + match[1] + b"}{" + match[2] + b"}{" + t[1:] + b"}"

    out[k] = rx.sub(cleanup, records[k])
    assert [(i, tag) for i, tag, _t in recs(records[k])] == [
        (i, tag) for i, tag, _t in recs(out[k])
    ]
    cleaned += len(records[k]) - len(out[k])
assert cleaned == 28
allowed = (
    set(safe)
    | {en(s) for s in hnames}
    | {ms("scwestin")[1], ms("dcvic")[3], ms("ncalgern")[3], door}
)
assert set(out) == allowed and len(out) == 26
for k, b in out.items():
    assert not (root / "DATA" / k).is_file()
    if k.endswith(".msg"):
        assert len(entries(b)) == len(recs(b))
        enc = "cp1251" if "\\russian\\" in k else "latin1"
        assert b.decode(enc).encode(enc) == b
print(
    "HD original RPU nibasdor",
    sha(out[door]),
    "recovered tags",
    tag_count,
    "literal brace fixes",
    cleaned,
)

blob = pack(out)
path = args.verify_overlay or dest
if not args.verify_overlay:
    if dest.exists():
        assert dest.read_bytes() == blob
    else:
        pending = dest.with_name(dest.name + ".pending")
        with pending.open("xb") as f:
            f.write(blob)
            f.flush()
            os.fsync(f.fileno())
        os.replace(pending, dest)
idx = cat(path)
if not args.verify_overlay:
    assert set(idx) == set(out)
for key, entry in out.items():
    assert get(idx[key]) == entry
    if args.installed:
        assert (
            Path(v[key]["archive"]).resolve() == path.resolve()
            and data(v[key]) == entry
        )
print(
    "HD subset",
    len(out),
    "entries",
    checked,
    "FRM; verified",
    path.name,
    path.stat().st_size,
    sha(path.read_bytes()),
    "installed",
    args.installed,
)

if not args.verify_overlay:
    evidence = {
        "candidate": {
            "name": dest.name,
            "sha256": sha(blob),
            "size": len(blob),
            "count": len(out),
        },
        "files": {
            k: {
                "donor": donor(k)[0],
                "before": sha(donor(k)[1]),
                "sha256": sha(b),
                "size": len(b),
            }
            for k, b in sorted(out.items())
        },
        "Troy_Hd_ids": len(entries(out[en("vcdrtroy")])),
        "troy_117": "TROY1",
        "westin_7700": "WEST9",
        "literal_braces": cleaned,
        "tags_restored": tag_count,
        "actual_fidgets": checked,
        "nibasdor_delta": ["0x1f3d", "0x1f45", "0x1f4f", "0x1f55"],
    }
    meta = Q / "quest_hd_verification.json"
    serial = (json.dumps(evidence, indent=2, ensure_ascii=True) + "\n").encode("ascii")
    if meta.exists():
        assert meta.read_bytes() == serial
    else:
        with meta.open("xb") as f:
            f.write(serial)
