"""FIX-198-NIGHT candidate transaction. Dry-run default; no game, signing or publishing.
Apply only after independently approved candidate + overlay audits. All paths fixed.
"""
from pathlib import Path
import argparse, csv, hashlib, io, json, os, re, struct, subprocess, sys, tempfile, zlib

ROOT = Path(r"E:\FALLOUT Ult pjt")
GAME = Path(r"E:\Games\Fallout2_Ultimate")
HERE = ROOT / "Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot"
CAND = HERE / "candidate"
BACKUP = ROOT / "Backups/pre_FIX198_NIGHT_20261228"
DATREL = "Fallout2_Gameplay/mods/combat_ballistics.dat"
INIREL = "Fallout2_Gameplay/mods/combat_ballistics.ini"
SOURCE = "standalone_mods/combat_ballistics/scripts/gl_combat_ballistics."
R2 = {
    "ssl": "b67eddb7f74d29f39926fac650c1396be95b40e8410851f43f3edc316545fb6d",
    "int": "30796598528f80b02f23209c2f9374d33862b45db169c3afca59a46cdd3f0654",
    "dat": "9a226f3fbd790f9d1dd920598ad1fc8372da92fe9940bc279564636b507ef416",
    "ini": "4b9a016f39cfa7370a270e0f38dd41453fa81f32419af227f7f211e35548aec0",
    "checksums": "4cd1783dc15d0c4021863c79b3419f8a35318137c5cc358f8f524b81aaa68016"
}
R1_DAT = "9ebc7075e1b70b40c9c3e89f30687428b0e6b58793ea299522182cbe82d1c71f"
PREHASH = {
    "NEXT_PATCH.md": "cd51536e2809109f19f39dd2ea19f934ba0852887f2b15eaab27ff816bc86716",
    "Fallout.md": "15b8078bcab5bfd47629907e8b75cf77e9a03936317bf86c1c8f1b217f75439f",
    "PATCHES_REGISTRY.md": "30e9be7331b6a67e2dc3e16c1c1dfc5af3fc9b602907706ae09a544cca26d3d3",
    "MASTER_CHANGELOG.md": "a4a9c82578578fd7bd0ec148299c213b8d877413cc7695962c2d7c1132ad2fa8",
    "Docs/PATCH_INPUTS.json": "a247370522765475047d6c8b2194b9ef8195f37b186401898f5b17789db2f9f2",
}
BOARD_OLD = b"| FIX-198-NIGHT | IMPLEMENTING | GPT-Dots | Symmetric native light penalty; candidate only, R2 daylight invariants, no release/no launch. |"
MEMBER = "scripts\\gl_combat_ballistics.int"

def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def ordinary(p):
    require(p.is_file() and p.resolve(strict=True) == p, f"Missing or redirected file: {p}")
    return p.read_bytes()

def unique(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, f"Duplicate JSON key: {k}")
        out[k] = v
    return out

def load(b):
    return json.loads(b, object_pairs_hook=unique)

def dump(j):
    return (json.dumps(j, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

def no_game():
    cp = subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",
                         "(Get-Process -ErrorAction Stop).ProcessName | ConvertTo-Json -Compress"],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=False)
    require(cp.returncode == 0, "Process gate unavailable")
    names = load(cp.stdout.decode("oem", errors="replace"))
    require(isinstance(names,list) and len(names)>4 and all(isinstance(n,str) for n in names),
            "Process gate returned no valid process list")
    active = [n for n in names if re.fullmatch(r"(?:fallout2.*|fallout2-ce|dustlight|setup_uwe.*|setup_fallout2.*)", n.lower())]
    require(not active, f"Close active Fallout processes before continue: {active}")

def dat(b):
    require(len(b) >= 12, "Invalid DAT")
    size, total = struct.unpack_from("<II", b, len(b)-8)
    start = len(b)-8-size
    require(total == len(b) and start >= 0 and size >= 4, "Invalid DAT footer")
    p = start
    count, = struct.unpack_from("<I", b, p); p += 4
    out = {}
    spans = []
    for _ in range(count):
        require(p+4 <= len(b)-8, "Short DAT directory")
        n, = struct.unpack_from("<I", b, p); p += 4
        require(n > 0 and p+n+13 <= len(b)-8, "Invalid DAT record")
        name = b[p:p+n].decode("ascii"); p += n
        flag, us, ps, offset = struct.unpack_from("<BIII", b, p); p += 13
        key = name.casefold()
        require(flag in (0, 1) and key not in out and offset+ps <= start, f"Invalid DAT entry {name}")
        packed = b[offset:offset+ps]
        raw = zlib.decompress(packed) if flag else packed
        require(len(raw) == us, f"DAT member size mismatch: {name}")
        out[key] = (name, flag, packed, raw)
        spans.append((offset, offset+ps))
    require(p==len(b)-8 and len(out)==count, "Unexpected DAT directory bytes")
    spans.sort()
    require(spans and spans[0][0]==0 and spans[-1][1]==start and all(a[1]==c[0] for a,c in zip(spans,spans[1:])),
            "DAT payload overlap or gap")
    return out

