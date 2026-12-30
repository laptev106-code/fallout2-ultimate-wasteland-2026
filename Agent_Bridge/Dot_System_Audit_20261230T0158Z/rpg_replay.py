from pathlib import Path
import re, json, hashlib, struct, zlib, collections, itertools
P=Path('E:/FALLOUT Ult pjt'); G=Path('E:/Games/Fallout2_Ultimate/Fallout2_Gameplay'); HD=G.parent/'Fallout2_HD'
def show(x): print(json.dumps(x,ensure_ascii=True))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(g):
 d={}; layers=[g/'master.dat',g/'mods/f2_res.dat',g/'critter.dat', g/'sfall.dat']+sorted(g.glob('patch???.dat'))+[g/'mods'/s.strip() for s in (g/'mods/mods_order.txt').read_text('latin1').splitlines() if s.strip() and not s.lstrip().startswith((';','#'))]+[g/'DATA']
 for a in layers:
  if a.is_dir():
   for p in a.rglob('*'):
    if p.is_file():d[p.relative_to(a).as_posix().lower()]=(a,p)
  elif a.is_file():
   with a.open('rb') as f:
    f.seek(-8,2); n,size=struct.unpack('<II',f.read(8));f.seek(-8-n,2);b=f.read(n);count=struct.unpack_from('<I',b)[0]; i=4
    for _ in range(count):
     n=struct.unpack_from('<I',b,i)[0];i+=4;k=b[i:i+n].decode('latin1').replace(chr(92),'/').lower();i+=n;v=struct.unpack_from('<BIII',b,i);i+=13;d[k]=(a,v)
 return d
def read(info):
 a,x=info
 if isinstance(x,Path):return x.read_bytes()
 c,n,m,o=x
 with a.open('rb') as f:f.seek(o);v=f.read(m if c else n)
 v=zlib.decompress(v) if c else v;assert len(v)==n;return v
def procs(b):
 n=struct.unpack_from('>I',b,42)[0]; idbase=46+24*n
 out={}
 for i in range(n):
  name,flags,t,cond,start,argc=struct.unpack_from('>6I',b,46+i*24); np=idbase+name
  name=b[np:b.index(b'\0',np)].decode('latin1')
  out[name]=start
 return out
import csv, io, zipfile, configparser,sys
OUT=Path(__file__).resolve().parent
def ini(b):
 p=configparser.ConfigParser(interpolation=None,inline_comment_prefixes=(';',),strict=False); p.read_string(b.decode('latin1').replace('\r',''));return p
fields='stable_id category source promise profile mode active_file sha256 dependencies method evidence status finding_id'.split()
rows=[]
def row(id,cat,src,prom,profile,mode,file,h,dep,meth,ev,status='code',fd=''):
 rows.append(dict(zip(fields,[id,cat,src,prom,profile,mode,str(file),h,dep,meth,ev,status,fd])))
def msgs(b):return [(int(m[1]),m[2],m[3]) for m in re.finditer(rb'\{(\d+)\}\s*\{([^}]*)\}\s*\{([^}]*)\}',b)]
names='SmallGuns BigGuns Energy Unarmed Melee Throwing FirstAid Doctor Sneak Lockpick Steal Traps Science Repair Speech Barter Gambling Outdoorsman'.split()
coords='spec ial'.replace(' ','') # S P E C I A L
ex=(G/'fallout2.exe').read_bytes();pe=struct.unpack_from('<I',ex,60)[0];n=struct.unpack_from('<H',ex,pe+6)[0];opt=struct.unpack_from('<H',ex,pe+20)[0];base=struct.unpack_from('<I',ex,pe+52)[0];sec=pe+24+opt
def addr(a):
 for i in range(n):
  off=sec+i*40;vs,va,rs,rp=struct.unpack_from('<4I',ex,off+8)
  if 0<=a-base-va<rs:return rp+a-base-va
 raise ValueError(a)
se=addr(0x51D118);per=addr(0x519DCC)
with zipfile.ZipFile(P/'cache/pbs_fo2rpu_ecco_mod_v1-0-0.zip') as z:orig=z.read('sfall/skills.ini')
baseline=ini(orig)['skills'];uve=ini((G/'sfall/skills.ini').read_bytes())['skills']
def formula(i,config):
 x=struct.unpack_from('<11i',ex,se+44*i);a=int(config.get('skillbase'+str(i),x[4]));m=[0]*7
 if 'skill'+str(i) in config:
  for t in config['skill'+str(i)].split('|'):m[coords.index(t[0])]=int(t[1:])
 else:
  m[x[6]]=x[5]
  if x[7]>=0:m[x[7]]=x[5]
 return a,m
