"""Verify an explicit candidate mapping and generate one guarded transaction manifest."""
import argparse,hashlib,json,re
from pathlib import Path,PureWindowsPath
P=Path(r"E:\FALLOUT Ult pjt")
L=Path(r"E:\Games\Fallout2_Ultimate")
S=P/"Agent_Bridge"/"Turn07"
R=S/"Integration"
def sha(p):
    if not p.is_file():return None
    with p.open("rb") as h:return hashlib.file_digest(h,"sha256").hexdigest()
def relative(s):
    q=PureWindowsPath(s)
    if q.is_absolute() or q.drive or not q.parts or any(x in (".","..") or ":" in x for x in q.parts):
        raise ValueError(f"Bad path {s}")
    return q.as_posix()
def main():
    a=argparse.ArgumentParser()
    a.add_argument("mapping",type=Path)
    a.add_argument("out",type=Path)
    a.add_argument("--medicine",action="store_true")
    c=a.parse_args()
    o=c.out.resolve()
    if o.exists() or R not in o.parents:raise RuntimeError("Need a fresh plan in Integration")
    inputs=json.loads(c.mapping.read_text("utf-8-sig"))
    rows=[]
    if c.medicine:rows.extend(json.loads((R/"medicine_plan.json").read_text("utf-8-sig"))["entries"])
    for m in inputs["entries"]:
        r=m["root"]
        s=(S/relative(m["source"])).resolve()
        target=({"project":P,"installed":L}[r]/relative(m["path"])).resolve()
        if S not in s.parents or S in target.parents:raise ValueError((s,target))
        src=sha(s)
        if src!=m["source_sha256"]:raise RuntimeError(f"source digest failed {s}")
        before=sha(target)
        if before!=m["target_sha256"]:raise RuntimeError(f"target changed {target}; refresh with independent rebase, don't auto-overwrite")
        if src!=before: rows.append(m)
    names=[(m["root"],m["path"].replace("\\","/").casefold()) for m in rows]
    if len(set(names))!=len(names) or not rows:raise RuntimeError("Duplicate or empty")
    def priority(m):
        p=m["path"].replace("\\","/").casefold()
        if m["root"]=="project":return 0
        if p.endswith("mods_order.txt"):return 3
        if p.endswith("checksums.json"):return 4
        if p.endswith(".exe"):return 5
        return 2
    rows.sort(key=priority)
    with o.open("x",encoding="utf-8") as file:json.dump({"entries":rows},file,ensure_ascii=False,indent=2)
    print("Transaction:",len(rows),"rows; active orders, checksums and launcher last.")
if __name__=="__main__":main()