def prepare(manifest_sha=None):
    require(Path(__file__).resolve().parent == HERE, "Script relocated")
    require(ROOT.resolve()==ROOT and GAME.resolve()==GAME and HERE.resolve()==HERE and CAND.resolve()==CAND, "Redirected root")
    mb = ordinary(HERE / "candidate_pins.json")
    if manifest_sha:
        require(sha(mb)==manifest_sha, "Candidate manifest does not equal independent approval SHA")
    pins=load(mb)
    candidates={}
    for k, name in {"ssl":"gl_combat_ballistics.ssl","int":"gl_combat_ballistics.int",
                    "dat":"combat_ballistics.dat","ini":"combat_ballistics.ini"}.items():
        candidates[k]=ordinary(CAND / name)
        require(re.fullmatch(r"[a-f0-9]{64}", pins.get(k,"")) is not None, f"Missing/invalid candidate pin {k}")
        require(sha(candidates[k])==pins[k] and pins[k]!=R2[k], f"Candidate hash mismatch or unchanged {k}")
    no_game()
    before = {}
    after = {}
    def old(path, expected):
        b=ordinary(path)
        require(sha(b)==expected, f"PREHASH FAILED: {path} (got {sha(b)})")
        before[path]=b
        return b
    def add(path, expected, new):
        old(path, expected)
        after[path]=new
    for ext in ("ssl","int"):
        add(ROOT/(SOURCE+ext), R2[ext], candidates[ext])
    for rel in ("standalone_mods/combat_ballistics/dist/combat_ballistics.dat","mods/combat_ballistics.dat"):
        add(ROOT/rel, R1_DAT, candidates["dat"])
    live=old(GAME/DATREL,R2["dat"])
    olddat,newdat=dat(live),dat(candidates["dat"])
    require(len(olddat)==17 and list(olddat)==list(newdat), "DAT member inventory/order changed")
    require(sha(olddat[MEMBER][3])==R2["int"] and newdat[MEMBER][3]==candidates["int"], "DAT INT not pinned")
    for key in olddat:
        if key!=MEMBER:
            require(olddat[key]==newdat[key], f"Unrelated DAT member changed: {key}")
    after[GAME/DATREL]=candidates["dat"]
    for p in (ROOT/"mods/combat_ballistics.ini", ROOT/"standalone_mods/combat_ballistics/combat_ballistics.ini",
              ROOT/"installer/release_defaults"/INIREL, GAME/INIREL):
        initial=old(p,R2["ini"])
        require(candidates["ini"].startswith(initial), "INI must retain exact previous bytes")
        suffix=candidates["ini"][len(initial):]
        sections=re.findall(rb"^\[([^\]\r\n]+)\][ \t]*\r?$", suffix, re.M)
        require(len(sections)==1 and b"night" in sections[0].lower(), "Expected one new night-specific INI section")
        after[p]=candidates["ini"]
    checkbytes=old(ROOT/"launcher_nextgen/checksums.json",R2["checksums"])
    require(old(GAME/"checksums.json",R2["checksums"])==checkbytes,"Installed checksum manifest mismatch")
    checks=load(checkbytes)
    require(dump(checks)==checkbytes,"Checksum formatting differs")
    for rel,k in ((DATREL,"dat"),(INIREL,"ini")):
        require(checks[rel]["sha256"]==R2[k] and checks[rel]["size"]==len(before[GAME/rel]),
                "Unexpected live checksum pin")
        checks[rel]["sha256"]=pins[k]
        checks[rel]["size"]=len(candidates[k])
    newchecks=dump(checks)
    after[ROOT/"launcher_nextgen/checksums.json"]=newchecks
    after[GAME/"checksums.json"]=newchecks

    for rel,digest in PREHASH.items():
        old(ROOT/rel,digest)
    board=before[ROOT/"NEXT_PATCH.md"]
    require(board.count(BOARD_OLD)==1 and b"RELEASE_HOLD: YES\n" in board and b"RELEASE_OWNER: UNASSIGNED\n" in board
            and b"PATCH_STATUS: OPEN\n" in board and b"TARGET_VERSION: 1.1.3\n" in board,"Patch board ownership/HOLD changed")
    row=b"| FIX-198-NIGHT | TESTING | GPT-Dots | Gameplay DAT "+pins["dat"][:12].encode()+b"; static checks only, independent review and playtest pending. |"
    newboard=board.replace(BOARD_OLD,row,1)
    anchor=b"## 2. "
    require(newboard.count(anchor)==1,"Board section anchor not unique")
    note=(f"**FIX-198-NIGHT**: [candidate and audit](Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/). "
          f"R2 is the historical baseline (DAT {R2['dat'][:12]}); current Gameplay DAT {pins['dat'][:12]}, "
          f"INT {pins['int'][:12]}, INI {pins['ini'][:12]}, checksums {sha(newchecks)[:12]}. "
          "Stage/ZIP/EXE remain stale. TESTING only; independent review and in-game verification pending.\n\n").encode()
    after[ROOT/"NEXT_PATCH.md"]=newboard.replace(anchor,note+anchor,1)
    entry=(f"2026-12-28 | [GPT-Dots] | FIX-198-NIGHT [TESTING] | Gameplay only. "
           f"R2 historical DAT {R2['dat'][:12]} -> {pins['dat'][:12]}, INT {pins['int'][:12]}, "
           f"INI {pins['ini'][:12]}, external checksums {sha(newchecks)[:12]}. "
           "Symmetric native light penalty candidate integrated; 16 unchanged DAT entries preserved. "
           "Static audit gate, independent review and playtest pending; game was not started, no publication. "
           "Evidence: Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/. "
           "Rollback: Backups/pre_FIX198_NIGHT_20261228/.").encode()
    f=before[ROOT/"Fallout.md"]
    marker=b"Live Sync Log):"
    require(f.count(marker)==1 and f.index(marker)<8000,"Live Sync Log heading not found")
    at=f.index(b"\n",f.index(marker))+1
    # Preserve the surrounding mixed newline style exactly; insert a single new line.
    after[ROOT/"Fallout.md"]=f[:at]+b"- "+entry+b"\n"+f[at:]
    for rel in ("PATCHES_REGISTRY.md","MASTER_CHANGELOG.md"):
        b=before[ROOT/rel]
        require(b"FIX-198-NIGHT" not in b, f"Duplicate history entry in {rel}")
        after[ROOT/rel]=b+(b"\n" if b.endswith(b"\n") else b"\n\n")+b"### "+entry+b"\n"
    pinbytes=before[ROOT/"Docs/PATCH_INPUTS.json"]
    patch=load(pinbytes)
    require(dump(patch)==pinbytes and patch["version"]=="1.1.3","Unexpected patch inventory encoding/version")
    inputs=patch["inputs"]
    for rel,k in ((DATREL,"dat"),(INIREL,"ini")):
        require(inputs[rel]==["FIX-198-R2",R2[k]],f"Unexpected owner or historical pin {rel}")
        inputs[rel]=["FIX-198-NIGHT",pins[k]]
    require(inputs["checksums.json"]==["DELIVERY",R2["checksums"]],"Unexpected DELIVERY checksum pin")
    inputs["checksums.json"]=["DELIVERY",sha(newchecks)]
    # The earlier MASTER_CHANGELOG pin is stale; this append is ours, keep common DELIVERY owner.
    require(inputs["MASTER_CHANGELOG.md"]==["DELIVERY","f3aeddfdc17d9774116904d7eff63b408449ca25775ef7ebf92a735b4ad6ac46"],
            "Unexpected common changelog owner or pin")
    inputs["MASTER_CHANGELOG.md"]=["DELIVERY",sha(after[ROOT/"MASTER_CHANGELOG.md"])]
    after[ROOT/"Docs/PATCH_INPUTS.json"]=dump(patch)
    require(before.keys()==after.keys() and len(before)==16,"Unexpected touched-path count")
    return before,after,sha(mb)