def fstr(f):return str(f[0])+'+'+'+'.join(str(n)+c for c,n in zip(coords,f[1]) if n)
def val(f,stats):return f[0]+sum(a*b for a,b in zip(f[1],stats))
for i,name in enumerate(names):
 fs=[formula(i,c) for c in [{},baseline,uve]]
 row('RPG-SKILL-%02d'%i,'skill',f'EXE VA 51D118 + 44*{i}; canonical EcCo 1.0 ZIP skills.ini; live skills.ini','base skill before tag/stat/trait/difficulty adjustments','Gameplay','both',G/'sfall/skills.ini',sha((G/'sfall/skills.ini').read_bytes()),'ddraw.ini:1643; disk EXE '+sha(ex),'PE table + 2 config projections',name+'; RPU/control='+fstr(fs[0])+'; EcCo='+fstr(fs[1])+'; UWE='+fstr(fs[2]))
 builds=[('field_medic',(5,7,5,4,8,6,5),(0,7,13)),('brawler',(7,5,7,3,5,8,5),(3,4,6))]
 for nm,stats,tags in builds:
  assert sum(stats)==40
  for gifted in [False,True]:
   s=tuple(min(10,x+int(gifted)) for x in stats);out=[val(f,s)+(20 if i in tags else 0)-(10 if gifted else 0) for f in fs]
   row('RPG-MODEL-%s-%d-%02d'%(nm,gifted,i),'build model','named 40-point allocation, level 1; formulas above','example not observed player', 'Gameplay','RPU baseline / EcCo / UWE',G/'sfall/skills.ini',sha((G/'sfall/skills.ini').read_bytes()),'no equipment; Normal; no spent points','linear formula; identical allocations across presets',f'{name}; pre-trait={stats}; Gifted={gifted}; tags={tags}; RPU/EcCo/UWE={out}; on Hard (code comparator) subtract 10 if skill ID>=6','model')
for nm,stats,tags in builds:
 for gft in (0,1):
  for skilled in (0,1):
   for lvl in [4,12,24]:
    intel=stats[4]+gft;sp=5+intel*2+5*skilled-5*gft;cad=4 if skilled or gft else 3
    row(f'RPG-LEVEL-{nm}-{gft}-{skilled}-{lvl}','build progression','character_editor.cc:5685-5719; gl_status_bleeding@2EF0','skill budget and perk availability','Gameplay','UWE new save',G/'mods/status_hud_bleeding.ini',sha((G/'mods/status_hud_bleeding.ini').read_bytes()),'spend each level; no Educated; no other perk granting; limits not skill gains','deterministic',f'L{lvl}: Gifted {gft}, Skilled {skilled}, IN {intel}; SP/level {sp}; total earned since L1 {sp*(lvl-1)}; regular perk opportunities {lvl//cad} vs {lvl//(4 if skilled else 3)} in classic','model')
