"""Read-only Turn 08 localized dialogue checks. Use -B, and --installed after guarded deployment."""

import argparse
import hashlib
import json
import re
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

P = Path("E:/FALLOUT Ult pjt")
L = Path("E:/Games/Fallout2_Ultimate")
T = P / "Agent_Bridge" / "Turn08" / "Dialogue" / "Neutral"
PRE = P / "Agent_Bridge" / "Turn07" / "Integration" / "Projection"
sys.path.insert(0, str(P / "tools"))
import engine_full_audit as au

if not __debug__:
    raise RuntimeError("Run without -O.")
DIALOGUE_MANIFEST_SHA = (
    "4c2b701c9298dc0a4e76571c41b214756a01cda61d8ca4a7468af8ea5f7b8b75"
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def get(info):
    if info.get("is_disk"):
        return Path(info["disk_path"]).read_bytes()
    return au.extract_dat2_file(info)


def read_rows(raw):
    parts = re.findall(rb"\{\s*(-?\d+)\s*\}\s*\{([^{}]*)\}\s*\{([^{}]*)\}", raw)
    assert raw.count(b"{") == raw.count(b"}") == 3 * len(parts)
    assert b"\0" not in raw
    return [(int(i), tag, text) for i, tag, text in parts]


def literal(i):
    return struct.pack(">HI", 0xC001, i)


def verify(entry, installed):
    profile = entry["profile"]
    base = L / profile
    fn = entry["dat"]
    new = (base if installed else T / profile) / "mods" / fn
    old = PRE / profile / "mods" / fn
    assert (
        sha((base / "ddraw.dll").read_bytes())
        == "6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22"
    )
    blob = new.read_bytes()
    original = old.read_bytes()
    assert len(blob) == entry["size"] and sha(blob) == entry["after_sha256"]
    assert sha(original) == entry["before_sha256"]
    previous = au.read_dat2_directory(old)
    actual = au.read_dat2_directory(new)
    overlay = None if installed else T / profile
    v, _, order, _ = au.build_profile_vfs(base, overlay=overlay)
    assert fn == order[-1]
    files = entry["files"]
    assert (previous.keys() | files.keys()) == actual.keys() and len(actual) == entry[
        "new_entries"
    ]
    assert len(previous.keys() - files.keys()) == entry["unchanged"]
    by_tag = {
        x["counterpart_tag"].lower() for x in entry["rows"] if x.get("counterpart_tag")
    }
    audio = {Path(k).stem for k in v if k.endswith((".acm", ".lip"))}
    for path in ["en_Voice.dat", "en_Cassidy_Voice.dat"]:
        index = au.read_dat2_directory(base / "mods" / path)
        assert not any(k.endswith((".int", ".msg")) for k in index)
        audio.update(Path(k).stem for k in index if k.endswith((".acm", ".lip")))
    assert not by_tag & audio, by_tag & audio
    registry = get(v[r"scripts\scripts.lst"]).decode("latin1").split("\n")
    ids = {
        x.split(".")[0].lower().strip(): j + 1
        for j, x in enumerate(registry)
        if ".int" in x.lower()
    }
    # A separate, compact parser checks names, lengths and zlib payloads.
    tree_len, total = struct.unpack_from("<II", blob, len(blob) - 8)
    pos = total - 8 - tree_len
    assert total == len(blob)
    count = struct.unpack_from("<I", blob, pos)[0]
    pos += 4
    seen = []
    assert count == len(actual)
    for _ in range(count):
        length = struct.unpack_from("<I", blob, pos)[0]
        pos += 4
        key = blob[pos : pos + length].decode("ascii").lower()
        pos += length
        flag, real, size, off = struct.unpack_from("<BIII", blob, pos)
        pos += 13
        seen.append(key)
        packed = blob[off : off + size]
        raw = zlib.decompress(packed) if flag else packed
        assert real == len(raw) and v[key]["source"] == fn and get(v[key]) == raw
        if key not in files:
            prior = previous[key]
            assert (
                packed
                == original[prior["offset"] : prior["offset"] + prior["pack_size"]]
            )
            assert get(prior) == raw
    assert pos == total - 8 and seen == sorted(actual)
    catalog = {fn: previous}

    def from_old(source, key):
        if source not in catalog:
            path = (base if source == "master.dat" else base / "mods") / source
            if path.is_dir():
                return au._child(path, key).read_bytes()
            catalog[source] = au.read_dat2_directory(path)
        return get(catalog[source][key])

    counters = Counter()
    for key, meta in files.items():
        before = from_old(meta["source"], key)
        after = get(v[key])
        assert (
            sha(before) == meta["before_sha256"] and sha(after) == meta["after_sha256"]
        )
        assert after.startswith(before)
        after.decode("cp1251" if "\\russian\\" in key else "latin1")
        old_rows = read_rows(before)
        final = read_rows(after)
        assert final[: len(old_rows)] == old_rows
        additions = final[len(old_rows) :]
        assert [i for i, t, b in additions] == meta["added"]
        assert not set(meta["added"]) & {i for i, t, b in old_rows}
        assert len(set(meta["added"])) == len(meta["added"])
        assert all(not t and b for _, t, b in additions)
        name = Path(key).stem
        sid = ids[name]
        script = get(v["scripts\\" + name + ".int"])
        bank = {a: (t, b) for a, t, b in old_rows}
        planned = [r for r in entry["rows"] if r["key"] == key]
        assert len(planned) == len(additions)
        for (i, t, body), r in zip(additions, planned, strict=True):
            assert r["id"] == i and sha(body) == r["text_sha256"] and r["tag"] == ""
            assert sha(script) == r["int_sha256"] and r["route"]
            at = int(r["offset"], 16)
            if r["operation"] == "gsay_reply":
                assert script.startswith(
                    literal(sid) + literal(i) + bytes.fromhex("811e"), at
                )
                donor = from_old(r["original_int"], "scripts\\" + name + ".int")
                assert sha(donor) == r["original_int_sha256"]
                assert donor.startswith(
                    bytes.fromhex(r["original_sequence"]), int(r["original_offset"], 16)
                )
                ru = get(v[r["tag_source"]])
                assert sha(ru) == r["tag_source_sha256"]
                assert any(
                    j == i and tag.decode() == r["counterpart_tag"]
                    for j, tag, _ in read_rows(ru)
                )
                x, y = r["donor_ids"]
                assert (
                    body
                    == bank[x][1]
                    + (b" " if r["literal_space_offset"] is not None else b"")
                    + bank[y][1]
                )
                counters["EN"] += 1
            else:
                lo, hi = r["range"]
                assert lo <= i <= hi
                arg = literal(lo) + (
                    literal(hi) + bytes.fromhex("80b4") if hi != lo else b""
                )
                assert script.startswith(literal(sid) + arg + bytes.fromhex("8105"), at)
                src = before if r["donor"] == key else get(v[r["donor"]])
                assert sha(src) == r["donor_sha256"]
                assert (r["donor_id"], t, body) in read_rows(src)
                counters["RU-F"] += 1
    assert sum(counters.values()) == len(entry["rows"])
    assert sha(new.read_bytes()) == entry["after_sha256"]
    print(
        profile,
        "INSTALLED" if installed else "PROJECTED",
        len(actual),
        "VFS entries",
        len(files),
        "updated MSG",
        dict(counters),
        "rows",
        len(by_tag),
        "RU counterpart tags without EN asset; appended tags blank",
        sha(blob),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--installed", action="store_true")
    args = parser.parse_args()
    raw = (T / "manifest.json").read_bytes()
    assert sha(raw) == DIALOGUE_MANIFEST_SHA
    entries = json.loads(raw)
    assert {e["profile"] for e in entries} == {
        "Fallout2_HD",
        "Fallout2_Gameplay",
    } and len(entries) == 2
    for entry in entries:
        verify(entry, args.installed)
    print("BOTH PASS: no game or personal save loaded; no live scene verification.")


if __name__ == "__main__":
    main()
