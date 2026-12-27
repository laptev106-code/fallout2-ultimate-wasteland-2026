#!/usr/bin/env python3
"""Independent, read-only Turn07 DAT2 and local INT-slice acceptance tests.
This small interpreter models only opcodes actually present in the changed
fragments. It does NOT run the engine, instantiate NPCs or load any save.
"""

import hashlib
import json
import struct
import zlib
from pathlib import Path

assert __debug__
Q = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


raw = (Q / "turn07_quests.dat").read_bytes()
expected = json.loads((Q / "quest_verification.json").read_text("ascii"))


def decode(data, manifest=expected):
    size, total = struct.unpack_from("<II", data, len(data) - 8)
    assert len(data) == total and 0 < size < len(data) - 8
    start = len(data) - size - 8
    (n,) = struct.unpack_from("<I", data, start)
    cursor = start + 4
    op = 0
    out = {}
    for i in range(n):
        (ln,) = struct.unpack_from("<I", data, cursor)
        cursor += 4
        name = data[cursor : cursor + ln].decode("ascii")
        cursor += ln
        assert name not in out and name.lower() == name
        packed, len0, len1, off = struct.unpack_from("<BIII", data, cursor)
        cursor += 13
        assert packed == 1 and op == off and off + len1 <= start
        b = zlib.decompress(data[off : off + len1])
        op = off + len1
        assert len(b) == len0 and manifest["files"][name]["sha256"] == sha(b)
        out[name] = b
    assert (
        cursor == len(data) - 8
        and op == start
        and len(out) == manifest["candidate"]["count"]
    )
    return out


d = decode(raw)
assert sha(raw) == expected["candidate"]["sha256"]
for invalid in [
    raw[:-1],
    bytes([raw[0] ^ 0xFF]) + raw[1:],
    raw[:-8] + b"\0\0\0\0" + raw[-4:],
]:
    try:
        decode(invalid)
    except (AssertionError, zlib.error):
        pass
    else:
        raise AssertionError("bad DAT accepted")
print(
    "PASS independent DAT2 33/33; corrupt payload, truncation and tree footer rejected"
)


def u32(b, p):
    return struct.unpack_from(">I", b, p)[0]


def script(name):
    return d["scripts\\" + name + ".int"]


class Slice:
    def __init__(self, name, local_count):
        self.b = script(name)
        self.locals = [0] * local_count
        self.saved = {}
        self.now = 600000
        self.tile = 20122
        self.xp = 0
        self.obj = 1
        self.hours = 12
        self.soff = 46 + 24 * u32(self.b, 42)
        self.soff += u32(self.b, self.soff) + 8

    def run(self, p, end):
        st = []
        b = self.b
        while p < end:
            op = struct.unpack_from(">H", b, p)[0]
            p += 2
            if op in (0xC001, 0x9001):
                x = u32(b, p)
                p += 4
                if op == 0x9001:
                    x = b[self.soff + x :].split(b"\0")[0]
                    assert x == b"ncalgern"
                st.append(x)
            elif op == 0x80BC:
                st.append(self.obj)
            elif op == 0x80D4:
                assert st.pop()
                st.append(self.tile)
            elif op == 0x80EA:
                st.append(self.now)
            elif op == 0x80B4:
                hi, lo = st.pop(), st.pop()
                assert (lo, hi) == (12, 24) and lo <= self.hours <= hi
                st.append(self.hours)
            elif op == 0x80C1:
                st.append(self.locals[st.pop()])
            elif op == 0x80C2:
                value, index = st.pop(), st.pop()
                self.locals[index] = value
            elif op == 0x819E:
                st.append(self.saved.get(st.pop(), 0))
            elif op == 0x819D:
                value, key = st.pop(), st.pop()
                self.saved[key] = value
            elif op == 0x80A1:
                self.xp += st.pop()
            elif op in (0x8033, 0x8038, 0x8039, 0x803B):
                b1, a1 = st.pop(), st.pop()
                st.append(
                    {
                        0x8033: int(a1 == b1),
                        0x8038: int(a1 > b1),
                        0x8039: a1 + b1,
                        0x803B: a1 * b1,
                    }[op]
                )
            elif op == 0x802F:
                cond, target = st.pop(), st.pop()
                if not cond:
                    assert target >= p
                    p = target
            else:
                raise AssertionError(("unmodelled opcode", hex(p - 2), hex(op)))
        assert not st
        return p


