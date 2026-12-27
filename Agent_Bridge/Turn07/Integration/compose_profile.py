"""Compose proposed Gameplay/HD mods_order bytes with an appended local overlay and test precedence."""
from pathlib import Path
import argparse,hashlib,runpy,sys
P=Path(r"E:\FALLOUT Ult pjt")
L=Path(r"E:\Games\Fallout2_Ultimate")
S=P/"Agent_Bridge"/"Turn07"
pack=runpy.run_path(str(Path(__file__).with_name("pack_overlay.py")))
sys.path.insert(0,str(P))
from tools.engine_full_audit import build_profile_vfs, read_dat2_directory, extract_dat2_file

def active(b):
    return [x for t in b.decode("utf-8-sig").splitlines() if (x:=t.split(";",1)[0].strip())]
def main():
    a=argparse.ArgumentParser()
    a.add_argument("profile",choices=("Fallout2_Gameplay","Fallout2_HD"))
    a.add_argument("overlay",type=Path)
    a.add_argument("out",type=Path)
    a.add_argument("--medicine",type=Path)
    a.add_argument("--expected-order-sha",required=True)
    opt=a.parse_args()
    o=opt.out.resolve();d=opt.overlay.resolve()
    if any(S not in x.parents for x in (o,d)):raise ValueError("Only turn staging output")
    if d.name not in ("turn07_gameplay_fixes.dat","turn07_hd_common_fixes.dat"):
        raise ValueError("Expected distinct profile overlay names")
    if (opt.profile=="Fallout2_HD")!=(d.name=="turn07_hd_common_fixes.dat"):
        raise ValueError("Gameplay and HD overlay mixed")
    profile=L/opt.profile
    old=(profile/"mods"/"mods_order.txt").read_bytes()
    if hashlib.sha256(old).hexdigest()!=opt.expected_order_sha:raise ValueError("Order changed since plan")
    names=active(old)
    if d.name.casefold() in {x.casefold() for x in names} or (profile/"mods"/d.name).exists():
        raise ValueError("Overlay already installed or name reserved")
    vfs,chains,_,_=build_profile_vfs(str(profile))
    overlay=pack["unpack"](d.read_bytes())
    for k,b in overlay.items():
        name=k.decode("ascii")
        if name==r"data\vault13.gam":raise ValueError("Never edit GVAR table")
        if opt.profile=="Fallout2_HD" and (name.startswith(r"scripts\gl_pbs") or name.startswith(r"scripts\gl_npc_variety") or name.startswith(r"config\pbs_") or name==r"scripts\ncalgern.int"):
            raise ValueError(f"Gameplay-specific HD overlay: {name}")
        print(name,vfs.get(name,{}).get("source","base or new"),len(b),hashlib.sha256(b).hexdigest(),sep="\t")
    if opt.medicine:
        med=opt.medicine.resolve()
        if opt.profile!="Fallout2_Gameplay" or S not in med.parents:raise ValueError("No medicine in HD")
        if "qa_medicine_nagor_revive.dat" not in names:raise ValueError("Missing intended existing medicine layer")
        medbytes=pack["unpack"](med.read_bytes())
        shared=set(medbytes)&set(overlay)
        if shared:raise ValueError(f"Shared overlay and medicine: {shared!r}")
        present=(b"nodebeatduntons", b"nodebeatduntonslow", b"combat_p_proc")
        if not all(token in medbytes[b"scripts\\kctorr.int"].lower() for token in present):
            raise ValueError("Torr complete procedures marker test")
    nl=b"\r\n" if old.count(b"\r\n")>old.count(b"\n")//2 else b"\n"
    add=old+(b"" if old.endswith(b"\n") else nl)+nl+b"; turn07: source-audited corrected resources"+nl+d.name.encode("ascii")+nl
    if active(add)!=names+[d.name]:raise ValueError("Only one append is allowed")
    with o.open("xb") as h:h.write(add)
    print("Final order preserves",len(names),"layers, adds",len(overlay),"resources. SHA",hashlib.sha256(add).hexdigest())
if __name__=="__main__":main()
