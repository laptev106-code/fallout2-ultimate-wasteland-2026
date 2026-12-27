"""Prepare a small source-only PyInstaller tree. Use an explicit verified override manifest."""
from pathlib import Path
import argparse,hashlib,json,shutil

P=Path(r"E:\FALLOUT Ult pjt")
L=Path(r"E:\Games\Fallout2_Ultimate")
S=P/"Agent_Bridge"/"Turn07"
ROOT=P/"launcher_nextgen"
NAMES=("main.py","updater.py","update_manifest_auth.py","update_trust.py","Fallout2_NextGen_Launcher.spec","checksums.json")
EXT={".html",".css",".js",".png",".jpg",".jpeg",".svg",".ico",".webp",".gif",".woff",".woff2",".ttf",".wav",".ogg",".mp3",".ini",".json",".webm",".md",".fx",".fxh",".acm"}

def check(p):
    if p.is_symlink() or p.stat(follow_symlinks=False).st_file_attributes & 1024:
        raise RuntimeError(f"Reparse point: {p}")
def copy(x,y):
    check(x)
    y.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(x,y)
def sha(x):
    with x.open("rb") as h:return hashlib.file_digest(h,"sha256").hexdigest()
def main():
    a=argparse.ArgumentParser()
    a.add_argument("plan",type=Path)
    a.add_argument("out",type=Path)
    c=a.parse_args()
    o=c.out.resolve()
    if o.exists() or S not in o.parents:raise RuntimeError("Need a fresh dedicated staging path")
    plan=json.loads(c.plan.read_text("utf-8-sig"))
    chosen={n:ROOT/n for n in NAMES}
    chosen["version.json"]=L/"version.json"
    for folder in ("ui","presets"):
        for x in (ROOT/folder).rglob("*"):
            check(x)
            if x.is_file():
                if x.suffix.lower() not in EXT:
                    if x.relative_to(ROOT).as_posix()!="presets/reshade/d3d9.dll" or sha(x)!="f7f6739c2c3a8d3e346c9f1ac47c072e0bf694bdb0b2d0c90b82d69e56388548":
                        raise RuntimeError(f"Unexpected launcher asset: {x}")
                chosen[x.relative_to(ROOT).as_posix()]=x
    for target,r in plan["files"].items():
        if target not in chosen and target!="update_scope.py":raise RuntimeError(f"Unexpected override: {target}")
        s=(S/r["path"]).resolve()
        if S not in s.parents or sha(s)!=r["sha256"]:raise RuntimeError(f"Invalid staged override: {target}")
        chosen[target]=s
    if sum(p.stat().st_size for p in chosen.values())>128*1024**2:raise RuntimeError("Launcher source scope too large")
    o.mkdir()
    for target,x in chosen.items():copy(x,o/target)
    hashes={n:sha(f) for n,f in chosen.items()}
    if not all(sha(o/n)==h for n,h in hashes.items()):raise RuntimeError("Staging hash mismatch")
    (o.parent/(o.name+".inputs.json")).write_text(json.dumps(hashes,indent=2),encoding="utf-8")
    print("Prepared",len(chosen),"files,",sum(p.stat().st_size for p in chosen.values()),"bytes")
if __name__=="__main__":main()
