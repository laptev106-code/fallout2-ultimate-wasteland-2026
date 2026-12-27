import collections
import hashlib
import json
import os
import re
import struct
import sys
import zlib
from collections import defaultdict
from pathlib import Path

P = Path("E:/FALLOUT Ult pjt")
L = Path("E:/Games/Fallout2_Ultimate")
T = P / "Agent_Bridge" / "Turn08" / "Dialogue" / "Neutral"
sys.path.insert(0, str(P / "tools"))
import engine_full_audit as au

if not __debug__:
    raise SystemExit("validation disabled")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def payload(info):
    return (
        Path(info["disk_path"]).read_bytes()
        if info.get("is_disk")
        else au.extract_dat2_file(info)
    )


def procedures(b):
    n = struct.unpack_from(">I", b, 42)[0]
    assert n < 10000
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
        size = 6 if op & 0x7000 else 2
        arg = struct.unpack_from(">I", b, pos + 2)[0] if size == 6 else None
        yield pos, op, arg
        pos += size


def code(b):
    pr = procedures(b)
    for name, start, end in zip(pr, pr.values(), [*list(pr.values())[1:], len(b)]):
        if start and end > start:
            yield name, list(ops(b, start, end))


def reaches(b):
    pr = procedures(b)
    graph = defaultdict(set)
    pl = list(pr)
    for pn, t in code(b):
        for j, (p, op, a) in enumerate(t[:-1]):
            if (
                op == 0xC001
                and a < len(pl)
                and (
                    t[j + 1][1] == 0x8005
                    or (
                        j + 2 < len(t)
                        and t[j + 2][1] in (0x8121, 0x811F)
                        and t[j + 1][1] == 0xC001
                    )
                )
            ):
                graph[pn].add(pl[a])
    paths = {}
    q = collections.deque([[n] for n in pl if n.endswith("_p_proc") or n == "start"])
    while q:
        path = q.popleft()
        x = path[-1]
        if x in paths:
            continue
        paths[x] = path
        for t in sorted(graph.get(x, set())):
            q.append(path + [t])
    return paths


def lit(i):
    return struct.pack(">HI", 0xC001, i)


def match_int(b, node, seq):
    start = procedures(b)[node]
    t = dict(code(b))[node]
    allow = {x[0] for x in t}
    p = b.index(seq, start, t[-1][0] + 2)
    assert p in allow and b.count(seq, start, t[-1][0] + 2) == 1
    return hex(p)


