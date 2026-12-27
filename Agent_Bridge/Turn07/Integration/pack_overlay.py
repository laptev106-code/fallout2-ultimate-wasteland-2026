"""Build only a small, explicit Fallout DAT2 overlay; refuses duplicate virtual paths."""
from collections import defaultdict
from pathlib import Path, PureWindowsPath
import argparse, csv, hashlib, os, re, struct, tempfile, zlib

S=Path(r"E:\FALLOUT Ult pjt\Agent_Bridge\Turn07").resolve()

def validate(path):
    if path.is_symlink() or path.stat(follow_symlinks=False).st_file_attributes & 1024:
        raise ValueError(f"Reparse point: {path}")

def entries(root):
    root=root.resolve(strict=True)
    if S not in root.parents:
        raise ValueError("Only dedicated Turn07 overlays")
    validate(root)
    for base,dirs,files in os.walk(root,followlinks=False):
        for name in dirs: validate(Path(base)/name)
        for name in files:
            p=Path(base)/name
            validate(p)
            rel=str(PureWindowsPath(p.relative_to(root))).lower()
            parts=PureWindowsPath(rel).parts
            if len(parts)<2 or parts[0] not in ("art","maps","scripts","text","data","proto","config") or any(x in (".","..") or x.lower()=="savegame" for x in parts):
                raise ValueError(f"Not a virtual resource: {rel}")
            if p.suffix.lower() not in (".int",".msg",".lst",".map",".pro",".frm",".ini",".txt",".lip",".acm"):
                raise ValueError(f"Unsupported resource: {rel}")
            yield rel.encode("ascii","strict"),p.read_bytes(),str(p.relative_to(S))

def pack(table):
    out=bytearray()
    toc=bytearray(struct.pack("<I",len(table)))
    for k,(b,_path) in sorted(table.items()):
        z=zlib.compress(b,9)
        packed=int(len(z)<len(b))
        payload=z if packed else b
        toc+=struct.pack("<I",len(k))+k+struct.pack("<BIII",packed,len(b),len(payload),len(out))
        out+=payload
    out+=toc+struct.pack("<II",len(toc),len(out)+len(toc)+8)
    return bytes(out)

def unpack(b):
    tree,total=struct.unpack_from("<II",b,len(b)-8)
    if total!=len(b) or tree<4 or tree>len(b)-8: raise ValueError("DAT footer")
    at=len(b)-8-tree
    p=at+4
    n=struct.unpack_from("<I",b,at)[0]
    table={}
    prev=b""
    for _ in range(n):
        (klen,)=struct.unpack_from("<I",b,p);p+=4
        key=b[p:p+klen];p+=klen
        flag,size,stored,off=struct.unpack_from("<BIII",b,p);p+=13
        if key<=prev or off+stored>at or flag not in (0,1):raise ValueError("DAT record")
        prev=key
        block=b[off:off+stored]
        block=zlib.decompress(block) if flag else block
        if len(block)!=size:raise ValueError("DAT payload")
        table[key]=block
    if p!=len(b)-8:raise ValueError("DAT table length")
    return table

def cli():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--dat",action="append",default=[],type=Path)
    p.add_argument("sources",nargs="*",type=Path)
    opt=p.parse_args()
    o=opt.out.resolve()
    if S not in o.parents or o.suffix.lower()!=".dat":raise ValueError("Dedicated output DAT required")
    table={}
    for source in opt.dat:
        source=source.resolve(strict=True)
        if S not in source.parents or source.suffix.lower()!=".dat":raise ValueError("Only staged input DAT")
        validate(source)
        for k,b in unpack(source.read_bytes()).items():
            parts=PureWindowsPath(k.decode("ascii")).parts
            if len(parts)<2 or parts[0] not in ("art","maps","scripts","text","data","proto","config") or any(x in (".","..") or x.lower()=="savegame" or ":" in x for x in parts):
                raise ValueError(f"Forbidden virtual path in staged DAT: {k!r}")
            if k in table:raise ValueError(f"Duplicate {k!r} in {source}")
            table[k]=(b,str(source.relative_to(S)))
    for source in opt.sources:
        for name,data,origin in entries(source):
            if name in table: raise ValueError(f"Duplicate {name!r}: {origin} and {table[name][1]}")
            table[name]=(data,origin)
    if not table or sum(len(data) for data,_ in table.values())>32*1024**2:raise ValueError("Empty or unexpectedly large overlay")
    b=pack(table)
    if unpack(b)!={k:v[0] for k,v in table.items()}:raise RuntimeError("Roundtrip mismatch")
    with o.open("xb") as h:h.write(b)
    if hashlib.file_digest(o.open("rb"),"sha256").hexdigest()!=hashlib.sha256(b).hexdigest():raise RuntimeError("Read-back mismatch")
    print(len(table),"resources",len(b),"bytes",hashlib.sha256(b).hexdigest())
    for k,(d,origin) in sorted(table.items()):print(k.decode("ascii"),len(d),hashlib.sha256(d).hexdigest(),origin,sep="\t")

if __name__=="__main__":cli()
