"""Verify extracted PyInstaller resources in memory without invoking the launcher."""
import argparse, ast, hashlib, marshal, sys, types
from pathlib import Path
from PyInstaller.archive.readers import CArchiveReader

def equivalent(a,b):
    if not isinstance(a,types.CodeType) or not isinstance(b,types.CodeType):
        return False
    # PyInstaller rewrites path strings in co_filename. Compare executable content and layout.
    fields=("co_qualname","co_firstlineno","co_argcount","co_posonlyargcount","co_kwonlyargcount",
            "co_nlocals","co_stacksize","co_flags","co_code","co_names","co_varnames",
            "co_cellvars","co_freevars","co_exceptiontable","co_linetable")
    if any(getattr(a,f)!=getattr(b,f) for f in fields) or len(a.co_consts)!=len(b.co_consts):
        return False
    return all(equivalent(x,y) if isinstance(x,types.CodeType) or isinstance(y,types.CodeType)
               else x==y for x,y in zip(a.co_consts,b.co_consts))
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("exe",type=Path)
    parser.add_argument("src",type=Path)
    a=parser.parse_args()
    ct=CArchiveReader(str(a.exe))
    keys={k.replace("\\","/"):k for k in ct.toc}
    exact={}
    for d in ("ui","presets"):
        paths={x.relative_to(a.src).as_posix():x for x in (a.src/d).rglob("*") if x.is_file()}
        bundled={k for k in keys if k.startswith(d+"/")}
        if set(paths)!=bundled:
            raise RuntimeError(f"Unexpected {d} inventory difference")
        exact.update(paths)
    for name in ("checksums.json","version.json"):
        exact[name]=a.src/name
    for name,src in exact.items():
        if keys.get(name) is None or ct.extract(keys[name])!=src.read_bytes():
            raise RuntimeError(f"Embedded resource differs: {name}")
    pyz=ct.open_embedded_archive(keys["PYZ.pyz"])
    for mod in ("updater","update_trust","update_manifest_auth","update_scope"):
        loaded=pyz.extract(mod)
        plain=compile((a.src/f"{mod}.py").read_bytes(),f"{mod}.py","exec",dont_inherit=True,optimize=0)
        if not equivalent(loaded,plain):
            raise RuntimeError(f"Embedded code inventory differs: {mod}")
    main=marshal.loads(ct.extract(keys["main"]))
    plain=compile((a.src/"main.py").read_bytes(),"main.py","exec",dont_inherit=True,optimize=0)
    if not equivalent(main,plain):raise RuntimeError("Embedded main inventory differs")
    if any(n=="System" or n.startswith("System.") for n in pyz.toc):raise RuntimeError("Unwanted System module")
    with a.exe.open("rb") as file: sha=hashlib.file_digest(file,"sha256").hexdigest()
    print("Resource bytes identical:",len(exact),"; bytecode matches main/updater/scope/trust/auth; SHA-256:",sha)
if __name__=="__main__":main()
