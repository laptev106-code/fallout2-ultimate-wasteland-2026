"""Medicine V2: read-only preflight, fingerprinted QA install/rollback. Never launches Fallout."""
import argparse
import configparser
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess
import sys
import zlib

QA = Path(r"E:\Games\Fallout2_QA_Recheck_20261215\Fallout2_Gameplay")
NAMES = ("qa_ecCo_apcost_fix.dat", "qa_medicine_nagor_revive.dat", "companion_revive.ini")
AP, MED, INI = NAMES
OLD = {
    AP: "bf632faa0d07ff436a7b29a9f678e3fa33d753c1a36034049b8a3ac571e9ef3a",
    MED: "e971e36d08a4106d0bd69b3016c851170ee3923a1cecc9b033be364c0918a0af",
    INI: "fb0e9f470c9fb0d1867072e9bc36e829720b4be70d3989e2b845a8d493de8011",
}
PRESERVE = ("acdog", "acnagor", "argarden", "gl_pbs_barter", "kctorr")
REPLACE = ("gl_companion_revive", "gl_pbs_healing_skills", "gl_survival_rest",
           "kcardin", "kcsajag", "rclou")
LANG = ("english", "russian")
ACTIVE = {
    "gl_pbs_apcost": AP, "gl_pbs_steal": "qa_dyn_blk.dat",
    "gl_companion_revive": MED, "gl_pbs_healing_skills": MED,
    "gl_survival_rest": MED, "gl_pbs_barter": MED,
    "kcardin": MED, "kcsajag": MED, "kctorr": MED, "rclou": MED,
    "acnagor": MED, "argarden": MED, "acdog": MED,
}
FORBIDDEN = r"scripts\gl_itemapcost.int"
BASENAMES = {f"scripts\\{stem}.int": dat for stem, dat in ACTIVE.items()}
BASENAMES.update({fr"text\{lang}\{area}\acnagor.msg": MED
                  for lang in LANG for area in ("dialog", "dialog_female")})
BASENAMES.update({fr"text\{lang}\game\survival_rest.msg": MED for lang in LANG})
TOUCHED = tuple(f"scripts\\{stem}.int" for stem in REPLACE) + tuple(
    fr"text\{lang}\game\survival_rest.msg" for lang in LANG)
REQUIRED_PROTECT = {100, 101, 102, 103, 111, 120, 121, 123, 124, 125}
REQUIRED_NEW = set(range(126, 139))
CFG_EXPECT = {
    "Enabled": 1, "BaseTurns": 3, "EnDivisor": 2, "OverkillCap": 50,
    "OverkillMaxHpPct": 50, "LightKoDepth": 15, "DocReviveMinEff": 25,
    "ElemFatalMinDepth": 25, "ElemFatalMaxHpPct": 25, "BaseHealPct": 15,
    "PostCombatBaseSec": 45, "PostCombatPerEnSec": 5,
    "RepeatStimApPenalty": 2, "CombatFirstAidAp": 2,
}

def req(ok, why):
    if not ok:
        raise RuntimeError(why)

def assert_no_game():
    cmd = ("$ErrorActionPreference='Stop'; "
           "$p=@(Get-Process | Where-Object {$_.ProcessName -like 'fallout2*'}); "
           "if($p.Count){$p | Select-Object Id,ProcessName | ConvertTo-Json -Compress}")
    cp = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", cmd],
                        capture_output=True, text=True, timeout=15)
    req(cp.returncode == 0, "Could not inspect Fallout processes: " + cp.stderr.strip())
    req(not cp.stdout.strip(), "Fallout process active; no replacement allowed: " + cp.stdout.strip())

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fingerprint(o):
    return digest(json.dumps(o, sort_keys=True, separators=(",", ":")).encode("ascii"))