def make(path, x):
    assert (
        path.is_relative_to(T)
        and T.resolve() == T
        and path.parent.resolve() == path.parent
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.is_file() and path.read_bytes() == x, path
        return
    with path.open("xb") as f:
        f.write(x)
        f.flush()
        os.fsync(f.fileno())


def row(raw):
    res = re.findall(rb"\{\s*(-?\d+)\s*\}\s*\{([^{}]*)\}\s*\{([^{}]*)\}", raw)
    assert len(res) * 3 == raw.count(b"{") == raw.count(b"}") and b"\0" not in raw
    return {int(i): (tag, body) for i, tag, body in res}


def msg(l, n):
    return (
        "text\\"
        + ("russian" if l.startswith("ru") else "english")
        + "\\dialog"
        + ("_female" if l.endswith("F") else "")
        + "\\"
        + n
        + ".msg"
    )


def pack(src, table, changes):
    d = bytearray()
    idx = bytearray(struct.pack("<I", len(table.keys() | changes.keys())))
    for k in sorted(table.keys() | changes.keys()):
        if k in changes:
            name = k.encode("ascii")
            raw = changes[k]
            size = len(raw)
            dat = zlib.compress(raw, 9)
            flag = 1
        else:
            e = table[k]
            name = e["name"].encode("ascii")
            size = e["real_size"]
            dat = src[e["offset"] : e["offset"] + e["pack_size"]]
            flag = e["packed"]
        idx += (
            struct.pack("<I", len(name))
            + name
            + struct.pack("<BIII", flag, size, len(dat), len(d))
        )
        d += dat
    return bytes(d + idx + struct.pack("<II", len(idx), len(d) + len(idx) + 8))


def go(profile, fn, pin):
    base = L / profile
    winner = base / "mods" / fn
    assert (
        sha((base / "ddraw.dll").read_bytes())
        == "6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22"
    )
    assert sha(winner.read_bytes()) == pin
    v, _collisions, order, _ = au.build_profile_vfs(base)
    assert order[-1] == fn
    table = au.read_dat2_directory(winner)
    scripts = payload(v[r"scripts\scripts.lst"]).decode("latin1").split("\n")
    sid = {
        x.split(".")[0].lower().strip(): j + 1
        for j, x in enumerate(scripts)
        if ".int" in x.lower()
    }

    def ref(k):
        return payload(v[k])

    rpu = au.read_dat2_directory(base / "mods" / "rpu.dat")
    master = au.read_dat2_directory(base / "master.dat")
    changes = {}
    manifest = []

    def add(n, l, i, tag, text, detail):
        k = msg(l, n)
        old = ref(k)
        raw = changes.get(k, old)
        assert (
            i not in row(raw)
            and text
            and not set(b"{}\0").intersection(text)
            and len(text) < 900
        )
        assert len(tag) <= 8 and b"%" not in text
        assert tag == b"" or re.fullmatch(rb"[A-Za-z0-9_]+", tag)
        nl = b"\r\n" if b"\r\n" in old else b"\n"
        new = (
            raw
            + (b"" if raw.endswith(b"\n") else nl)
            + b"{"
            + str(i).encode("ascii")
            + b"}{"
            + tag
            + b"}{"
            + text
            + b"}"
            + nl
        )
        assert row(new) == (row(raw) | {i: (tag, text)})
        new.decode("cp1251" if l.startswith("ru") else "latin1")
        changes[k] = new
        manifest.append(
            {"key": k, "id": i, "tag": tag.decode(), "text_sha256": sha(text), **detail}
        )

    def ru(n, node, pos, a, b, entries):
        path = "scripts\\" + n + ".int"
        win = ref(path)
        routes = reaches(win)
        seq = (
            lit(sid[n])
            + lit(a)
            + (lit(b) + bytes.fromhex("80b4") if b else b"")
            + bytes.fromhex("8105")
        )
        assert match_int(win, node, seq) == hex(pos) and node in routes
        female = msg("ruF", n)
        male = msg("ruM", n)
        assert (
            v[female]["source"] == "rpu_russian_uncensored.dat"
            and v[male]["source"] == "rpu_russian.dat"
        )
        fm = row(ref(female))
        mm = row(ref(male))
        assert sorted(mm.keys() - fm.keys()) == list(entries)
        for i in entries:
            donor, num = (female, i + 10000) if i + 10000 in fm else (male, i)
            tag, body = row(ref(donor))[num]
            assert not tag
            assert i in row(ref(msg("enF", n)))
            add(
                n,
                "ruF",
                i,
                tag,
                body,
                {
                    "donor": donor,
                    "donor_sha256": sha(ref(donor)),
                    "donor_id": num,
                    "int_source": v[path]["source"],
                    "int_sha256": sha(win),
                    "offset": hex(pos),
                    "route": routes[node],
                    "operation": "message_str",
                    "range": [a, b or a],
                },
            )

    if profile.endswith("_HD"):
        ru("hczaius", "Node008", 0x2AB2, 1130, None, [1130])
        ru("ncwritee", "Node025", 0x6FB8, 390, 399, range(390, 400))
        ru("rcascgrd", "critter_p_proc", 0x758, 133, 142, [133])
        assert (
            match_int(
                ref(r"scripts\rcascgrd.int"),
                "timed_event_p_proc",
                lit(1114) + lit(133) + lit(142) + bytes.fromhex("80b48105"),
            )
            == "0x227e"
        )
        ru("vcrandal", "Node005", 0x2BB4, 110, 111, [111])

    def en(n, node, i, x, y, space=None, sexes=("enM", "enF")):
        path = "scripts\\" + n + ".int"
        win = ref(path)
        current = reaches(win)
        src = rpu.get(path, master.get(path))
        orig = payload(src)
        number = lit(sid[n])
        assert node in current and node in reaches(orig)
        offset = match_int(win, node, number + lit(i) + bytes.fromhex("811e"))
        op = number + number + lit(x) + bytes.fromhex("8105")
        join = b""
        if space is not None:
            names = 46 + 24 * len(procedures(orig))
            strings = names + 8 + int.from_bytes(orig[names : names + 4], "big")
            assert orig[strings - 4 : strings] == b"\xff" * 4
            ptr = strings + space
            assert orig[ptr - 2 : ptr + 2] == b"\x00\x02 \x00"
            join = orig[ptr : ptr + 1]
            op += struct.pack(">HIH", 0x9001, space, 0x8039)
        op += number + lit(y) + bytes.fromhex("81058039811e")
        original_offset = match_int(orig, node, op)
        enbase = msg("enM", n)
        if msg("enF", n) not in v:
            sexes = ("enM",)
        for l in sexes:
            target = msg(l, n)
            enrow = row(ref(target))
            ru = msg("ru" + l[2], n)
            if ru not in v:
                ru = msg("ruM", n)
            tag = row(ref(ru))[i][0]
            assert tag and tag == row(ref(msg("ruM", n)))[i][0]
            assert all(enrow[a][1] == row(ref(enbase))[a][1] for a in (x, y))
            text = enrow[x][1] + join + enrow[y][1]
            add(
                n,
                l,
                i,
                b"",
                text,
                {
                    "counterpart_tag": tag.decode(),
                    "donor": target,
                    "donor_ids": [x, y],
                    "literal_space_offset": space,
                    "tag_source": ru,
                    "tag_source_sha256": sha(ref(ru)),
                    "int_source": v[path]["source"],
                    "int_sha256": sha(win),
                    "offset": offset,
                    "route": current[node],
                    "operation": "gsay_reply",
                    "original_int": Path(src["archive"]).name,
                    "original_int_sha256": sha(orig),
                    "original_offset": original_offset,
                    "original_sequence": op.hex(),
                },
            )

    for j in range(3):
        en("hcsteve", "Node013", 7700 + j, 149 + j, 152, 368)
    en("ncftully", "Node017", 7702, 450, 452)
    en("ncftully", "Node017", 7703, 450, 451)
    en("ncftully", "Node047", 7708, 760, 761, None, ("enF",))
    en("ncstulit", "Node006", 7703, 240, 243)
    en("vcbarkus", "Node007", 7700, 132, 133, 402)
    for j in range(4):
        en("vcbarkus", "Node031", 7701 + j, 257 + j, 261)
    for j in range(2):
        en("vcgreg", "Node022", 7700 + j, 175 + j, 177, 400)
    for j in range(3):
        en("vcgreg", "Node025", 7702 + j, 187, 188 + j, 400)
    if profile.endswith("_HD"):
        for j in range(3):
            en("vcstark", "Node055", 7700 + j, 319 + j, 322, 422)
        en("vcstark", "Node056", 7703, 327, 328, 422)
        en("vcstark", "Node060", 7704, 345, 346, 422)
        for j in range(2):
            en("vcmainwk", "Node009", 7700 + j, 123 + j, 125, 402)
        en("vcmainwk", "Node031", 7702, 207, 208, 402)
        en("vcmainwk", "Node034", 7703, 224, 225, 402)
        en("vcmainwk", "Node035", 7704, 234, 235, 402)
        en("vcmainwk", "Node041", 7705, 344, 345, 402)
        en("vcmainwk", "Node041", 7706, 344, 346, 402)
    src = winner.read_bytes()
    assert sha(src) == pin
    dat = pack(src, table, changes)
    print(
        profile,
        fn,
        len(dat),
        sha(dat),
        "new keys",
        len(changes.keys() - table.keys()),
        "updated",
        len(changes.keys() & table.keys()),
        "untouched",
        len(table.keys() - changes.keys()),
        "rows",
        len(manifest),
    )
    dest = T / profile / "mods" / fn
    info = {
        k: {
            "before_sha256": sha(ref(k)),
            "after_sha256": sha(raw),
            "source": v[k]["source"],
            "added": [z["id"] for z in manifest if z["key"] == k],
        }
        for k, raw in changes.items()
    }
    if "--stage" in sys.argv:
        make(dest, dat)
        actual = au.read_dat2_directory(dest)
        assert set(actual) == set(table) | set(changes)
        for k, entry in actual.items():
            assert payload(entry) == (changes[k] if k in changes else payload(table[k]))
            if k not in changes:
                old = table[k]
                assert (
                    src[old["offset"] : old["offset"] + old["pack_size"]]
                    == dat[entry["offset"] : entry["offset"] + entry["pack_size"]]
                )
        merged = au.build_profile_vfs(base, overlay=T / profile)[0]
        assert set(merged) == set(v)
        assert all(
            merged[k]["source"] == fn
            and payload(merged[k]) == raw
            and raw.startswith(ref(k))
            for k, raw in changes.items()
        )
        assert all(
            not ("ecco" in k.lower() or "npc_variety" in k.lower()) for k in changes
        )
        assert sha(winner.read_bytes()) == pin
    return {
        "profile": profile,
        "dat": fn,
        "before_sha256": pin,
        "after_sha256": sha(dat),
        "size": len(dat),
        "old_entries": len(table),
        "new_entries": len(table.keys() | changes.keys()),
        "unchanged": len(table.keys() - changes.keys()),
        "files": info,
        "rows": manifest,
    }


both = [
    go(
        "Fallout2_HD",
        "turn07_hd_common_fixes.dat",
        "624b8e09215ad066fd6798c324c8acd7432dff751b92c099dec7e5b36b90ac02",
    ),
    go(
        "Fallout2_Gameplay",
        "turn07_gameplay_fixes.dat",
        "e1fb83081109bec26b55a4644bbe75f05026b7c2e62517e6b7fe0060a3944c78",
    ),
]
if "--stage" in sys.argv:
    make(
        T / "manifest.json",
        json.dumps(both, ensure_ascii=True, indent=2).encode() + b"\n",
    )
