"""Read-only audit of authored medical kit charge provenance in pinned QA VFS."""
from pathlib import Path
from functools import lru_cache
import argparse,runpy,os,struct,zlib,sys,re,json
sys.stdout.reconfigure(errors="replace")
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source",type=Path,help="Compare pinned raw-zero signatures against candidate SSL")
args=parser.parse_args()
s=Path(__file__).resolve().parent
x=runpy.run_path(str(s/"qa_medicine_v2_deploy.py"))
q=x['QA']; v={}
sources=[q/'master.dat',q/'critter.dat']
for l in (q/'mods'/'mods_order.txt').read_text('utf8').splitlines():
 n=l.strip()
 if n and not n.startswith(';'):sources.append(q/'mods'/n)
for p in sources:
 if p.is_file():
  with p.open('rb') as f:
   for k,r in x['read_dir'](f,strict=False).items():v[k]=p,r
 elif p.is_dir():
  for f in p.rglob('*'):
   if f.is_file():v[str(f.relative_to(p)).lower()]=f,None
for f in (q/'DATA'/'MAPS').glob('*.map'):v[str(f.relative_to(q/'DATA')).lower()]=f,None
def get(k):
 p,r=v[k]
 with p.open('rb') as f:
  if r is None:return f.read()
  z,u,c,o=r;f.seek(o);data=f.read(c)
  return zlib.decompress(data) if z else data
def i32(b,off):return struct.unpack_from('>i',b,off)[0]
sublists={0:'items',2:'scenery'}
lists={n:get(f'proto\\{l}\\{l}.lst').decode('latin1').splitlines() for n,l in sublists.items()}
scripts=get(r'scripts\scripts.lst').decode('latin1').splitlines()
maps_info=get(r'data\maps.txt').decode('latin1')
map_indices={}
for mm in re.finditer(r'\[Map\s?(\d+)\]([^\[]*)',maps_info,re.I):
    m=re.search(r'map_name\s*=\s*([^;\r\n]+)',mm[2],re.I)
    if m:
     name=m[1].strip().lower().removesuffix('.map')
     map_indices.setdefault(name,[]).append(int(mm[1]))
@lru_cache(None)
def typ(pid):
  a=pid>>24;l=sublists[a]; fn=lists[a][(pid&0xffffff)-1].split(';')[0].strip().lower()
  return i32(get(f'proto\\{l}\\{fn}'),32)