def check_path(p, *, expected=None, file=False, unique=False):
    p = Path(os.path.abspath(p))
    if expected is not None:
        req(p == expected, "Wrong scope or QA path: " + str(p))
    req(p.exists(), "Missing " + str(p))
    for x in (p, *p.parents):
        st = x.lstat()
        req(not x.is_symlink() and not x.is_junction() and
            not (st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT),
            "Unexpected path redirection: " + str(x))
    if file:
        req(p.is_file(), "Not a regular file: " + str(p))
    if unique:
        req(p.stat().st_nlink == 1, "Shared writable file: " + str(p))
    return p

def sha_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def strict_name(raw):
    name = raw.decode("ascii")
    paths = name.replace("/", "\\").split("\\")
    req(all(x and x not in (".", "..") and ":" not in x and x.rstrip(" .") == x
            and all(ord(c) >= 32 for c in x) for x in paths), "Unsafe DAT member: " + repr(name))
    return "\\".join(paths).lower()

def read_dir(f, *, strict):
    length = f.seek(0, os.SEEK_END)
    req(12 <= length <= 2**32 - 1, "Bad DAT size: " + str(f.name))
    f.seek(-8, os.SEEK_END)
    dir_bytes, full = struct.unpack("<II", f.read(8))
    req(full == length and 4 <= dir_bytes <= min(16 * 1024 * 1024, full - 8),
        "Bad DAT footer: " + str(f.name))
    dpos = full - 8 - dir_bytes
    f.seek(dpos)
    d = f.read(dir_bytes)
    count = struct.unpack_from("<I", d)[0]
    req(0 < count <= (len(d) - 4) // 18, "Bad DAT entry count: " + str(f.name))
    out, names, intervals = {}, [], []
    pos = 4
    for _ in range(count):
        req(pos + 4 <= len(d), "DAT entry length bounds: " + str(f.name))
        n = struct.unpack_from("<I", d, pos)[0]; pos += 4
        req(0 < n <= 1000 and pos + n + 13 <= len(d), "DAT member bounds: " + str(f.name))
        rb = d[pos:pos+n]
        name = strict_name(rb) if strict else rb.decode("latin1").replace("/", "\\").lower()
        pos += n
        z, raw_size, size, offset = struct.unpack_from("<BIII", d, pos); pos += 13
        req(z in (0, 1) and (z or raw_size == size) and offset + size <= dpos,
            "DAT data bounds: " + str(f.name) + "/" + name)
        if strict:
            req(name not in out and 0 < raw_size <= 2 * 1024 * 1024,
                "Duplicate/oversized/empty member " + name)
        out[name] = z, raw_size, size, offset
        names.append(name)
        if size:
            intervals.append((offset, offset + size))
    req(pos == len(d), "Unexpected DAT directory tail: " + str(f.name))
    if strict:
        req(names == sorted(names), "DAT members not sorted in engine order: " + str(f.name))
        prev = 0
        for start, end in sorted(intervals):
            req(start == prev, "DAT entries overlap or have gaps: " + str(f.name))
            prev = end
        req(prev == dpos, "DAT payload directory gap: " + str(f.name))
    return out

def dat_members(path):
    req(path.stat().st_size <= 8 * 1024 * 1024, "Unexpected candidate file size: " + str(path))
    with path.open("rb") as f:
        out = {}
        for name, (z, u, s, o) in read_dir(f, strict=True).items():
            f.seek(o)
            raw = f.read(s)
            if z:
                dz = zlib.decompressobj()
                raw = dz.decompress(raw, u + 1)
                req(dz.eof and not dz.unused_data and not dz.unconsumed_tail,
                    "DAT compression truncation/trailing bytes: " + name)
            req(len(raw) == u, "DAT inflated size mismatch: " + name)
            out[name] = raw
        return out

def validate_message(old, new, lang, path):
    enc = {"russian": "cp1251", "english": "ascii"}[lang]
    rx = re.compile(r"(?m)^\{(\d+)\}\{[^{}\r\n]*\}\{([^{}]*)\}\s*$")
    def parse(b):
        text = b.decode(enc)
        rows = rx.findall(text)
        ids = [int(n) for n, _ in rows]
        req(len(rows) == len(re.findall(r"(?m)^\{\d+\}", text)) and len(ids) == len(set(ids)),
            "Malformed or duplicate messages: " + path)
        return {int(n): x for n, x in rows}
    a, b = parse(old), parse(new)
    req(set(a) | REQUIRED_NEW == set(b), "Message compatibility IDs changed: " + path)
    req(REQUIRED_PROTECT <= set(a) and all(a[n] == b[n] for n in a if n not in (110, 122)),
        "Existing unapproved message changed: " + path)
    req(b[110] != a[110] and b[122] != a[122], "Outdated cap or revive message: " + path)
    for n in REQUIRED_NEW:
        req(bool(b[n].strip()), "Empty message ID " + str(n) + " " + path)

def read_ini(path):
    ini = configparser.ConfigParser(interpolation=None, strict=True)
    ini.optionxform = str
    ini.read_string(path.read_bytes().decode("cp1251"))
    by_name = {}
    by_section = {}
    for sec in ini.sections():
        for k, v in ini.items(sec):
            req(k not in by_name, "Duplicate INI key across sections: " + k)
            by_name[k] = int(v)
            by_section[k] = sec
    req(by_name == CFG_EXPECT, "Unexpected Medical V2 config keys/values: " + repr(by_name))
    req(by_section["CombatFirstAidAp"] == by_section["RepeatStimApPenalty"] == "Combat",
        "AP keys must be under [Combat]")
    return by_section

def verify_artifacts(cases, originals):
    paths = {name: check_path(cases / name, file=True, unique=True) for name in NAMES}
    src = {name: check_path(originals / name, file=True, unique=True) for name in NAMES}
    req(all(sha_file(p) == OLD[name] for name, p in src.items()), "QA baseline hash mismatch")
    med0, med = dat_members(src[MED]), dat_members(paths[MED])
    apply = dat_members(paths[AP])
    req(set(apply) == {r"scripts\gl_pbs_apcost.int"}, "Single owner AP DAT must contain one member")
    req(apply[r"scripts\gl_pbs_apcost.int"] != dat_members(src[AP])[r"scripts\gl_pbs_apcost.int"],
        "Candidate AP owner has not changed")
    req(len(med0) == 17 and set(med) == set(med0), "Medicine DAT member set drift")
    req(set(TOUCHED) == {n for n in med0 if med0[n] != med[n]},
        "Medicine DAT includes unexpected modifications or missing changes: "
        + repr(sorted(n for n in med0 if med0[n] != med[n])))
    for lang in LANG:
        p = fr"text\{lang}\game\survival_rest.msg"
        validate_message(med0[p], med[p], lang, p)
    for name in ("acnagor", "argarden"):
        blob = med[fr"scripts\{name}.int"]
        req(bytes.fromhex("c001000000448278") in blob and
            bytes.fromhex("c001000000648278") not in blob, "Invalid FIX-169 damage field: " + name)
    sections = read_ini(paths[INI])
    return {
        "files": {n: {"before": OLD[n], "after": sha_file(paths[n]), "size": paths[n].stat().st_size}
                  for n in NAMES},
        "members": {AP: {n: digest(data) for n, data in sorted(apply.items())},
                    MED: {n: digest(data) for n, data in sorted(med.items())}},
        "ini_sections": sections,
    }

def verify_vfs(overrides=None):
    roots = QA / "mods"
    order_file = check_path(roots / "mods_order.txt", file=True)
    order = [s.strip() for s in order_file.read_text("utf-8-sig").splitlines()
             if s.strip() and not s.lstrip().startswith(";")]
    req(len(order) == len({n.lower() for n in order}) and order[-1].lower() == MED.lower(),
        "QA mods_order mismatch")
    interested = set(BASENAMES) | {FORBIDDEN}
    hits = {k: [] for k in interested}
    lookup = {k.lower(): v for k, v in (overrides or {}).items()}
    for n in order:
        req(n not in (".", "..") and Path(n).name == n and ":" not in n,
            "Outside profile mod reference: " + n)
        p = lookup.get(n.lower(), roots / n)
        if p.is_file():
            with p.open("rb") as f:
                rels = interested.intersection(read_dir(f, strict=n.lower() in {MED.lower(), AP.lower()}))
        elif p.is_dir():
            rels = {rel for rel in interested if (p / rel).is_file()}
        else:
            raise RuntimeError("Active mod is missing: " + str(p))
        for rel in rels:
            hits[rel].append(n.lower())
    for local in (QA / "DATA", roots):
        for rel in interested:
            req(not (local / rel).is_file(), "Unexpected loose override: " + str(local / rel))
    req(not hits[FORBIDDEN], "Unexpected active old AP owner: " + repr(hits[FORBIDDEN]))
    for rel, dat in BASENAMES.items():
        req(hits[rel] and hits[rel][-1] == dat.lower(),
            "Wrong VFS winner " + rel + " " + repr(hits[rel]))
    return {n: hits[n] for n in sorted(hits)}

def snap():
    files = ["fallout2.exe", "ddraw.dll", "ddraw.ini", "fallout2.cfg", "f2_res.ini",
             "mods/mods_order.txt", "mods/qa_dyn_blk.dat", "mods/survival_rest.ini",
             # Source owners for Map VFS topology and authored no-charge fixtures.
             "mods/rpu.dat", "mods/rpu_y_ecco.dat", "mods/foxx_rebuild_tribute.dat",
             "mods/ecco_top_compat.dat", "master.dat",
             "mods/talking_heads_that_rpu_map_update_patch.dat",
             "ecco_config/combat.ini", "ecco_config/misc.ini"]
    return {n: sha_file(check_path(QA / n, file=True)) for n in files}

def make_plan(cases):
    assert_no_game()
    _ = check_path(QA, expected=QA)
    _ = check_path(cases)
    result = verify_artifacts(cases, QA / "mods")
    result.update({"scope": str(QA), "protected": snap(),
                   "vfs": verify_vfs({n: cases / n for n in (AP, MED)})})
    return result

def write_json(path, obj):
    with path.open("x", encoding="ascii") as f:
        json.dump(obj, f, indent=2, ensure_ascii=True, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())

def make_copy(src, dst, expected):
    req(sha_file(src) == expected, "Input changed: " + str(src))
    with src.open("rb") as inf, dst.open("xb") as outf:
        shutil.copyfileobj(inf, outf)
        outf.flush()
        os.fsync(outf.fileno())
    req(sha_file(dst) == expected, "Stored copy hash drift: " + str(dst))

def install(cases, approved):
    plan = make_plan(cases)
    req(fingerprint(plan) == approved, "Plan differs from reviewed fingerprint, abort")
    root = check_path(QA.parent / "Backups")
    backup = root / ("MedicineV2_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    original = backup / "originals"
    pending = backup / "pending"
    # No broad copies; preserve exactly the three pinned baseline targets.
    assert_no_game()
    for directory in (backup, original, pending):
        directory.mkdir(exist_ok=False)
    print("BACKUP", backup, flush=True)
    for n in NAMES:
        f = plan["files"][n]
        make_copy(QA / "mods" / n, original / n, f["before"])
        make_copy(cases / n, pending / n, f["after"])
    write_json(backup / "plan.json", plan)
    print("PLAN", approved, flush=True)
    try:
        req(snap() == plan["protected"], "Protected QA file drift before install")
        for n in NAMES:
            assert_no_game()
            target = check_path(QA / "mods" / n, file=True, unique=True)
            f = plan["files"][n]
            req(sha_file(target) == f["before"] and sha_file(pending / n) == f["after"],
                "Changed input detected immediately before swap: " + n)
            os.replace(pending / n, target)
        assert_no_game()
        req(snap() == plan["protected"], "Protected QA file drift during install")
        req(all(sha_file(QA / "mods" / n) == plan["files"][n]["after"] for n in NAMES),
            "Post-install SHA mismatch")
        req(verify_vfs() == plan["vfs"], "Post-install VFS mismatch")
    except BaseException as exc:
        print("[FAIL] No pressure to launch a partial deployment. Pinned rollback: "
              f"rollback --backup {backup.name} --expect {approved}", file=sys.stderr)
        # Do NOT surprise the user with a further mutation if Fallout has just started.
        raise
    write_json(backup / "installed.json", {"plan": approved, "result": "verified"})
    print("[PASS] QA files installed; no game launched.")

def rollback(name, approved):
    req(re.fullmatch(r"MedicineV2_\d{8}T\d{12}Z", name), "Bad backup identifier")
    assert_no_game()
    root = check_path(QA.parent / "Backups" / name)
    plan = json.loads(check_path(root / "plan.json", file=True, unique=True).read_text("ascii"))
    req(fingerprint(plan) == approved and plan["scope"] == str(QA) and set(plan["files"]) == set(NAMES),
        "Backup does not match the reviewed QA plan")
    req(snap() == plan["protected"], "Protected QA file drift; investigate before rollback")
    targets = {n: check_path(QA / "mods" / n, file=True, unique=True) for n in NAMES}
    for n in NAMES:
        f = plan["files"][n]
        req(f["before"] == OLD[n] and sha_file(check_path(root / "originals" / n, file=True, unique=True)) == OLD[n],
            "Pinned rollback bytes unavailable: " + n)
        req(sha_file(targets[n]) in (f["after"], f["before"]), "Unrelated file now present: " + n)
    for n in reversed(NAMES):
        f = plan["files"][n]
        if sha_file(targets[n]) == f["before"]:
            continue
        assert_no_game()
        p = root / ("rollback_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "_" + n)
        make_copy(root / "originals" / n, p, OLD[n])
        assert_no_game()
        req(sha_file(targets[n]) == f["after"], "File changed while preparing rollback: " + n)
        os.replace(p, targets[n])
    req(all(sha_file(p) == OLD[n] for n, p in targets.items()), "Rollback hash mismatch")
    print("[PASS] Exact QA baseline restored; no game launched.")

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sp = cli.add_subparsers(dest="mode", required=True)
    sp.add_parser("baseline")
    for action in ("verify", "apply"):
        p = sp.add_parser(action)
        p.add_argument("--candidates", type=Path, required=True)
        if action == "apply":
            p.add_argument("--expect", required=True)
    p = sp.add_parser("rollback")
    p.add_argument("--backup", required=True)
    p.add_argument("--expect", required=True)
    a = cli.parse_args()
    if a.mode == "baseline":
        assert_no_game()
        list_ = {n: sha_file(check_path(QA / "mods" / n, file=True, unique=True)) for n in NAMES}
        req(list_ == OLD, "Installed SHA differs from pinned QA base")
        out = {"files": list_, "members": {n: len(dat_members(QA / "mods" / n)) for n in (AP, MED)},
               "vfs": verify_vfs(), "protected": snap()}
        print(json.dumps(out, indent=2, ensure_ascii=True, sort_keys=True))
    elif a.mode == "verify":
        result = make_plan(a.candidates)
        print(json.dumps(result, indent=2, ensure_ascii=True, sort_keys=True))
        print("PLAN", fingerprint(result))
    elif a.mode == "apply":
        install(a.candidates, a.expect)
    else:
        rollback(a.backup, a.expect)

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, struct.error, zlib.error, subprocess.SubprocessError) as exc:
        sys.exit("[FAIL] " + str(exc))
