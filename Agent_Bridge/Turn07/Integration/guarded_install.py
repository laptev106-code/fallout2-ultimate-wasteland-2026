"""Hash-pinned local file transaction. No executable launches other than tasklist."""
import argparse, csv, hashlib, io, json, os, re, shutil, subprocess
from pathlib import Path, PureWindowsPath
import uuid

P = Path(r"E:\FALLOUT Ult pjt")
L = Path(r"E:\Games\Fallout2_Ultimate")
S = P / "Agent_Bridge" / "Turn07"
ROOTS = {"project": P, "installed": L}
BAD = {"savegame", "saves", "slotdat.ini", "automap.db", "worldmap.dat", "печать.txt"}
PLAY = {"fallout2.exe", "dustlight.exe", "fallout2-ce.exe", "fallout2_nextgen_launcher.exe"}
HASH = re.compile(r"[a-f0-9]{64}\Z")
SAFE_SUFFIX = {".int",".dat",".ini",".ssl",".json",".md",".iss",".py",".js",".html",".css",".exe",".txt",".spec",".msg",".cfg",".map",".h",".tssl"}
PROTECTED_ROOT_CONFIG = {"launcher_config.json"}
MAX_BACKUP = 384 * 1024**2

def sha(path):
    if not path.exists(): return None
    if not path.is_file() or path.is_symlink(): raise RuntimeError(f"Not an ordinary file: {path}")
    with path.open("rb") as h: return hashlib.file_digest(h, "sha256").hexdigest()

def under(root, literal):
    p = PureWindowsPath(literal)
    if p.is_absolute() or p.drive or not p.parts or any(x in (".","..") or x != x.rstrip(". ") or ":" in x for x in p.parts):
        raise ValueError(f"Not a canonical relative path: {literal}")
    if any(x.lower() in BAD or x.lower().startswith("slot") for x in p.parts):
        raise ValueError(f"Protected runtime or save path: {literal}")
    if p.suffix.lower() not in SAFE_SUFFIX: raise ValueError(f"Unsupported file: {literal}")
    if p.name.lower() in PROTECTED_ROOT_CONFIG: raise ValueError("Do not overwrite user preferences")
    cur=root
    for part in p.parts:
        cur=cur/part
        if cur.exists() and (cur.is_symlink() or cur.stat(follow_symlinks=False).st_file_attributes & 1024):
            raise RuntimeError(f"Reparse point: {cur}")
    if root.resolve() not in cur.resolve().parents: raise RuntimeError(f"Escaped root: {cur}")
    return cur