for g in [G,HD]:
 v=build(g);profile=g.name
 def dat(k):return read(v[k])
 def rr(id,cat,k,prom,dep,meth,ev,status='code',fd=''):
  row(profile+'-'+id,cat,str(v[k][0]),prom,profile,'active data',k,sha(dat(k)),dep,meth,ev,status,fd)
 names_ru=dict((i,t.decode('cp1251','replace')) for i,_,t in msgs(dat('text/russian/game/perk.msg')))
 pp=ini((G/'sfall/perks.ini').read_bytes())
 for i in range(119):
  x=struct.unpack_from('<19i',ex,per+76*i);ol=pp[str(i)] if g==G and str(i) in pp else {}
  e=[int(ol.get(k,x[j])) for k,j in [('ranks',3),('level',4),('skill1',7),('skill1mag',8),('type',9),('skill2',10),('skill2mag',11)]]
  rr('PERK-%03d'%i,'perk data','text/russian/game/perk.msg','requirements, not award/AI behavior',f'EXE {sha(ex)}; see sfall/perks.ini if Gameplay','19 integer record offsets; mode 0/1/2=first/or/and',f'{names_ru.get(101+i,"?")}; PE file offset 0x{per+i*76:x}; rank,level,param1,value1,operator,param2,value2={e}; SPECIAL req={x[12:]}; negative GVAR/stat fields have engine semantics')
 tr={i:t for i,_,t in msgs(dat('text/russian/game/trait.msg'))}
 for i in range(16):
  rr('TRAIT-%02d'%i,'trait data','text/russian/game/trait.msg','name and description present','English matching ID checked; not all trait paths played','message IDs',f'{tr.get(100+i,b"").decode("cp1251","replace")}; RU {100+i},{200+i}; EN present={set((100+i,200+i)) <= set(a for a,_,_ in msgs(dat("text/english/game/trait.msg")))}')
 gv=len(re.findall(rb'^\s*\w+\s*:=',dat('data/vault13.gam'),re.M))
 mapdata=dat('data/maps.txt');blocks=re.split(rb'^\s*\[Map\s+(\d+)\]\s*$',mapdata,flags=re.M|re.I)
 for q,b in zip(blocks[1::2],blocks[2::2]):
  mt=re.search(rb'^\s*map_name\s*=\s*([^;\s]+)',b,re.M|re.I);k='maps/'+mt[1].decode().lower()+'.map'
  rr('MAP-'+q.decode(),'map descriptor','data/maps.txt','available referenced MAP','','resolve VFS exact',f'{k}: '+(v[k][0].name if k in v else 'absent; reachability unproven'),'code' if k in v else 'needs_reachability')
 locations={l:set(i for i,_,_ in msgs(dat('text/'+l+'/game/map.msg'))) for l in ['russian','english']};descs={l:set(i for i,_,_ in msgs(dat('text/'+l+'/game/quests.msg'))) for l in locations}
 for j,m in enumerate(re.finditer(rb'^\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)',dat('data/quests.txt'),re.M)):
  a=tuple(int(x) for x in m.groups());ok=0<=a[2]<gv and all(a[0] in locations[l] and a[1] in descs[l] for l in locations)
  rr('QUEST-%03d'%j,'quest registry','data/quests.txt','index and both language references','map.msg, quests.msg, vault13.gam','field join; no scripted reachability',f'place,msg,GVAR,show,done={a}; {ok}','code' if ok else 'missing_reference')
 for k,x in v.items():
  if not re.fullmatch(r'text/(russian|english)/(dialog(_female)?|game)/[^/]+\.msg',k):continue
  b=read(x);recs=msgs(b); ids=collections.Counter(i for i,_,_ in recs);dup=sum(n-1 for n in ids.values() if n>1)
  row(profile+'-MSG-'+k,'message asset',str(x[0]),'index and braces not translation quality',profile,'active data',k,sha(b),'game message parser','full target payload; binary triplet regex',f'Entries={len(recs)}, repeated IDs={dup}, balanced braces={b.count(b"{")==b.count(b"}")}; no runtime assertion','code' if len(recs)>0 else 'needs_review')
 if g==G:
  for pid,lim in [(627,4),(628,4),(612,1),(620,2),(53,2),(87,2),(110,1),(259,2)]:
   k='proto/items/%08d.pro'%pid;b=dat(k);v17=struct.unpack_from('>17i',b,57)
   rr('DRUG-'+str(pid),'drug',k,'queue count is not dose count','drugs.ini NumEffects '+str(lim),'PRO subtype2; BE32 @57; conditional queue model',f'stat={v17[:3]}, instant={v17[3:6]}, t1={v17[6]}, d1={v17[7:10]}, t2={v17[10]}, d2={v17[11:14]}, addiction={v17[14:]}; if both queues active re-dose allowed only when count<{lim}')
 for k in ['scripts/gl_rpg26.int','scripts/gl_status_bleeding.int','scripts/gl_throwing_bonus.int','scripts/gl_pbs_sneak_attack.int','scripts/gl_pbs_sneak_knockout.int']:
  if k not in v:continue
  rr('PROC-'+k.split('/')[-1],'custom behavior',k,'procedure map for cross-review','hooks read actual bytes','INT 42/N/24, BE',str({x:hex(y) for x,y in procs(dat(k)).items()}))
assert len(rows)==len(set(r['stable_id'] for r in rows))
mem=io.StringIO(newline='');w=csv.DictWriter(mem,fieldnames=fields);w.writeheader();w.writerows(rows);data=mem.getvalue().encode('utf-8-sig')
target=OUT/'coverage_rpg.csv'
if target.exists():
 assert target.read_bytes()==data,'existing report differs; not overwritten'
else:
 with target.open('xb') as f:f.write(data)
print('Rows',len(rows),'bytes',len(data),'sha256',sha(data),'categories',collections.Counter(x['category'] for x in rows))