def parse_map(path):
 b=get(path);ver=i32(b,0);flags=i32(b,40)
 assert ver in (19,20)
 off=236+4*(max(0,i32(b,32))+max(0,i32(b,48)))+40000*sum(not(flags&k) for k in (2,4,8))
 for typ_ in range(5):
  scripts_count=i32(b,off);off+=4
  assert 0<=scripts_count<=10000,(path,off,scripts_count)
  for ext in range((scripts_count+15)//16):
   for jj in range(16):
    sid=i32(b,off)>>24
    off+=64+({1:8,2:4}.get(sid,0))
   off+=8
 top=i32(b,off);off+=4;total=0;kits=[]; obs=[]
 def obj(off,ground_elev,parents=(),qty=1):
  fields=struct.unpack_from('>21i',b,off)
  obj_id,tile,art,flags,elevation,pid,sid,sidx,n,capacity=(fields[j] for j in (0,1,8,9,10,11,16,17,18,19))
  assert 0<=n<=10000 and 0<=capacity<=100000,(path,off,"obj",fields)
  set_=pid>>24;init=off;off+=84
  ident=[pid,obj_id,tile,elevation,sidx]; obs.append((ident,ground_elev,parents,qty))
  if set_==1:off+=44
  else:
   off+=4
   if set_==0:
    it=typ(pid)
    if pid in (47,91,408,409):
     assert it==5
     kits.append([ident,i32(b,off),qty,off,ground_elev,list(parents)])
    off+={3:8,4:4,5:4,6:4}.get(it,0)
   if set_==2:
    it=typ(pid)
    off+={0:4,1:8,2:8,3:8 if ver==20 else 4,4:8 if ver==20 else 4}.get(it,0)
   if 0x5000010<=pid<=0x5000017:off+=16
  for j in range(n):
    child_qty=i32(b,off);off+=4
    assert child_qty>0,(path,off,child_qty)
    off=obj(off,ground_elev,parents+(ident,),child_qty)
  return off
 for elev in range(3):
  count=i32(b,off);off+=4
  assert 0<=count<=100000,(path,off,count)
  total+=count
  for j in range(count):off=obj(off,elev)
 assert off==len(b) and top==total,(path,off,len(b),top,total)
 def keydata(ident,ground_elev,parents,qty):
  pid,objid,tile,elev,sidx=ident
  if parents: return ground_elev,(parents[0][0],parents[0][1],parents[0][2]),pid,objid,qty
  return ground_elev,(),pid,objid,tile
 occ={}
 for ob in obs:
  key=keydata(*ob)
  occ[key]=occ.get(key,0)+1
 out=[]
 for ident,charges,qty,off,elev,parents in kits:
  itemOcc=occ[keydata(ident,elev,parents,qty)]
  rootOcc=itemOcc if not parents else sum(not p and (a[0],a[1],a[2])==(parents[0][0],parents[0][1],parents[0][2]) and e==elev for a,e,p,_ in obs)
  parentInv=sum(bool(p) and (p[0][0],p[0][1],p[0][2]) == (parents[0][0],parents[0][1],parents[0][2]) and e==elev for a,e,p,_ in obs) if parents else 0
  out.append([ident,charges,qty,off,elev,parents,rootOcc,itemOcc,parentInv])
 return i32(b,52),out
rows=[]; skips=[]; errors=[]; scanned=0
for path in sorted(v):
 if path.startswith("maps\\") and path.endswith(".map"):
  try:idx,k=parse_map(path)
  except Exception as e:
   errors.append([path,type(e).__name__,str(e)]);continue
  scanned+=1
  if not k:continue
  name=path.split('\\')[-1][:-4]
  ids=map_indices.get(name,[])
  if not ids:skips.append([name,idx,len(k)])
  rows.extend([[name,ids,idx,v[path][0].name,*info] for info in k])
ambiguous=[r for r in rows if r[-3:-1]!=[1,1]]
expected=set()
for name, idxs, _, asset, kit, raw, qty, offset, elev, parents, rootCount, itemCount, holderCount in rows:
 if len(idxs)!=1 or raw!=0:continue
 assert len(parents)<=1,(name,parents)
 pid, objId, tile, _, _=kit
 ownerPid,ownerId,ownerTile=parents[0][:3] if parents else (0,0,tile)
 expected.add((idxs[0],ownerPid,ownerId,ownerTile,elev,pid,objId,qty))
out={"maps":scanned,"errors":errors,"records":len(rows),
     "unindexed":skips,"indexed_zero":len(expected),"ambiguous":ambiguous,
     "max_holder_items":max(r[-1] for r in rows),"rows":rows}
if args.source:
 txt=args.source.read_text("utf8")
 body=txt.split("procedure qa_init_map_kit_charges begin",1)[1].split("procedure ",1)[0]
 actual=set()
 for line in body.splitlines():
  if m:=re.search(r"case (\d+):",line):idx=int(m[1])
  if m:=re.search(r"call qa_init_authored_kit\(([^)]+)\)",line):
   row=(idx,*(int(n) for n in m[1].split(",")))
   assert row not in actual,row
   actual.add(row)
 out.update({"actual":len(actual),"missing":sorted(expected-actual),"unexpected":sorted(actual-expected)})
print(json.dumps(out,ensure_ascii=True))
if errors or ambiguous or out.get("missing") or out.get("unexpected"):
 raise SystemExit(1)