def atomic_replace(path, expected, data):
    require(ordinary(path)==expected,f"Concurrent mutation of {path}")
    fd,tmp=tempfile.mkstemp(prefix=".dot_fix198_night_",suffix=".tmp",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
        require(Path(tmp).read_bytes()==data,"Temp verification failed")
        require(ordinary(path)==expected,f"Concurrent mutation before replacement: {path}")
        os.replace(tmp,path)
        require(ordinary(path)==data,f"Postwrite verification failed: {path}")
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def backup_rel(p):
    root, tag=(ROOT,"project") if p.is_relative_to(ROOT) else (GAME,"installed")
    return Path(tag)/p.relative_to(root)

def write_new_file(p,b):
    require(not p.exists(),f"Refusing overwrite: {p}")
    with p.open("xb") as f:
        f.write(b); f.flush(); os.fsync(f.fileno())
    require(p.read_bytes()==b,f"Backup verification failed: {p}")

def runcheck(name,args):
    cp=subprocess.run([sys.executable,"-B",*args],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                      check=False,timeout=600)
    write_new_file(BACKUP/(name+".txt"),cp.stdout)
    print(f"{name}: rc={cp.returncode}")
    print(cp.stdout.decode("utf-8",errors="replace")[-1400:])
    require(cp.returncode==0,f"{name} failed")

def verify_old(before):
    for p,b in before.items():
        require(ordinary(p)==b,f"Pre-deploy source changed: {p}")

def apply(before,after,msha):
    require(not BACKUP.exists() and BACKUP.parent.resolve()==BACKUP.parent,"Rollback path already exists or redirected")
    no_game()
    verify_old(before)
    BACKUP.mkdir()
    plan=[]
    for p,b in before.items():
        dest=BACKUP/backup_rel(p); dest.parent.mkdir(parents=True,exist_ok=True)
        write_new_file(dest,b)
        plan.append({"path":str(p),"backup":str(dest.relative_to(BACKUP)),"before":sha(b),"after":sha(after[p])})
    write_new_file(BACKUP/"transaction_plan.json",dump({"candidate_manifest_sha256":msha,"files":plan}))
    verify_old(before)
    done=[]
    try:
        for p,b in before.items():
            no_game()
            # Record potential mutation before atomic replacement, so partial failure is rollback-eligible.
            done.append(p)
            atomic_replace(p,b,after[p])
        for p,b in after.items():
            require(ordinary(p)==b,f"Post-deploy mismatch: {p}")
        no_game()
        runcheck("patch_board",["tools/check_patch_board.py"])
        profile=str(GAME/"Fallout2_Gameplay")
        runcheck("engine_full_gameplay",["tools/engine_full_audit.py","--profile",profile])
        runcheck("deep_balance_gameplay",["tools/deep_balance_audit.py","--profile",profile])
        for p,b in after.items():
            require(ordinary(p)==b,f"Concurrent mutation during audit: {p}")
        write_new_file(BACKUP/"transaction_result.json",dump({"status":"APPLIED_TESTING","runtime":"NOT_RUN","published":False,"files":plan}))
    except BaseException as e:
        errors=[]
        for p in reversed(done):
            try:
                current=ordinary(p)
                if current==before[p]:
                    continue
                require(current==after[p],f"Concurrent edit, no destructive rollback: {p}")
                atomic_replace(p,current,before[p])
            except BaseException as rollback_error:
                errors.append(str(rollback_error))
        for p,b in before.items():
            try:
                require(ordinary(p)==b,f"Rollback mismatch: {p}")
            except BaseException as ve:
                errors.append(str(ve))
        write_new_file(BACKUP/"transaction_result.json",dump({"status":"FAILED_ROLLBACK_INCOMPLETE" if errors else "ROLLED_BACK",
                           "error":repr(e),"rollback_errors":errors,"files":plan}))
        raise RuntimeError(f"Deployment failed: {e}; rollback errors: {errors}") from e

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply",action="store_true",help="Explicit deployment after root approval")
    parser.add_argument("--run-audits",action="store_true",help="Authorize static post-deployment checks and rollback on failure")
    parser.add_argument("--manifest-sha",help="Exact independently verified SHA256 of candidate_pins.json")
    a=parser.parse_args()
    require(not a.run_audits or a.apply,"--run-audits requires --apply")
    require(not a.apply or (a.run_audits and a.manifest_sha and re.fullmatch(r"[a-f0-9]{64}",a.manifest_sha)),
            "--apply requires --run-audits and independently approved --manifest-sha")
    before,after,msha=prepare(a.manifest_sha)
    for p,b in before.items():
        print(f"{sha(b)[:12]} -> {sha(after[p])[:12]} {p}")
    print(f"Candidate manifest SHA256: {msha}; {len(before)} paths; RELEASE_HOLD stays YES")
    if not a.apply:
        print("DRY RUN ONLY: no files written")
        return
    apply(before,after,msha)
    print("APPLIED: TESTING only. No game or publication.")

if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL CLOSED: {exc}",file=sys.stderr)
        sys.exit(1)
