#!/usr/bin/env python3
"""Turn07 Gameplay quest overlay. Writes only under this directory.
Run python -B pack_turn07_quests.py, or --verify-overlay PATH to validate a merged DAT.
Requires master/tools and the pinned Gameplay donors. Never deploys or opens saves.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path
from typing import Any

if not __debug__:
    raise RuntimeError("Run WITHOUT -O: assertions enforce donor and ABI guards")
sys.dont_write_bytecode = True
Q = Path(__file__).resolve().parent
P = Q.parents[2]
assert Q == P / "Agent_Bridge" / "Turn07" / "Quest"
sys.path.insert(0, str(P))
from tools.engine_full_audit import build_profile_vfs as vfs
from tools.engine_full_audit import extract_dat2_file as get
from tools.engine_full_audit import read_dat2_directory as cat

sha = lambda b: hashlib.sha256(b).hexdigest()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--gameplay",
    type=Path,
    default=Path(r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"),
)
parser.add_argument("--verify-overlay", type=Path)
parser.add_argument(
    "--installed",
    action="store_true",
    help="Also assert merged overlay actually wins in Gameplay VFS",
)
args = parser.parse_args()
G = args.gameplay.resolve()
assert G.name.lower() == "fallout2_gameplay" and G.is_dir()
DAT = Q / "turn07_quests.dat"
if args.installed:
    assert args.verify_overlay is not None
v, c, o, _ = vfs(str(G))
assert "rpu_y_ecco.dat" in o and "ecco_top_compat.dat" in o
skip = {DAT.name.lower()}
if args.verify_overlay:
    skip.add(args.verify_overlay.name.lower())
archive_cache = {}
payload = {}


def source(k):
    k = k.lower().replace("/", "\\")
    info = v[k]
    if info["source"].lower() not in skip:
        return info
    src = next(s for s in reversed(c[k]) if s.lower() not in skip)
    p = G / "mods" / src
    if p.is_file():
        if src not in archive_cache:
            archive_cache[src] = cat(p)
        return dict(archive_cache[src][k], source=src)
    return {"is_disk": True, "disk_path": p / k, "source": src}


def read_info(i):
    b = Path(i["disk_path"]).read_bytes() if i.get("is_disk") else get(i)
    assert b is not None
    return b


def raw(k):
    k = k.lower().replace("/", "\\")
    if k not in payload:
        payload[k] = read_info(source(k))
    return payload[k]


def add(k, b):
    k = k.lower().replace("/", "\\")
    assert k not in patch and k in v and b and b != raw(k), k
    assert not (G / "DATA" / k).is_file(), ("loose override", k)
    patch[k] = b


patch = {}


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


tag_names = [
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
brace_names = ["dcvic", "ncalgern", "hczaius", "ncwritee", "rcascgrd", "vcrandal"]
compiler = P / "tools" / "compile.exe"
probe_src = Q / "source" / "f7quest.ssl.in"
anim_src = Q / "source" / "animfrvr.ssl"


def inputs():
    pkeys = {
        "scripts\\" + n
        for n in (
            "animfrvr.int",
            "ncalgern.int",
            "eastereg.int",
            "nibasdor.int",
            "scripts.lst",
            "scwestin.int",
        )
    }
    pkeys.update(("art\\heads\\heads.lst", "maps\\epasl.map", "data\\maps.txt"))
    for s in tag_names + ["vcconnar"]:
        pkeys.update(ms(s))
    for s in brace_names:
        pkeys.update(ms(s)[2:])
    return {
        **{k: [source(k)["source"], sha(raw(k))] for k in sorted(pkeys)},
        "fallout2.exe": sha((G / "fallout2.exe").read_bytes()),
        "tools/compile.exe": sha(compiler.read_bytes()),
        "source/f7quest.ssl.in": sha(probe_src.read_bytes()),
        "source/animfrvr.ssl": sha(anim_src.read_bytes()),
    }


pinned = json.loads((Q / "pins.json").read_text("ascii"))
current = inputs()
assert pinned == current, (
    "donor or compiler drift",
    sorted(k for k in set(pinned) | set(current) if pinned.get(k) != current.get(k)),
)
report: dict[str, Any] = {
    "inputs": len(current),
    "profile": G.name,
    "installed_verified": args.installed,
}


def native():
    root = Path(tempfile.mkdtemp(prefix="quest-build-", dir=Q))
    assert root.parent == Q and root.resolve().parent == Q
    try:
        shutil.copytree(P / "tools" / "headers", root / "headers")
        cwd = root / "unit"
        cwd.mkdir()

        def build(src, name):
            (cwd / (name + ".ssl")).write_bytes(src.read_bytes())
            cmd = [
                str(compiler),
                "-p",
                "-q",
                "-s",
                "-Iheaders",
                "-O2",
                name + ".ssl",
                "-o",
                name + ".int",
            ]
            r = subprocess.run(
                cmd,
                cwd=cwd,
                check=False,
                timeout=60,
                capture_output=True,
                env=dict(os.environ, TEMP=str(root), TMP=str(root)),
            )
            if r.returncode:
                raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
            return (cwd / (name + ".int")).read_bytes()

        return build(probe_src, "f7quest"), build(anim_src, "animfrvr")
    finally:
        assert root.resolve().parent == Q and root.name.startswith("quest-build-")
        for attempt in range(10):
            try:
                shutil.rmtree(root)
                break
            except PermissionError:
                if attempt == 9:
                    raise
                time.sleep(0.2)


probe, anim = native()
report["native"] = {"f7quest_probe": sha(probe), "animfrvr": sha(anim)}
assert sha(probe) == "0ac6fec8c4e3b550cbe4ff21f801bf58b70fd85a9d97cc84e5a51b991fe96944"
assert sha(anim) == "7dc19c02402743315bdfeeb032d644f4abc4da75774b7628b32af0615ca2aa79"
H = bytes.fromhex


def sub(b, pos, old, new):
    assert len(old) == len(new) and b[pos : pos + len(old)] == old, hex(pos)
    return b[:pos] + new + b[pos + len(old) :]


def body(b, n):
    ps = procs(b)
    a = ps[n]
    z = min((p for p in ps.values() if p > a), default=len(b))
    return a, z, b[a:z]


def check_sig(b, proc, pos, sig):
    a, z, _code = body(b, proc)
    assert a <= pos and pos + len(sig) <= z and b[pos : pos + len(sig)] == sig, (
        proc,
        hex(pos),
    )


def constant_refs(b, start_at):
    return [(p, op, x) for p, op, x in ops(b, start_at, len(b))]


def diff_at(a, b):
    assert len(a) == len(b) and procs(a) == procs(b)
    return [hex(i) for i, (l, r) in enumerate(zip(a, b)) if l != r]


def check_lvars(b, max_index):
    # Every local GET in these donors uses a direct push. For SETs the first
    # argument is a direct push too; one longer expression updates door damage.
    seq = constant_refs(b, min(procs(b).values()))
    refs = []
    for i, (p, op, x) in enumerate(seq):
        if op == 0x80C1:
            arg = seq[i - 1]
        elif op == 0x80C2:
            if p == 0x2D9E:
                assert b[0x2D86:0x2D9E] == H(
                    "c00100000004c0010000000480c1c0010000000080328039"
                )
                arg = seq[i - 6]
            elif seq[i - 1][1] == 0x8041:
                assert [item[1] for item in seq[i - 5 : i]] == [
                    0xC001,
                    0xC001,
                    0x80C1,
                    0xC001,
                    0x8041,
                ]
                arg = seq[i - 5]
            else:
                arg = seq[i - 2]
        else:
            continue
        assert arg[1] == 0xC001 and 0 <= arg[2] <= max_index, (hex(p), arg)
        refs.append((p, arg[2]))
    return refs


# Recompiled full animation, with guards ahead of registration, busy checks and timers.
assert set(procs(anim)) == set(procs(raw("scripts/animfrvr.int")))
for proc, numtimers in [
    ("map_enter_p_proc", 1),
    ("map_update_p_proc", 0),
    ("timed_event_p_proc", 1),
]:
    start, end, b = body(anim, proc)
    guard = (
        H("802bc001")
        + struct.pack(">I", start + 38)
        + H("80bcc001000000008033802fc00100000000800d8019802a8029800c801c")
    )
    assert b.startswith(guard) and len(guard) == 38, proc
    instructions = list(ops(anim, start, end))
    for opcode, num in ((0x8126, 1), (0x80F0, numtimers)):
        hits = [p for p, op, _ in instructions if op == opcode]
        assert len(hits) == num and all(p >= start + len(guard) for p in hits)
    assert b.count(H("80bcc001000000008126")) == 1
    assert b.count(H("80bcc00100000001c0010000000180f0")) == numtimers
assert len(anim) == 0x2D6
add("scripts/animfrvr.int", anim)
# The installed INT donors use older compiler optimizations. Never replace
# unrelated quest logic: link only same-length bytecode from the native probe.
assert procs(probe)["start"] == 0xA6 and probe.count(b"ncalgern\0") == 1
sname = "scripts/scripts.lst"
lst = raw(sname).split(b"\n")
for i, name, count in (
    (416, b"ncalgern", 1),
    (1048, b"nibasdor", 6),
    (1500, b"eastereg", 32),
):
    assert lst[i].lower().startswith(name + b".int") and lst[i].rstrip().endswith(
        b"local_vars=" + str(count).encode()
    )
lst[416] = lst[416].replace(b"local_vars=1", b"local_vars=2")
newlst = b"\n".join(lst)
assert (
    len(newlst) == len(raw(sname))
    and sum(a != b for a, b in zip(newlst, raw(sname))) == 1
)
add(sname, newlst)
# Old one-slot map saves have no trustworthy timer. Never inspect a neighbour:
# key = existing ASCII string "ncalgern" at offset 6 in the string table.
s = "scripts/ncalgern.int"
b = raw(s)
assert b[0x67A:0x68A] == H("00000068000a") + b"ncalgern\0\0"
assert len(b"ncalgern") == 8 and b.count(b"ncalgern\0") == 1
assert all(
    b"ncalgern" not in raw(k).lower()
    for k in v
    if k.endswith(".int")
    and k != "scripts\\ncalgern.int"
    and any(x.lower() not in skip for x in c[k])
)
read = H("c0010000000180c180ea8038802f")
write = H("c0010000000180eac0010000000cc0010000001880b4c00100008ca0803b803980c2")
check_sig(b, "talk_p_proc", 0xB36, read)
check_sig(b, "Node008", 0x1DA0, write)
assert probe[0xAE:0xBC] == H("900100000006819e") + read[8:]
assert probe[0xBC:0xDE] == H("900100000006") + write[6:-2] + H("819d")
patched = sub(sub(b, 0xB36, read, probe[0xAE:0xBC]), 0x1DA0, write, probe[0xBC:0xDE])
assert len(patched) == len(b)
assert not any(idx == 1 for p, idx in check_lvars(patched, 0))
report["Algernon_delta"] = diff_at(b, patched)
add(s, patched)
# Jotisz: keep tile comparison exactly 20122, read the slot already written by Node002.
s = "scripts/eastereg.int"
b = raw(s)
check_sig(b, "talk_p_proc", 0x16BE, H("c00100004e9a8033802f"))
check_sig(b, "Node002", 0x2206, H("c00100000008c0010000000180c2"))
a = H("c00100004e9a80c1c001000000008033802f")
check_sig(b, "talk_p_proc", 0x16CE, a)
assert probe[0x112:0x124] == H("c00100000008") + a[6:]
patched = sub(b, 0x16CE, a, probe[0x112:0x124])
assert patched.count(a) == 0 and patched.count(H("c00100004e9a8033")) == b.count(
    H("c00100004e9a8033")
)
report["Jotisz_delta"] = diff_at(b, patched)
add(s, patched)
# Nibasdor. LVAR3=0 uninitialised, =1 initialised, =2 initialised + trap XP awarded.
# The original map_enter tests exactly ==0 and writes 1 once. Lock XP stays in LVAR5.
s = "scripts/nibasdor.int"
b = raw(s)
check_sig(
    b,
    "map_enter_p_proc",
    0xC62,
    H("c0010000000380c1c001000000008033802fc00100000003c0010000000180c2"),
)
a = H(
    "c0010000000680c1c001000000008033802fc00100000006c0010000000180c2c0010000001980a1"
)
check_sig(b, "Disarm_Traps", 0x1EE6, a)
assert [(p, k) for p, k in check_lvars(b, 6) if k in (3, 6)] == [
    (0xC68, 3),
    (0xC80, 3),
    (0x1EEC, 6),
    (0x1F04, 6),
]
assert probe[0xE4:0x10C] == H(
    "c0010000000380c1c001000000018033802fc00100000003c0010000000280c2c0010000001980a1"
)
patched = sub(b, 0x1EE6, a, probe[0xE4:0x10C])
assert [(p, k) for p, k in check_lvars(patched, 5) if k == 3] == [
    (0xC68, 3),
    (0xC80, 3),
    (0x1EEC, 3),
    (0x1F04, 3),
]
report["Nibasdor_delta"] = diff_at(b, patched)
add(s, patched)

# ---- Maps ----
key = "maps/epasl.map"
b = raw(key)
u = lambda off: struct.unpack_from(">I", b, off)[0]
start = 303816
assert [u(start + delta) for delta in (4, 32, 36, 40, 44, 68, 88, 92)] == [
    32300,
    0x02000847,
    0xA0008000,
    0,
    0x02000816,
    0xFFFFFFFF,
    0x2C00756E,
    158,
]
assert (u(start + 88) & 0xFFFF) == 30062
maps = raw("data/maps.txt")
for n, name in [(158, "EPAMain"), (159, "epasl"), (170, "EPAMain1")]:
    parts = maps.split(f"[Map {n}]".encode())
    assert (
        len(parts) == 2
        and b"map_name=" + name.encode() + b"\r\n" in parts[1].split(b"[Map ")[0]
    )
assert "maps\\epamain1.map" in v and "maps\\epamain.map" not in v
import configparser

elev = configparser.ConfigParser(interpolation=None, strict=False)
elev.read(G / "mods" / "elevators.ini", encoding="latin1")
assert [
    elev.getint("28", field)
    for field in ("ID1", "Elevation1", "Tile1", "ID2", "Elevation2", "Tile2")
] == [170, 1, 30062, 159, 0, 33102]
patched = sub(b, 303908, H("0000009e"), H("000000aa"))
assert [i for i, (l, r) in enumerate(zip(b, patched)) if l != r] == [303911]
report["EPA"] = {
    "offset": 303908,
    "old": 158,
    "new": 170,
    "preserved_elevator": 28,
    "destination_elevation": 1,
    "destination_tile": 30062,
}
add(key, patched)

# ---- Head resources ----
# Validate signed-off retail binary directly; unlike some CE revisions, this
# 1.02d selects each count independently and returns on zero before choosing a fidget.
exe = (G / "fallout2.exe").read_bytes()


def va(addr, length):
    pe = struct.unpack_from("<I", exe, 0x3C)[0]
    sections = struct.unpack_from("<H", exe, pe + 6)[0]
    opt = struct.unpack_from("<H", exe, pe + 20)[0]
    base = struct.unpack_from("<I", exe, pe + 52)[0]
    for i in range(sections):
        off = pe + 24 + opt + 40 * i
        rva, rawlen, p = struct.unpack_from("<III", exe, off + 12)
        n = addr - base - rva
        if 0 <= n <= rawlen - length:
            return exe[p + n : p + n + length]
    raise ValueError(addr)


for addr, hx in [
    (0x418DD3, "8d7301"),
    (0x418E0B, "8d7701"),
    (0x447444, "e8331bfdff89c189c585c07519"),
    (0x447469, "c3"),
]:
    assert va(addr, len(H(hx))) == H(hx)
art = {}
for archive in (G / "master.dat", G / "CRITTER.DAT", G / "sfall.dat"):
    art.update({k: i for k, i in cat(archive).items() if k.startswith("art\\heads\\")})
art.update(
    {
        k: source(k)
        for k in v
        if k.startswith("art\\heads\\") and any(z.lower() not in skip for z in c[k])
    }
)
key = "art/heads/heads.lst"
lines = raw(key).split(b"\n")
assert len(lines) == 249 and lines[-1] == b""
slots = {
    25: ("gruth", (1, 1, 0)),
    132: ("sullj", (3, 3, 0)),
    133: ("sulla", (3, 3, 0)),
    134: ("sulma", (3, 3, 0)),
    135: ("sulca", (3, 3, 0)),
    136: ("sulro", (3, 3, 0)),
    137: ("sulpa", (3, 3, 0)),
    138: ("sulap", (2, 2, 0)),
    144: ("casap", (2, 2, 2)),
    148: ("myrap", (2, 2, 2)),
    199: ("badge", (2, 2, 2)),
}
report["heads"] = {}
checked = 0
for i, (stem, counts) in slots.items():
    old = (
        (stem if i != 199 else "badg") + (",1,1,1" if i == 25 else ",3,3,3")
    ).encode()
    assert lines[i] == old + b"\r\r"
    for num, family in zip(counts, "gnb"):
        files = [f"art\\heads\\{stem}{family}f{n}.frm" for n in (1, 2, 3)]
        assert [k in art for k in files] == [n < num for n in range(3)], (i, files)
        for k in files[:num]:
            assert not (G / "DATA" / k).is_file()
            frm = read_info(art[k])
            assert len(frm) > 74 and struct.unpack_from(">I", frm, 0)[0] == 4
            assert struct.unpack_from(">H", frm, 8)[0] > 0
            w, h, sz = struct.unpack_from(">HHI", frm, 62)
            assert w * h == sz > 0 and 74 + sz <= len(frm)
            checked += 1
    new = stem + "," + ",".join(map(str, counts))
    report["heads"][i] = new
    lines[i] = new.encode() + b"\r\r"
assert not any(
    k.startswith("art\\heads\\badg") and not k.startswith("art\\heads\\badge")
    for k in art
)
report["fidgets_checked"] = checked
assert sum(a != b for a, b in zip(raw(key).split(b"\n"), lines)) == 11
add(key, b"\n".join(lines))


# ---- Message resources. Match by ID and preserve every non-empty LipTag. ----
def effective(k):
    return patch.get(k) or raw(k)


def validate_msg(b, k):
    encoding = "cp1251" if "\\russian\\" in k else "latin1"
    assert not b.startswith(b"\xef\xbb\xbf")
    assert b.decode(encoding).encode(encoding) == b
    assert len(entries(b)) == len(recs(b)), ("duplicate IDs", k)


def append_msg(b, i, tag, text):
    assert i not in entries(b) and b.endswith(b"\n")
    eol = b"\r\r\n" if b.endswith(b"\r\r\n") else b"\r\n"
    return b + b"{" + str(i).encode() + b"}{" + tag + b"}{" + text + b"}" + eol


weston = b"All right, then. You do the job, I pay you. Turn me down and you won't walk out of here alive. So, what'll it be?"
assert b"{" not in weston and b"}" not in weston
report["tags"] = {}
for s in tag_names:
    keys = ms(s)
    m, f, r, rf = [entries(raw(k)) for k in keys]
    assert set(m) == set(f) and set(r) == set(rf)
    notices = {}
    for i, (tag, text) in m.items():
        ft, txt = f[i]
        if ft == tag:
            continue
        # The two original lower-case semantic labels in NEW(R1)/VCRANDAL
        # differ by gender in BOTH languages and are deliberately out of scope.
        assert not tag and ft and ft == r[i][0] == rf[i][0] and text == txt, (s, i)
        assert re.fullmatch(rb"[A-Za-z0-9_]+", ft)
        notices[i] = ft
    assert notices
    report["tags"][s] = len(notices)

    def repl(match, notices=notices):
        i = int(match[1])
        if i not in notices:
            return match[0]
        assert not match[2]
        return b"{" + match[1] + b"}{" + notices[i] + b"}{" + match[3] + b"}"

    k = keys[0]
    b = rx.sub(repl, raw(k))
    assert list(entries(b)) == list(m)
    assert [txt for _, _, txt in recs(b)] == [txt for _, _, txt in recs(raw(k))]
    assert all(entries(b)[i][0] == f[i][0] for i in m)
    if s == "scwestin":
        # The effective patch calls GSAY_REPLY(471,7700) here; both English files missed it.
        bs = raw("scripts/scwestin.int")
        assert procs(bs)["Node007"] == 0x305E and bs[0x3082:0x3090] == H(
            "c001000001d7c00100001e14811e"
        )
        assert (
            set(r) - set(m) == {7700} and r[7700] == rf[7700] and r[7700][0] == b"WEST9"
        )
        b = append_msg(b, 7700, b"WEST9", weston)
        add(keys[1], append_msg(raw(keys[1]), 7700, b"WEST9", weston))
    add(k, b)
    assert entries(b).keys() == entries(effective(keys[1])).keys()
    validate_msg(b, k)
assert sum(report["tags"].values()) == 770
assert entries(effective(en("vcdrtroy")))[117][0] == b"TROY1"
assert entries(effective(en("scwestin")))[103][0] == b"WEST1"
assert entries(effective(en("scwestin")))[7700] == (b"WEST9", weston)
# ID 813: keep the actual last (winning) entry, not the superseded typo.
key = en("vcconnar")
donor = raw(key)
bad = b"{813}{}{I'll have to thing about this.}\r\n"
good = b"{813}{}{I'll have to double-check that.}"
assert donor.count(bad) == donor.count(good) == 1 and donor.index(bad) < donor.index(
    good
)
assert donor.count(b"{813}") == 2
b = donor.replace(bad, b"")
assert (
    entries(b) == entries(donor)
    and entries(b)[813] == entries(raw(ms("vcconnar")[1]))[813]
)
validate_msg(b, key)
add(key, b)
report["removed_813_bytes"] = len(bad)
# Remove a literal extra opening brace only where the corresponding male ID
# already has exactly that text (including CP1251 bytes, whitespace and lip tag).
report["removed_literal_braces"] = {}
for s in brace_names:
    male, k = ms(s)[2:]
    m = entries(raw(male))
    f = entries(raw(k))
    remove = {}
    for i, (tag, text) in f.items():
        if not text.startswith(b"{"):
            continue
        assert m[i] == (tag, text[1:])
        remove[i] = text[1:]

    def clean(match, remove=remove):
        i = int(match[1])
        if i not in remove:
            return match[0]
        return b"{" + match[1] + b"}{" + match[2] + b"}{" + remove[i] + b"}"

    b = rx.sub(clean, raw(k))
    assert len(raw(k)) - len(b) == len(remove) > 0
    assert [(i, tag) for i, tag, _ in recs(b)] == [
        (i, tag) for i, tag, _ in recs(raw(k))
    ]
    assert {i: (tag, remove.get(i, text)) for i, (tag, text) in f.items()} == entries(b)
    report["removed_literal_braces"][s] = sorted(remove)
    validate_msg(b, k)
    add(k, b)
assert sum(len(xs) for xs in report["removed_literal_braces"].values()) == 41
report["dialog"] = {}
for s in ("vcdrtroy", "vcconnar", "scwestin"):
    keys = ms(s)
    data = [entries(effective(k)) for k in keys]
    for k in keys:
        validate_msg(effective(k), k)
    a, b, r, rf = data
    assert set(a) == set(b) and set(r) == set(rf)
    assert set(a) <= set(r) and all(
        a[i][0] == b[i][0] == r[i][0] == rf[i][0] for i in a
    )
    extra = sorted(set(r) - set(a))
    assert extra == (
        [10139, 10283, 10304, 10311, 10316, 10369, 10373] if s == "vcdrtroy" else []
    )
    report["dialog"][s] = {
        "ids_en_m_f_ru_m_f": [len(x) for x in data],
        "nonempty_tags": [sum(bool(tag) for tag, t in x.values()) for x in data],
        "RU_gender_aliases": extra,
    }

# ---- Deterministic DAT2 output, independent re-open and optional merged deployment check ----
assert len(patch) == 33, sorted(patch)


def pack(records):
    disk = bytearray()
    directory = bytearray(struct.pack("<I", len(records)))
    for k, b in sorted(records.items()):
        name = k.encode("ascii")
        assert "\\" in k and ".." not in k and not k.startswith("\\")
        data = zlib.compress(b, 9)
        directory += (
            struct.pack("<I", len(name))
            + name
            + struct.pack("<BIII", 1, len(b), len(data), len(disk))
        )
        disk += data
    return bytes(
        disk
        + directory
        + struct.pack("<II", len(directory), len(disk) + len(directory) + 8)
    )


def safe_write(p, b):
    assert p.parent.resolve() == Q
    t = p.with_name(p.name + ".pending")
    assert not t.exists()
    with open(t, "xb") as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    os.replace(t, p)


def check(path, exact):
    b = path.read_bytes()
    size, n = struct.unpack_from("<II", b, len(b) - 8)
    assert n == len(b) and 4 <= size < n - 8
    count = struct.unpack_from("<I", b, n - size - 8)[0]
    idx = cat(path)
    assert len(idx) == count and set(patch) <= set(idx)
    if exact:
        assert set(patch) == set(idx)
    for k, expected in sorted(patch.items()):
        row = idx[k]
        assert 0 <= row["offset"] and row["offset"] + row["pack_size"] <= n - size - 8
        assert row["real_size"] == len(expected) and get(row) == expected, k
        if args.installed:
            assert (
                Path(v[k]["archive"]).resolve() == path.resolve()
                and read_info(v[k]) == expected
            ), (k, c[k])
    return sha(b)


dat = pack(patch)
report["candidate"] = {
    "name": DAT.name,
    "size": len(dat),
    "sha256": sha(dat),
    "count": len(patch),
}
report["files"] = {
    k: {
        "donor": source(k)["source"],
        "before": sha(raw(k)),
        "size": len(payload),
        "sha256": sha(payload),
    }
    for k, payload in sorted(patch.items())
}
if args.verify_overlay:
    digest = check(args.verify_overlay, False)
    print(
        "VERIFIED",
        len(patch),
        "Turn07 quest entries in",
        args.verify_overlay.name,
        "SHA256",
        digest,
        "installed:",
        args.installed,
    )
else:
    if DAT.exists():
        assert DAT.read_bytes() == dat, (
            "Existing candidate differs; refusing silent replacement"
        )
    else:
        safe_write(DAT, dat)
    assert check(DAT, True) == sha(dat)
    safe_write(
        Q / "quest_verification.json",
        (json.dumps(report, indent=2, ensure_ascii=True) + "\n").encode("ascii"),
    )
    print("STAGED, NOT DEPLOYED:", report["candidate"])
