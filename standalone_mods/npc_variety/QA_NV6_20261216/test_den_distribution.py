import re,sys,struct,gzip,random,collections,functools
from pathlib import Path as P
r=P(r'E:\FALLOUT Ult pjt')
q=r/'standalone_mods'/'npc_variety'/'QA_NV6_20261216'
s=(q/'gl_npc_variety.ssl').read_text(encoding='utf-8')
profile=P(r'E:\Games\Fallout2_QA_Recheck_20261215\Fallout2_Gameplay')
sys.path.insert(0,str(r/'tools'))
from engine_full_audit import read_dat2_directory,build_profile_vfs,extract_dat2_file
v={}
for name in ('master.dat','critter.dat'):
 v.update(read_dat2_directory(str(profile/name)))
v.update(build_profile_vfs(str(profile))[0])
# Override exactly the staged archive layer; previous audit found no later wins.
v.update(read_dat2_directory(str(q/'npc_variety.dat')))
@functools.lru_cache(None)
def data(k):
 x=v[k]
 return P(x['disk_path']).read_bytes() if x.get('is_disk') else extract_dat2_file(x)
def lst(k):
 return [line.split(';')[0].split(',')[0].strip().lower() for line in data(k).decode('cp1251',errors='replace').split('\n') if line.strip()]
names=lst(r'art\critters\critters.lst')
cr=lst(r'proto\critters\critters.lst')
items=lst(r'proto\items\items.lst')
defs={a:int(b) for a,b in re.findall(r'#define (NVFID_\w+)\s+\((\d+)\)',s)}
block=s.split('procedure build_den_addict_pool(variable gender) begin')[1].split('\nend')[0]
pools={}
for g,l in enumerate(re.findall(r'then call add_pool\(arr, ([^)]+)\);',block)):
 pools[g]=[defs[n] for n in re.findall('NVFID_\\w+',l)]
assert pools=={0:[43,41,39,40,48],1:[37,33,36]},pools
art=set(v)
for pool in pools.values():
 for fid in pool:
  assert all('art\\critters\\'+names[fid]+suffix+'.frm' in art for suffix in ('aa','ab'))
 assert len({data('art\\critters\\'+names[fid]+'aa.frm') for fid in pool})==len(pool)
def parse(b,visible_only=False):
 if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
 out=[]
 for hit in re.finditer(rb'\x01\x00[\x00-\x0f].',b,re.S):
  o=hit.start()-44
  if o<0 or o+128>len(b):continue
  st=struct.unpack_from('>32i',b,o)
  if st[17] not in (35,1372) or (st[8]>>24)&15!=1 or not 0<=st[1]<40000 or not 0<=st[10]<3 or not 0<=st[7]<6:continue
  if visible_only and ((st[9]&1) or (st[25]&128)):continue
  pid=st[11]&0xffffff
  if pid not in ({54,55,56,64,65} if st[17]==35 else {54,55,63,64,65,67}):continue
  pn=struct.unpack('>104i',data('proto\\critters\\'+cr[pid-1]))
  assert pn[0]==st[11] and 0<=st[18]<=50
  ac=set(); pos=o+128
  for _ in range(st[18]):
   z=struct.unpack_from('>22i',b,pos)
   assert z[2]==-1 and z[19]==0
   ip=z[12]; bitem=data('proto\\items\\'+items[(ip&0xffffff)-1])
   assert struct.unpack_from('>i',bitem)[0]==ip
   t=struct.unpack_from('>i',bitem,32)[0]
   if t==3:ac.add(struct.unpack_from('>i',bitem,57)[0])
   pos+=(23+{3:2,4:1,5:1,6:1}.get(t,0))*4
  compatible=[x for x in pools[pn[46]] if all('art\\critters\\'+names[x]+chr(99+w)+a+'.frm' in art for w in ac if w>0 for a in 'ab')]
  out.append((st[8]&4095,pn[2]&4095,compatible,st[10],st[1],bool(st[9]&1),pid,st[17]))
 return out
def balanced(rows):
 res=list(rows);count=collections.Counter(x[0] for x in rows); changes=0
 for i,(cur,native,pool,*rest) in enumerate(rows):
  enabled=pools[int(cur in pools[1])] if cur in pools[0]+pools[1] else []
  best=min((x for x in pool if x!=cur), key=lambda x:count[x], default=0)
  if best and ((cur in enabled and count[cur]>count[best]+1) or (cur not in enabled and cur!=native)):
   count[cur]-=1;count[best]+=1
   res[i]=(best,native,pool,*rest);changes+=1
 return res,changes
prepared={}
for mapname,expected in [('denbus1',27),('denbus2',22),('denres1',17)]:
 rows=parse(data('maps\\'+mapname+'.map'))
 assert len(rows)==expected,(mapname,len(rows))
 final,c=balanced(rows); repeat,again=balanced(final)
 print('MAP',mapname,len(rows),'before',dict(collections.Counter(names[x[0]] for x in rows)),'after',dict(collections.Counter(names[x[0]] for x in final)),'changed',c,'repeat',again,flush=True)
 assert len({x[0] for x in final})==8 and len(final)==len(rows)
 assert all(y[1:]==x[1:] for x,y in zip(rows,final))
 assert again==0
 changes=[];fids=[]
 for i in range(200):
  resh=rows.copy();random.Random(i).shuffle(resh)
  out,n=balanced(resh)
  fids.append(len({x[0] for x in out}))
  changes.append(n)
 print('PERMUTATION',mapname,min(fids),max(fids),min(changes),max(changes))
 assert min(fids)==8
 on_screen=parse(data('maps\\'+mapname+'.map'),True)
 o,_=balanced(on_screen)
 print('VISIBLE_MAP',mapname,len(on_screen),len({x[0] for x in on_screen}),len({x[0] for x in o}),balanced(o)[1])
 assert balanced(o)[1]==0
 prepared[mapname]=rows
for mapname in ('denbus1','denres1'):
 p=profile/'DATA'/'MAPS'/(mapname.upper()+'.SAV')
 if p.is_file():
  try:
   rows=parse(p.read_bytes(),True)
   y,n=balanced(rows)
   print('RUNTIME_CACHE_MODEL',mapname,len(rows),len({k[0] for k in rows}),len({k[0] for k in y}),'repeat',balanced(y)[1])
  except (AssertionError,KeyError,struct.error) as e:
   print('RUNTIME_CACHE_PARSE_LIMIT',mapname,type(e).__name__)
a=prepared['denbus1'].copy()
x=list(a[0]);x[0]=38;a[0]=tuple(x)
after,_=balanced(a)
assert after[0][0]!=38
a=prepared['denbus1'].copy()
x=list(a[0]);x[0]=38;x[1]=38;a[0]=tuple(x)
after,_=balanced(a)
assert after[0][0]==38
print('PASS Den distribution, idempotence, class identity, native-preserve and forced legacy replacement; model not live VM.')