def current_processes():
    script = ("$ErrorActionPreference='Stop'; "
              "Get-Process | ForEach-Object { $_.ProcessName }")
    cp=subprocess.run([r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
                       "-NoProfile","-NonInteractive","-Command",script],
                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    names=cp.stdout.decode("oem",errors="replace").splitlines()
    return [n.strip() for n in names if n.strip().lower()+".exe" in PLAY]

def game_gate():
    found=current_processes()
    if found: raise RuntimeError("Still open; no install: "+", ".join(found))

def verify_plan(doc):
    staged=[]
    seen=set()
    for r in doc["entries"]:
        if r["target_sha256"] is not None and not HASH.fullmatch(r["target_sha256"]): raise ValueError(r)
        if not HASH.fullmatch(r["source_sha256"]): raise ValueError(r)
        src=under(S,r["source"])
        target=under(ROOTS[r["root"]],r["path"])
        ident=str(target.resolve()).casefold()
        if ident in seen: raise RuntimeError(f"Duplicate target: {target}")
        seen.add(ident)
        if (S.resolve() in target.resolve().parents or not target.parent.is_dir()):
            raise RuntimeError(f"Unexpected target: {target}")
        if sha(src)!=r["source_sha256"] or sha(target)!=r["target_sha256"]:
            raise RuntimeError(f"Unexpected hash: {r['path']}")
        staged.append((r,src,target))
    if not staged: raise RuntimeError("Empty plan")
    if sum(t.stat().st_size for _,_,t in staged if t.exists())>MAX_BACKUP:
        raise RuntimeError("Small-backup cap exceeded; do not generate whole game copies")
    return staged

def replace_from(src,target,expected):
    tmp=target.with_name("."+target.name+"."+uuid.uuid4().hex+".tmp")
    try:
        shutil.copyfile(src,tmp)
        if sha(tmp)!=expected: raise RuntimeError(f"Copy mismatch: {target}")
        os.replace(tmp,target)
        if sha(target)!=expected: raise RuntimeError(f"Replacement mismatch: {target}")
    finally:
        if tmp.is_file(): tmp.unlink()

def restore(journal,slot,only=None):
    changes=[]
    for ix,r in reversed(list(enumerate(journal["entries"]))):
        if only is not None and ix not in only: continue
        target=under(ROOTS[r["root"]],r["path"])
        current=sha(target)
        if current==r["target_sha256"]: continue
        if current!=r["source_sha256"]: raise RuntimeError(f"Unknown current hash, not overwriting: {target}")
        backup=slot/f"{ix:03}.bak"
        if r["target_sha256"] is not None and sha(backup)!=r["target_sha256"]:
            raise RuntimeError(f"Missing or changed rollback backup: {target}")
        changes.append((r,target,backup))
    for r,target,backup in changes:
        if sha(target)!=r["source_sha256"]: raise RuntimeError(f"Concurrent changes: {target}")
        if r["target_sha256"] is None: target.unlink()
        else: replace_from(backup,target,r["target_sha256"])
    return len(changes)

def requires_idle(plan):
    return not all(r["root"]=="project" and r["path"] in {
        "PATCHES_REGISTRY.md","MASTER_CHANGELOG.md","Fallout.md","PRODUCT.md"
    } for r in plan["entries"])
def apply(plan,slot):
    staged=verify_plan(plan)
    locked=requires_idle(plan)
    if locked: game_gate()
    slot.mkdir()
    by_sha={}
    for ix,(r,_,t) in enumerate(staged):
        before=r["target_sha256"]
        if before is not None:
            save=slot/f"{ix:03}.bak"
            if before in by_sha:
                # Duplicate backups share only our rollback file, never a live/original artifact.
                os.link(by_sha[before],save)
            else:
                shutil.copyfile(t,save)
                by_sha[before]=save
            if sha(save)!=before: raise RuntimeError(f"Backup mismatch: {t}")
    (slot/"receipt.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding="utf-8")
    (slot/"Rollback.cmd").write_text('@echo off\r\n"'+os.sys.executable+'" -B "'+str(Path(__file__).absolute())+'" rollback "'+str(slot)+'"\r\npause\r\n',encoding="utf-8")
    touched=set()
    try:
        for ix,(r,src,target) in enumerate(staged):
            if locked: game_gate()
            if sha(target)!=r["target_sha256"]: raise RuntimeError(f"Concurrent changes: {target}")
            touched.add(ix)
            replace_from(src,target,r["source_sha256"])
    except Exception:
        if not locked or not current_processes(): restore(plan,slot,touched)
        raise
    print(f"Applied and verified {len(touched)} files. Backups: {slot.name}")

def main():
    a=argparse.ArgumentParser()
    a.add_argument("verb",choices=("check","apply","rollback"))
    a.add_argument("argument",type=Path)
    opt=a.parse_args()
    path=opt.argument.resolve()
    if S not in path.parents: raise RuntimeError("Unexpected plan/receipt location")
    if opt.verb=="rollback":
        j=json.loads((path/"receipt.json").read_text("utf-8"))
        if requires_idle(j):game_gate()
        print("Restored:",restore(j,path))
    else:
        plan=json.loads(path.read_text("utf-8-sig"))
        if opt.verb=="check":
            print("Verified",len(verify_plan(plan)),"candidate rows. Open programs:",current_processes())
        else: apply(plan,path.with_name(path.stem+"-rollback"))
if __name__=="__main__":main()
