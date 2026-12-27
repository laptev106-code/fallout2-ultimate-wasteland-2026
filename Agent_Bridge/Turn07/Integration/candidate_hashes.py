"""Build binary candidate manifest with explicit resource overrides, never scan DATA/SAVEGAME."""
import argparse, datetime, hashlib, json, re
from pathlib import Path, PureWindowsPath
P=Path(r"E:\FALLOUT Ult pjt")
L=Path(r"E:\Games\Fallout2_Ultimate")
S=P/"Agent_Bridge"/"Turn07"
RANK=("Fallout2_Gameplay/","Fallout2_HD/")
def digest(p):
    with p.open("rb") as h:return hashlib.file_digest(h,"sha256").hexdigest()
def rec(p):return {"size":p.stat().st_size,"sha256":digest(p)}
def key(n):
    q=PureWindowsPath(n)
    if q.is_absolute() or q.drive or not q.parts or any(x in (".","..") or x!=x.rstrip(". ") or ":" in x for x in q.parts):
        raise ValueError(f"Bad relative path: {n}")
    return q.as_posix()
def candidate_plan(p):
    result={}
    for n,r in json.loads(p.read_text("utf-8-sig"))["installed"].items():
        n=key(n)
        q=(S/key(r["path"])).resolve()
        if S not in q.parents or not q.is_file() or digest(q)!=r["sha256"]:raise RuntimeError(f"Unverified: {n}")
        if n.casefold() in result:raise RuntimeError(f"Duplicate path: {n}")
        result[n.casefold()]=(n,q)
    return result
def exclude(n):
    t=n.casefold().split("/")
    f=t[-1]
    if f in {"launcher_config.json","automap.db","worldmap.dat","печать.txt"}:return True
    if any(x=="savegame" or x.startswith("slot") for x in t):return True
    if f.endswith((".sav",".log",".tmp",".bak",".dmp",".off",".pyc")):return True
    if len(t)>=4 and t[1:3]==["data","proto"]:return True # in-root runtime PRO; mods/proto remains admitted
    return False
def main():
    a=argparse.ArgumentParser()
    a.add_argument("plan",type=Path)
    a.add_argument("out",type=Path)
    a.add_argument("--launcher",type=Path)
    o=a.parse_args()
    out=o.out.resolve()
    if S not in out.parents:raise ValueError("Dedicated stage required")
    plan=candidate_plan(o.plan)
    src=json.loads((L/"checksums.json").read_text("utf-8-sig"))
    integrity={}
    missing=[]
    for n,baseline in src.items():
        n=key(n)
        if exclude(n) or not n.startswith(RANK):raise RuntimeError(f"Invalid integrity entry: {n}")
        staged=plan.get(n.casefold())
        r=rec(staged[1] if staged else L/n)
        if not staged and r!=baseline:missing.append((n,baseline,r))
        integrity[n]=r
    for n,q in plan.values():
        if n.startswith(RANK) and n.lower().endswith(".dat") and n not in integrity:
            integrity[n]=rec(q)
    if missing:raise RuntimeError(f"Changed unplanned integrity files ({len(missing)}): {missing[:8]}")
    if not out.is_dir():out.mkdir(parents=True)
    file=out/"checksums.json"
    if file.exists():raise RuntimeError(f"Use a fresh manifest directory: {file}")
    file.write_text(json.dumps(integrity,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print("Runtime checksums",len(integrity),rec(file))
    if o.launcher:
        launcher=o.launcher.resolve()
        if S not in launcher.parents:raise RuntimeError("Do not adopt unverified live launcher")
        old=json.loads((P/"release_baseline.json").read_text("utf-8-sig"))
        base={}
        for n,r in old["files"].items():
            n=key(n)
            if exclude(n):continue
            pp=plan.get(n.casefold())
            if n=="checksums.json":base[n]=rec(file)
            elif pp:base[n]=rec(pp[1])
            else:base[n]=r
        for n,q in plan.values():
            if n.startswith(RANK) and not exclude(n):base[n]=rec(q)
        current_version=json.loads((L/"version.json").read_text("utf-8-sig"))["game_version"]
        old={**old,"baseline_version":current_version,
             "created_at":datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
             "launcher_sha256":digest(launcher),"files":dict(sorted(base.items()))}
        (out/"release_baseline.candidate.json").write_text(json.dumps(old,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print("Baseline candidate, existing allowed definitions plus changed files:",len(base),
              "use staging validator to verify all unmodified byte hashes before delivery")
if __name__=="__main__":main()
