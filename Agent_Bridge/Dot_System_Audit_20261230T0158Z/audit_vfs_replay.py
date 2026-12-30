"""Static audit 2026-12-30. Read-only game/repo. Python 3.13 stdlib. Writes a CSV only with --emit (own audit directory)."""
from pathlib import Path
import re, os, sys, json, csv, hashlib, struct, zlib, itertools, collections, argparse
P=Path(r'E:/FALLOUT Ult pjt')
G=Path(r'E:/Games/Fallout2_Ultimate')
OUT=Path(__file__).resolve().parent
A=argparse.ArgumentParser();A.add_argument('--emit', action='store_true');A.add_argument('--resource', default='');args=A.parse_args()
assert OUT.parent==P/'Agent_Bridge' and OUT.name.startswith('Dot_System_Audit_')
rows=[]
cols='stable_id category source promise profile mode active_file sha256 dependencies method evidence status finding_id'.split()
def row(*a): assert len(a)==len(cols); rows.append(a)
def sha(b):return hashlib.sha256(b).hexdigest()
def shaf(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def txt(f):
 b=f.read_bytes()
 for codec in ('utf-8-sig','cp1251','latin1'):
  try:return b.decode(codec)
  except UnicodeError:pass
def clean(s):return s.lower().replace('/','\\')
def skip(x):return any(k.lower() in ('savegame','uwe_analytics','backups','.git','__pycache__') for k in x.parts)
def ini(path):
 out={};sec=''
 if path.exists():
  for l in txt(path).splitlines():
   l=l.split(';',1)[0].strip()
   if l.startswith('['):sec=l.strip('[]').lower()
   elif '=' in l and not l.startswith('#'):
    k,v=l.split('=',1);out[sec,k.strip().lower()]=v.strip()
 return out
def dat2(f):
 size=f.stat().st_size
 with f.open('rb') as s:
  s.seek(-8,2);tree,total=struct.unpack('<II',s.read(8));assert size==total and 4<=tree<=size-8,(f,size,total,tree)
  end=size-tree-8;s.seek(end);index=s.read(tree); n,=struct.unpack_from('<I',index);i=4; table={};intervals=[];previous=''
  for j in range(n):
   z,=struct.unpack_from('<I',index,i);i+=4
   assert 0<z<=259
   k=clean(index[i:i+z].decode('ascii')); i+=z;flag,raw,pak,off=struct.unpack_from('<BIII',index,i);i+=13
   assert k>previous and not any(y in ('','.','..') for y in k.split('\\')) and ':' not in k and flag in (1,0) and off+pak<=end and ((flag and pak) or pak==raw),(f,j,k)
   previous=k;table[k]=(off,pak,raw,flag)
   if pak:intervals.append((off,off+pak))
  assert i==tree and len(table)==n
  ordered=sorted(intervals);assert all(a[1]<=b[0] for a,b in zip(ordered,ordered[1:]))
  for k,(off,pak,raw,flag) in sorted(table.items(),key=lambda x:x[1][0]):
   assert max(pak,raw)<256*1024**2
   s.seek(off);buff=s.read(pak);assert len(buff)==pak
   if flag:
    dec=zlib.decompressobj();buff=dec.decompress(buff,raw+1);assert dec.eof and not dec.unconsumed_tail and not dec.unused_data
   assert len(buff)==raw
   yield k,sha(buff),raw
def loose(d):
 for parent,dirs,names in os.walk(d,followlinks=False):
  base=Path(parent);dirs[:]=sorted([nm for nm in dirs if not skip(base/nm) and not (base/nm).is_junction() and not (base/nm).is_symlink()])
  for n in sorted(names):
   f=base/n
   if skip(f) or f.is_symlink() or f.suffix.lower()=='.sav' or n.lower() in ('automap.db','worldmap.dat'):continue
   yield clean(str(f.relative_to(d))),shaf(f),f.stat().st_size
compiled=collections.defaultdict(list); ssl=collections.defaultdict(list)
for dr in ('tools','mods','standalone_mods','scripts','profile_overrides','data','sfall'):
 for f in (P/dr).rglob('*'):
  if f.is_file() and f.suffix.lower() in ('.ssl','.int') and not skip(f):
   (compiled if f.suffix.lower()=='.int' else ssl)[f.stem.lower()].append(f)
statsall={};active_by_file=collections.defaultdict(list); filenames=collections.defaultdict(list); before={}
for pr in ('Gameplay','HD'):
 d=G/('Fallout2_'+pr);cfg=ini(d/'fallout2.cfg'); dd=ini(d/'ddraw.ini'); hr=ini(d/'f2_res.ini');orderpath=d/'mods/mods_order.txt'
 order=[l.split(';')[0].strip() for l in txt(orderpath).splitlines() if l.split(';')[0].strip()]
 assert len(order)==len(set(map(clean,order))); assert dd.get(('misc','dataloadorderpatch'),'1')=='1';assert dd.get(('misc','patchfile'),'patch%03d.dat').lower()=='patch%03d.dat'
 layers=[d/cfg.get(('system','master_dat'),'master.dat')]
 if dd.get(('main','hiresmode'),'0')=='1':
  for k in ('f2_res_dat','f2_res_patches'):
   v=hr.get(('main',k),cfg.get(('system',k),''))
   if v and not (k.endswith('patches') and clean(v).rstrip('\\') in [clean(cfg.get(('system',i),'data')).rstrip('\\') for i in ('master_patches','critter_patches')]):layers.append(d/v)
 layers.extend([d/cfg.get(('system','critter_dat'),'critter.dat'),d/'sfall.dat']); layers.extend(sorted(d.glob('patch[0-9][0-9][0-9].dat')))
 for i in range(100):
  v=dd.get(('extrapatches','patchfile'+str(i)));layers.extend([d/v] if v else [])
 layers.extend([d/'mods'/o for o in order]);layers.extend([d/x for x in dict.fromkeys(cfg.get(('system',i),'data').rstrip('\\').lower() for i in ('critter_patches','master_patches'))]); assert len(layers)==len(set(layers))
 V=collections.defaultdict(list); stats={}; layerhash={}; count=0; rawtotal=0
 for n,f in enumerate(layers):
  lab=f.relative_to(d).as_posix().lower(); isdir=f.is_dir(); assert isdir or f.is_file(),f
  stamp=(f.stat().st_size,f.stat().st_mtime_ns);before[str(f)]=stamp
  records=sorted(loose(f) if isdir else dat2(f));dh=sha('\n'.join(k+' '+h for k,h,size in records).encode()) if isdir else shaf(f)
  assert stamp==(f.stat().st_size,f.stat().st_mtime_ns),('CHANGED',f)
  layerhash[lab]=dh;stats[lab]=len(records);count+=len(records)
  for k,h,size in records:V[k].append((lab,h,size));rawtotal+=size
  row('LAYER:'+pr+':'+lab,'layer',str(orderpath) if f.name.lower() in map(str.lower,order) else str(d/'fallout2.cfg')+' / ddraw.ini','VFS layer',pr,'classic sFall',str(f),dh,'priority '+str(n+1),'strict DAT2 + full zlib sizes and overlaps' if not isdir else 'tree SHA256 of sorted key SHA256, excludes runtime saves',str(len(records))+' resources','verified bytes; game not run','')
  active_by_file[f.name.lower()].append((pr,lab,dh))
 for f in (d/'mods').glob('*.dat'):
  if f not in layers:
   dh=shaf(f) if f.is_file() else '';row('OFF:'+pr+':'+f.name.lower(),'unselected layer',str(orderpath),'physical candidate, not selected',pr,'current order',str(f),dh,'','case-insensitive active layer list','not loaded by this order (other operating modes not inferred)','installed but unselected','')
 for f in list(d.glob('*.dll'))+list(d.glob('*.exe'))+list(d.glob('*.off'))+list(d.glob('*.ini'))+[d/'fallout2.cfg',orderpath]+list((d/'mods').glob('*.ini'))+list((d/'sfall').rglob('*.dll')):
  if not f.is_file() or skip(f):continue
  name=f.relative_to(d).as_posix().lower();dh=shaf(f); before[str(f)]=(f.stat().st_size,f.stat().st_mtime_ns)
  row('PHYS:'+pr+':'+name,'binary/config',str(f),'physical component; presence alone not activation',pr,'current disk',str(f),dh,'','file SHA256',str(f.stat().st_size)+' bytes','bytes verified; runtime not inferred','');active_by_file[f.name.lower()].append((pr,name,dh))
 types=collections.Counter();duptypes=collections.Counter();diffs=collections.Counter();same=0;ixes=0; matches=0; sourcecount=0
 for k,con in sorted(V.items()):
  ext=Path(k).suffix.lower(); types[ext]+=1;lab,kh,size=con[-1]; chain=' > '.join(x[0] for x in con); tags=[x[1] for x in con]; left='; '.join(x[0]+':'+x[1][:12] for x in con[:-1])
  bn=k.split('\\')[-1];filenames[bn].append((pr,lab+'::'+k,kh)); hm=(len(set(tags))>1)
  if len(con)>1:
   duptypes[ext]+=1; same+=(not hm);diffs[ext]+=hm
   row('OVR:'+pr+':'+k,'resource override',chain,'higher-priority content wins',pr,'classic sFall',lab+'::'+k,kh,chain,'normalize case; byte comparison all providers',('changed: ' if hm else 'identical payloads: ')+left,('precedence verified, intent not proved' if hm else 'identical duplicate'),'')
  if ext=='.int' and k.startswith('scripts\\'):
   stem=bn[:-4];alts=compiled.get(stem,[]); ss=ssl.get(stem,[]);eq=[f for f in alts if shaf(f)==kh]
   ixes+=1;matches+=bool(eq);sourcecount+=bool(ss)
   row('INT:'+pr+':'+k,'active script',lab,'winning compiled script',pr,'classic sFall',lab+'::'+k,kh,chain,'compare separate compiled artifacts bytewise; SSL name is not build proof',str(size)+' B; identical INT: '+', '.join(str(f.relative_to(P)) for f in eq)+'; SSL candidates: '+', '.join(str(f.relative_to(P)) for f in ss),'compiled bytes match' if eq else ('named source only' if ss else 'winning binary; source absent from searched roots'),'')
 if args.resource:
  print(pr,'QUERY',args.resource,V.get(clean(args.resource)))
 print('PROFILE',pr,'layers',len(layers),'mods',len(order),'payloads',count,'uncompressed bytes sum',rawtotal,'unique',len(V),'collisions',sum(duptypes.values()),'identical',same,'different',sum(diffs.values()),'scripts',ixes,'exact local compiled',matches,'source candidate',sourcecount,'types',types.most_common(14),'final',list(stats.items())[-5:])
 statsall[pr]=[len(V),len(layers),dict(types),dict(duptypes),dict(diffs)]
# Reconcile historic labels against standalone runtime resources. A match is not semantic proof.
H=collections.defaultdict(list); histfiles=[P/s for s in ('PATCHES_REGISTRY.md','NEXT_PATCH.md','MASTER_CHANGELOG.md','Fallout.md','CHANGELOG_2026.txt','IDEAS_BACKLOG.md','Docs/PATCH_ARCHIVE.md','Docs/PATCH_INPUTS.json','Docs/PATCH_INPUTS_1_1_4.json','Docs/PATCH_INPUTS_1_1_4_DRAFT.json','Docs/UWE_114_REPAIRS_RU.md','Docs/UWE_115_SYSTEMS_RU.md','Docs/UWE_115_QUESTS_RU.md')]
histfiles+=sorted((P/'Agent_Bridge').glob('turn_*.md'))+sorted((P/'Docs/_archive_unused').rglob('FALLOUT_SYNC_LOG*.md'))
pat=re.compile(r'(?<![A-Z0-9])FIX[-_ ]?(\d{1,3})([A-Z]?\b(?:[-_][A-Z][A-Z0-9]{0,16})*|R\d+)(?:\s+((?:REV|R)\.?\d+)\b)?',re.I|re.ASCII)
relevant=re.compile(r'(?i)[a-z0-9][a-z0-9_.-]*\.(?:int|ssl|dat|pro|exe|dll|ini|cfg|js|json|map|msg)\b')
for doc in dict.fromkeys(histfiles):
 if not doc.exists():continue
 for ln,line in enumerate(txt(doc).splitlines(),1):
  for m in pat.finditer(line):
   nn,sub,rev=m.groups();sub=(sub or '').upper().replace('_','-')
   if rev:sub+='-'+rev.upper()
   id='FIX-'+str(int(nn)).zfill(2)+sub
   H[id].append((doc.relative_to(P).as_posix(),ln,line, bool(re.search(r'^\|\s*\**'+re.escape(m[0])+r'\**\s*\|',line,re.I))))
for id,refs in sorted(H.items()):
 primary=sorted(refs,key=lambda r:(0 if r[3] and r[0]=='PATCHES_REGISTRY.md' else 1 if r[3] and r[0]=='NEXT_PATCH.md' else 2 if r[2].startswith('#') else 3,r[1]))
 origin,ln,s,tag=primary[0]
 pk=s.strip('|').split('|'); title=pk[1].strip().strip('*')[:170] if len(pk)>=4 and tag else s[:175]
 targets=set(); holders=set(); more=set()
 # Prefer columns for actual changed scripts; keep same-line co-mentions as candidates, not attribution.
 for src,li,l,isrow in primary[:8]:
  if not (isrow or src==origin and li==ln):continue
  for n in relevant.findall(l):
   key=n.lower();key=key[:-4]+'.int' if key.endswith('.ssl') else key
   if key in active_by_file:holders.update(active_by_file[key])
   if key in filenames:targets.update(filenames[key])
 links=sorted(targets or holders)
 ev='; '.join(f'{r[0]}:{r[1]}' for r in dict.fromkeys((a,b) for a,b,_,__ in refs))
 srcs='; '.join(x[0]+':'+x[1]+'@'+x[2][:12] for x in links[:20]); tags_txt=sorted({r[2].split('|')[2].strip() for r in primary if r[0]=='NEXT_PATCH.md' and r[3] and len(r[2].split('|'))>=5})
 status='documented; matching named payload(s); behavior not inferred' if links else 'documented; no unambiguous active payload mapped'
 if 'DRAFT' in id:status='draft / not counted as active'
 row('HIST:'+id,'FIX/revision',origin+':'+str(ln),title,';'.join(sorted({x[0] for x in links})) or 'unresolved','history / not active by default',srcs,links[0][2] if len(links)==1 else '',', '.join(tags_txt),'indexed exact tokens; name linkage, not proof of implementation',ev,status,'')
# Find the owning heading and its body, to avoid losing late revisions documented as paragraphs.
sections={}
for doc in (P/'PATCHES_REGISTRY.md',P/'MASTER_CHANGELOG.md',P/'NEXT_PATCH.md'):
 lines=txt(doc).splitlines()
 for i,l in enumerate(lines):
  if not(l.startswith('#') or l.startswith('|')):continue
  if l.startswith('|') and not re.search(r'^\|\s*\**FIX',l,re.I):continue
  m=pat.search(l)
  if not m:continue
  n,suf,rev=m.groups(); id='FIX-'+str(int(n)).zfill(2)+(suf or '').upper().replace('_','-')+(('-'+rev.upper()) if rev else '')
  block=[l]
  if l.startswith('#'):
   for x in lines[i+1:]:
    if x.startswith('#') or len(block)>100:break
    block.append(x)
  sections.setdefault(id,[]).append((doc.name,i+1,'\n'.join(block)))
for idx,rr in enumerate(rows):
 if rr[1]!='FIX/revision':continue
 rr=list(rr);id=rr[0][5:];headers=sections.get(id,[]); htargets=set(); hholders=set();pathmatches=set();unselected=set()
 for src,i,raw in headers:
  for tok in relevant.findall(raw):
   key=tok.lower();key=key[:-4]+'.int' if key.endswith('.ssl') else key
   if key in filenames:htargets.update(filenames[key])
   if key in active_by_file:hholders.update(active_by_file[key])
   if key.endswith('.dat'):
    for pr in ('Gameplay','HD'):
     candidate=G/('Fallout2_'+pr)/'mods'/key
     if candidate.exists() and not any(rrp[0]==pr for rrp in active_by_file.get(key,[])):unselected.add(pr+':'+key)
  for ref in re.findall(r'[\w./\\-]+\.(?:py|js|iss|html|json|ssl|h|md)\b',raw,re.I):
   rel=ref.strip('/\\').replace('\\','/');f=P/rel
   if not any(w in rel.lower() for w in ('key','secret','password','token','credential','.git/','..','\\')) and f.is_file() and f.resolve().is_relative_to(P):pathmatches.add((rel,shaf(f)))
 # Link every explicitly tagged input of the expanded current candidate, retain checksum differences.
 current=json.loads((P/'Docs/PATCH_INPUTS_1_1_4.json').read_bytes())['inputs']
 tagged=[(k,v[1]) for k,v in current.items() if v[0]==id and v[1] and not skip(Path(k))]
 tagtext=''
 if tagged:
  verified=0
  for k,h in tagged:
   fp=G/k
   if fp.is_file() and shaf(fp)==h:verified+=1
  tagtext=f' | input map: {verified}/{len(tagged)} tagged target hashes match live.'
 new=sorted(htargets or hholders); refs='; '.join(a+':'+b+'@'+c[:12] for a,b,c in new[:20])
 if new:
  rr[6]=refs;rr[4]=';'.join(sorted({a for a,b,c in new}));rr[7]=new[0][2] if len(new)==1 else '';rr[11]='component linked by owning section; bytes verified, behavior not inferred'
 elif pathmatches:
  rr[6]='; '.join(a+'@'+b[:12] for a,b in sorted(pathmatches)[:12]);rr[7]=next(iter(pathmatches))[1] if len(pathmatches)==1 else '';rr[11]='project-side evidence only; installed effect not inferred'
 if unselected:rr[10]+=' | physically present, unselected in current order: '+', '.join(sorted(unselected)); rr[11]+='; unselected layer(s)'
 if headers:rr[10]+=' | sections: '+', '.join(a+':'+str(b) for a,b,s in headers[:12])
 if tagged:rr[10]+=tagtext
 rows[idx]=tuple(rr)

numbered={int(x[4:].split('-')[0].rstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ')) for x in H if x[4:].split('-')[0].rstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ').isdigit()}; gaps=sorted(set(range(1,max(numbered)+1))-numbered)
print('HISTORY',len(H),'distinct normalized labels;',len(numbered),'base numbers; absent=',gaps)
for n in gaps:row('GAP:FIX-'+str(n).zfill(2),'history gap','listed journals','number not found in scanned sources','unknown','historical','','','','regex exact numeric','number skipped in examined evidence; no claim of defect','no source','')
# Trace explicitly marked non-numbered registry rows, board IDs, player changelog entries and file-level contracts.
for doc in [P/'PATCHES_REGISTRY.md',P/'NEXT_PATCH.md',P/'CHANGELOG_2026.txt']:
 for ln,l in enumerate(txt(doc).splitlines(),1):
  if pat.search(l) or not l.strip():continue
  t=l.strip().strip('|').split('|')[0].strip('* ').strip()
  marked=(l.startswith('|') and bool(re.match(r'^[A-Z][A-Z0-9_-]{2,}(?:\s+r\d+)?$',t))) or (doc.name=='CHANGELOG_2026.txt' and (l.lstrip().startswith(('- ','* ','\u2022 ')) or re.match(r'^\s*\d+[.)]\s',l)))
  if marked:
   row('UNNUMBERED:'+doc.name+':'+str(ln),'unnumbered record',doc.name+':'+str(ln),l.strip()[:250],'unresolved','documented','','','','explicit row/bullet; no automatic equivalence to current code','trace across release history; candidates, not independent implemented features','historical statement; behavior unverified','')
print('READ_STABLE',sum((Path(path).stat().st_size,Path(path).stat().st_mtime_ns)==s for path,s in before.items()),'/',len(before),'metadata only; payload SHA attached at read')
print('BY_CATEGORY',collections.Counter(x[1] for x in rows))
assert len(rows)==len(set(r[0] for r in rows)),[k for k,v in collections.Counter(r[0] for r in rows).items() if v>1][:5]
if args.emit:
 with (OUT/'coverage_vfs.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(cols);w.writerows(rows)
 print('CSV',len(rows),shaf(OUT/'coverage_vfs.csv'))