# 1-slot old and 2-slot fresh local arrays: never read/write the old timer.
for slots in [1, 2]:
    for hours in range(12, 25):
        a = Slice("ncalgern", slots)
        a.locals[:] = [0x19, 0x7FFFFFFF][:slots]
        old = a.locals[:]
        assert a.run(0xB30, 0xB44) == 0xB5C
        a.hours = hours
        a.run(0x1DA0, 0x1DC2)
        assert a.saved == {b"ncalgern": 600000 + hours * 36000} and a.locals == old
        for delta in [-1, 0, 1]:
            # Read using the same persisted key across an independent simulated state.
            c = Slice("ncalgern", slots)
            c.saved = a.saved.copy()
            c.locals = old[:]
            c.now = 600000 + hours * 36000 + delta
            assert c.run(0xB30, 0xB44) == (0xB44 if delta < 0 else 0xB5C)
            assert c.locals == old
print(
    "PASS Algernon legacy/fresh local sizes x 13 cooldown values x 3 expiry boundaries"
)
e = Slice("eastereg", 32)
e.tile = 20121
assert e.run(0x16B4, 0x16E0) == 0x174A
e.tile = 20122
assert e.run(0x16B4, 0x16E0) == 0x16E0
e.run(0x2206, 0x2214)
assert e.locals[8] == sum(e.locals) == 1 and e.run(0x16B4, 0x16E0) == 0x1722
print("PASS Jotisz wrong tile / first talk / repeated talk")
for initial in [0, 1, 2]:
    for locks in [0, 1]:
        n = Slice("nibasdor", 6)
        n.locals = [1, 0, 1, initial, 32, locks]
        n.run(0xC5C, 0xC9E)
        assert n.locals[3] == (initial or 1)
        for attempt in range(4):
            n.run(0x1EE0, 0x1F0E)
            assert n.locals[3] == 2 and n.xp == (25 if initial != 2 else 0)
            prev = n.locals[:]
            n.run(0xC5C, 0xC9E)
            assert n.locals == prev
        assert n.locals[4:] == [32, locks]
print("PASS Nibasdor 3 init states x 2 lock flags x 4 trap award/re-entry cycles")
for p in (0x13A, 0x1AE, 0x224):
    n = Slice("animfrvr", 2)
    for obj in [0, 1]:
        n.obj = obj
        end = n.run(p + 2, p + 20)
        if obj == 0:
            assert end == p + 20 and n.b[end : end + 18] == bytes.fromhex(
                "c00100000000800d8019802a8029800c801c"
            )
        else:
            assert end == p + 38
print("PASS animfrvr 3 entry guards x null/non-null owner; no real scene simulated")

hd_meta = json.loads((Q / "quest_hd_verification.json").read_text("ascii"))
hd_blob = (Q / "turn07_hd_quests.dat").read_bytes()
assert (
    sha(hd_blob)
    == hd_meta["candidate"]["sha256"]
    == "76c3eee856eed09714e940ac8d3f86512a80a1b6b7c8633df2c7ea549565581d"
)
hd = decode(hd_blob, hd_meta)
assert len(hd) == 26
assert {k for k in hd if k.startswith("scripts\\")} == {
    r"scripts\animfrvr.int",
    r"scripts\eastereg.int",
    r"scripts\nibasdor.int",
}
for k in (
    r"scripts\animfrvr.int",
    r"scripts\eastereg.int",
    r"maps\epasl.map",
    r"art\heads\heads.lst",
):
    assert hd[k] == d[k]
for k in (r"text\english\dialog\vcdrtroy.msg", r"scripts\nibasdor.int"):
    assert hd[k] != d[k]
assert all("ecco" not in entry["donor"].lower() for entry in hd_meta["files"].values())
for initial in [0, 1, 2]:
    for locks in [0, 1]:
        n = Slice("nibasdor", 6)
        n.b = hd[r"scripts\nibasdor.int"]
        n.locals = [1, 0, 1, initial, 32, locks]
        n.run(0xCAE, 0xCF0)
        assert n.locals[3] == (initial or 1)
        for attempt in range(4):
            n.run(0x1F32, 0x1F60)
            assert n.locals[3] == 2 and n.xp == (25 if initial != 2 else 0)
            prev = n.locals[:]
            n.run(0xCAE, 0xCF0)
            assert n.locals == prev
        assert n.locals[4:] == [32, locks]
print(
    "PASS HD independent DAT2 26/26, no EcCo donors, own RPU Nibasdor 24 award/re-entry cycles"
)
