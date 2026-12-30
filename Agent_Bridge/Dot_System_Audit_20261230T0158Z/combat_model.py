"""UWE read-only audit. Python 3 standard library. No network, UI or file writes.
Usage: py -3 -I -B combat_model.py [--root DIR] [--game DIR] [--mode summary|catalog]
Deterministic conditional model; no RNG, seed or game launch. CSV/JSON to stdout.
RPU+EcCo and RPU reference are extracted data + CE comparison math, NOT engine traces.
"""
from pathlib import Path
import struct,zlib,hashlib,collections,re,json,os,csv,sys,argparse,configparser,math
cli=argparse.ArgumentParser()
cli.add_argument('--root',default='E:/FALLOUT Ult pjt')
cli.add_argument('--game',default='E:/Games/Fallout2_Ultimate/Fallout2_Gameplay')
cli.add_argument('--mode',choices=('summary','catalog'),default='summary')
args=cli.parse_args(); r=Path(args.root);g=Path(args.game)
def sha(b):return hashlib.sha256(b).hexdigest()
def index(p):
 with p.open('rb') as f:
  f.seek(-8,2);tr,total=struct.unpack('<II',f.read(8));f.seek(-8-tr,2);tail=f.read(tr)
 n=struct.unpack_from('<I',tail)[0];o=4;d={}
 for _ in range(n):
  ln=struct.unpack_from('<I',tail,o)[0];o+=4;s=tail[o:o+ln].decode('latin1').replace('\\','/').lower();o+=ln;v=struct.unpack_from('<BIII',tail,o);o+=13;d[s]=v
 return d
def wanted(k):return k.startswith('proto/items/') or k in ('scripts/gl_combat_ballistics.int','scripts/gl_pbs_apcost.int','scripts/gl_ammocost_mod.int','scripts/gl_party_equip.int')
def layer(p):
 if p.is_file():
  d=index(p);out={}
  with p.open('rb') as f:
   for k,(c,n,m,o) in d.items():
    if wanted(k):
     f.seek(o);v=f.read(m);v=zlib.decompress(v) if c else v;assert len(v)==n;out[k]=(v,p.name)
  return out
 out={};pr=p/'proto/items';sc=p/'scripts'
 if pr.is_dir():out.update({str(q.relative_to(p)).replace('\\','/').lower():(q.read_bytes(),p.name) for q in pr.iterdir() if q.is_file()})
 if sc.is_dir():
  for q in sc.glob('gl*.int'):
   k='scripts/'+q.name.lower()
   if wanted(k):out[k]=(q.read_bytes(),p.name)
 return out
def iv(b,i):return struct.unpack_from('>i',b,i)[0]
def extract(v):
 items={}
 for line in v['proto/items/items.lst'][0].decode('latin1').splitlines():
  if not line.strip():continue
  name=line.strip().split()[0].lower();k='proto/items/'+name
  if k not in v:continue
  b,src=v[k]
  if len(b)>=77:items[iv(b,0)]=(b,src,k)
 return items
def tag(b,pid,mode,slot):
 flags=iv(b,24);dt=iv(b,69);anim=iv(b,57);cal=iv(b,109);perk=iv(b,101)
 if (flags & 0x08000000) or iv(b,73+4*slot)<=0 or not mode:return 'inactive'
 if mode==7:return 'burst'
 if mode==8:return 'stream'
 if mode>8:return 'special'
 if dt in (2,5,6):return 'fire/EMP/explosion'
 if mode==5:return 'throw' if dt==0 and pid not in (79,205,365,583) else 'special-throw'
 if mode<5:return 'melee'
 if pid in (498,531):return 'embedded'
 if cal==11:return 'buck/slug'
 if pid==350:return 'bozar'
 if flags&256:return 'heavy'
 if pid in (143,287) and perk==64:return 'scope'
 if pid in (352,391):return 'long'
 if pid in (22,241):return 'hand'
 if pid==283 or anim==6:return 'smg'
 if anim==5 and not flags&512:return 'hand'
 if anim in (7,8,13):return 'long'
 if pid in (574,576):return 'melee'
 return 'unknown'
mod_order=[s.split(';')[0].strip() for s in (g/'mods/mods_order.txt').read_bytes().decode('utf-8-sig','replace').splitlines() if s.split(';')[0].strip()]
base=layer(g/'master.dat');base.update(layer(g/'CRITTER.DAT'))
v=dict(base);v.update(layer(g/'mods/rpu.dat'));rpu=extract(v)
v.update(layer(g/'mods/rpu_y_ecco.dat'));ecco=extract(v)
vu=dict(base)
for p in [g/'sfall.dat',*sorted(g.glob('patch*.dat')),g/'DATA',*(g/'mods'/s for s in mod_order)]:vu.update(layer(p))
uwe=extract(vu); w=[]
for pid,(b,src,k) in sorted(uwe.items()):
 if len(b)<121 or iv(b,32)!=3:continue
 for slot in (0,1):
  mode=(iv(b,24)>>(slot*4))&15
  if slot and not mode:continue
  t=tag(b,pid,mode,slot)
  w.append((pid,slot+1,mode,t,iv(b,73+4*slot),iv(b,89+4*slot),iv(b,105),iv(b,117),iv(b,113),iv(b,69),int(pid in rpu),int(pid in ecco),src,k,sha(b)))
if args.mode=='catalog':
 out=csv.writer(sys.stdout,lineterminator='\n');out.writerow(('pid','slot','mode','handler_family','range','ap','burst_units','capacity','default_ammo','dmg_type','rpu_has_pid','ecco_has_pid','uwe_source','resource','uwe_pro_sha256'));out.writerows(w);sys.exit()
D=[1,5,9,13,17,25,33,41,50];S=[1,50,80,90,130,160,190,210,250,300];G=[24,40,59,68,100,109,115,118,123,126]
def interp(x,X,Y):
 if x<=X[0]:return Y[0]
 for a,b,y,z in zip(X,X[1:],Y,Y[1:]):
  if x<=b:return (2*y*(b-a)+2*(x-a)*(z-y)+b-a)//(2*(b-a))
 return Y[-1]
def cl(x,l,h):return max(l,min(h,x))
def procs(b):
 n=struct.unpack_from('>I',b,42)[0];base=46+24*n
 out={}
 for i in range(n):
  nameoff,flags,_,__,off,argc=struct.unpack_from('>6I',b,46+24*i)
  start=base+nameoff;name=b[start:b.index(0,start)].decode('ascii','replace');out[name]=off
 end=sorted(set(out.values())|{len(b)})
 return {name:(o,next((j for j in end if j>o),len(b))) for name,o in out.items()}
cb=r/'standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl';ss=cb.read_bytes().decode('utf-8-sig','replace')
roles={k.lower():list(map(int,re.findall(r'\d+',v))) for k,v in re.findall(r'v32_add_prof\(V32_R_([A-Z]+),\s*\[([^\]]+)\]',ss)}
assert len(roles)==10
live=vu['scripts/gl_combat_ballistics.int'][0];ps=procs(live)
# Validate the actual compiler's push-immediate streams for array initializers
# against verified profile tables (no implicit claim of full SSL/INT equality).
def imm(body):
 out=[]
 for m in re.finditer(rb'\xc0\x01....',body,re.S):out.append(struct.unpack_from('>i',body,m.start()+2)[0])
 return out
a,z=ps['v32_init'];vals=imm(live[a:z])
def inits(X):
 needle=[n for i,v in enumerate(X) for n in (i,v)]
 return any(vals[j:j+len(needle)]==needle for j in range(len(vals)))
pins={'distance':inits(D),'skills':inits(S),'gain':inits(G),**{k:inits(v) for k,v in roles.items()}}
assert all(pins.values()),pins
cfg=configparser.ConfigParser(interpolation=None,inline_comment_prefixes=(';',)); cfg.read(g/'ecco_config/combat.ini',encoding='utf8')
armor_ac=15
def native(b,ammo,sk,pe,d,st,stage,zone='eyes',ag_gap=0,light=0,prot='RPU',actor='player'):
 f=iv(b,101);mode=iv(b,24)&15; melee=mode<5;anim=iv(b,57);P=pe
 far=0 if melee else (-4*(d+8) if f==64 and d<8 else min(8*P,4*({58:4,64:5}.get(f,2)*(P-(2 if actor=='player' else 0))-d)))
 pen={'eyes':60,'head':40,'torso':0}[zone]//(2 if melee else 1);am=iv(ammo,65) if ammo else 0
 raw=sk+far+20*(f==59)-max(0,armor_ac+am)+40*(stage!='stand')-pen-20*max(0,iv(b,85)-st)-light+20*(actor=='hostileHard')
 return raw,far,pen
def eyes(db,pid,sk,pe,d,state,st=8,prot='UWE',cover=0,light=0,gap=0):
 if pid not in db:return None
 b=db[pid][0];rge=iv(b,73); f=iv(b,101); ammo=db.get(iv(b,113)); ammo=ammo[0] if ammo else None; mode=iv(b,24)&15; role=tag(b,pid,mode,0); role=('slug' if iv(b,113)==614 else 'buck') if role=='buck/slug' else role
 if d>rge:return None
 raw,far,pen=native(b,ammo,sk,pe,d,st,state,light=light,prot=prot)
 if prot!='UWE':
  near=-30*(d==1 and iv(b,57) in (7,8,9,10,13) and pid not in (385,11,400)) if prot=='EcCo' else 0
  return cl(raw+near,0,95)
 if role not in roles:return None
 melee=mode<5
 if mode==5 and d>3*min(10,st):return 0
 if f==64 and d<=16 and not melee:
  low=8*max(0,pe-7);top=8*pe;mid=min(top,low+16)
  ramp=low+2*(d-1) if d<=9 else mid+((top-mid)*(d-9)+3)//7
  raw+=min(ramp,min(8*pe,4*(5*(pe-2)-d)))-far
 gain=interp(sk,S,G);fac=100 if melee else cl(100+min(8*(pe-8),5*(pe-8)),44,110)
 b0=(interp(d,D,roles[role])*gain*fac+5000)//10000
 if role in ('long','heavy','bozar') and d>=18:b0+=(cl(sk-130,0,120)*cl((d-16)//2,0,12)+60)//120
 b0=min(82,b0); kd=state=='KD';ko=state=='KO';rawz=raw+cl(gap,-4,4)+((pen*max(0,11-d))//15 if ko else 0)+((pen*max(0,7-d))//24-24 if kd else 0)
 top={'melee':94,'throw':87,'hand':92,'smg':90,'buck':90,'slug':89,'long':87,'scope':86,'heavy':85,'bozar':85}[role]
 near=top-max(0,130-sk)*2//5+min(4,max(0,sk-130)//20);ts=min(15,d-1);finish=near-((4*ts+1)//3 if role=='scope' else 2*ts if role in ('long','bozar','heavy') else 3*ts)-3*max(0,d-16)
 eye=max(finish,b0+max(5,22-d//2)) if ko else max(near-31-3*(d-1),b0+max(3,12-d//3)) if kd else b0
 if role=='scope' and (d>=16 or ko):
  anchors=[]
  for x,ex,k0,k1,j in [(52,0,14,0,7),(46,5,13,2,4),(33,14,12,7,3),(12,28,15,14,3),(3,31,12,17,3)]:
   u=min(82,((x*gain*17+10*ex*cl(sk-130,0,170))*fac+85000)//170000)
   u=min(82,u+k0+(k1*cl(sk-130,0,60)+30)//60) if ko else u+j if kd else u
   anchors.append(min(anchors[-1],u) if anchors else u)
  X=[16,24,30,40,50];ee=anchors[0]
  for a,h,x,y in zip(X,X[1:],anchors,anchors[1:]):
   if d<=a:break
   ee=x-((x-y)*(min(d,h)-a)+(h-a)//2)//(h-a)
   if d<=h:break
  eye=max(finish,ee) if ko else ee
 lim={'hand':21,'smg':21,'heavy':32,'bozar':40,'buck':18}.get(role)
 if lim:eye=min(eye,1+4*max(0,lim-d)+(5 if ko else 2 if kd else 0))
 armor=max(0,armor_ac+(iv(ammo,65) if ammo else 0));cap=eye-(light+max(0,armor-15))//3
 amp,span={'long':(12,4),'scope':(20,8),'heavy':(26,5),'bozar':(30,8)}.get(role,(0,1))
 if pid in (283,352,391):amp,span=12,4
 h=0 if ko else amp*max(0,span+1-d)//span
 def cv(val,c):return val-max(0,min(c,val//3,val-15)) if role not in ('melee','throw') else val
 hit=cv(cl(min(min(rawz,95)-h,cap),0,95),cover)
 # 2% fallback only if legal, visible and independent head/torso also possible.
 if hit<2 and cap>0:
  hp=40//(2 if melee else 1);hd=raw+pen-hp+cl(gap,-4,4)+(hp*max(0,11-d)//15 if ko else 0)+(hp*max(0,7-d)//24-24 if kd else 0)
  ha=16 if role=='scope' else amp;ht=0 if ko else ha*max(0,span+1-d)//span
  th=cv(cl(min(raw+pen,95)-ht,0,95),(2*cover+1)//3); hh=cv(cl(min(hd,95)-h,0,95),cover)
  hit=max(hit,min(2,(th+4)//5,cap,hh))
 return hit
trial=[]
for pid,d in [(8,5),(8,16),(143,5),(143,16),(143,30)]:
 for sk,pe in [(65,6),(130,8),(190,9)]:
  for state in ('stand','KD','KO'):
   trial.append([pid,d,sk,pe,state,*[eyes(db,pid,sk,pe,d,state,prot=pr) for db,pr in [(rpu,'RPU'),(ecco,'EcCo'),(uwe,'UWE')]]])
z=[x for x in trial if x[2:5]==[130,8,'stand']]
# Independent condition: same incoming engine raw and no map/third-party modifier.
scen=[]
for ap0,baseap,mag,cap,shots,reload,cons in [(8,8,2,6,4,2,1),(9,9,1,6,4,3,1),(10,9,0,6,4,3,1),(8,8,1,6,4,3,2),(10,10,6,10,5,4,3)]:
 def run(cost):
  left=mag; reserve=cap*2; pair=[];per=0
  for ap in (ap0-cost,baseap):
   ap+=per;n=0
   while ap>=0:
    if left>=cons and ap>=shots:ap-=shots;left-=cons;n+=1
    elif left<cons and ap>=reload and reserve>0 and left+reserve>=cons:
     u=min(cap-left,reserve);left+=u;reserve-=u;ap-=reload
    else:break
   per=min(2,ap);pair.append([n,ap])
  return pair
 stay,step=run(0),run(1);scen.append([ap0,baseap,mag,cap,shots,reload,cons,stay,step,int(step[0][0]>=stay[0][0] and sum(x[0] for x in step)>=sum(x[0] for x in stay))])
res={}
for k in [(8,5),(8,16),(143,5),(143,16),(143,30)]:
 pid,d=k
 for light in (0,10,25,40):
  for cov in (0,6,12,15):
   for state in ('stand','KD','KO'):
    for sk in (49,50,51,79,80,81,129,130,131,159,160,161,189,190,191):
     for pe in (6,8,9):
      h=eyes(uwe,pid,sk,pe,d,state,light=light,cover=cov);assert 0<=h<=95
      ky=(pid,d);xs=res.setdefault(ky,[0,100,0]);xs[0]+=1;xs[1]=min(xs[1],h);xs[2]=max(xs[2],h)
def pairs():return {f'{a}:{b}':v for (a,b),v in res.items()}
ver={p:sha((g/'mods'/p).read_bytes()) for p in ('combat_ballistics.dat','qa_ecCo_apcost_fix.dat','combat_ballistics.ini','party_equip.dat','status_hud_bleeding.dat','mods_order.txt')}
sq={str(i):cfg.getint('AMMOCOST',str(i)) for i in [118,401,24,406,15,233,396,397,399,407,648]}
def info(pid):
 b=uwe[pid][0];default=cfg.getint('RELOAD_COST',str(pid),fallback=cfg.getint('RELOAD_COST','Default'));f=iv(b,101)
 return [tag(b,pid,iv(b,24)&15,0),iv(b,73),iv(b,89),iv(b,117),sq.get(str(pid),1),default,f]
out={'scope':'player/direct/single, default ammo, human biped without injury, equal AG, ST8 AC15 daylight unless indicated; RPU and EcCo columns CE reference formulas, not live',
'weapons':len({k[0] for k in w}),'modes':len(w),'modeGroups':dict(collections.Counter(x[3] for x in w)),'sourcePins':ver,'activeInt':sha(live),'liveProcCount':len(ps),'binaryArraysMatched':pins,
'activeIntAnchors':{k:hex(ps[k][0]) for k in ('v32_compute_tohit','mt_hit','v32_init','r2_anchor','cb_class','cb_skill','cb_pro_range','cb_cover_dispatch','cb_ag16_collect_reserves','cb_ag16_sim_turn','cb_ag16_can_step_ap','try_companion_sidestep','combatturn_handler','joint_launcher','f193_damage','r2_scope')},
'realMass':pairs(),'shootingColumns':['PID','hex','skill','PE','state','RPU-reference','EcCo-reference','UWE-model'],'shooting':trial,
'shotDelay':[[pid,d,h,round((1-h/100)**3,5),round(100/h,3) if h else None] for pid,d,sk,pe,state,rr,ee,h in z],
'turnColumns':['APturn1','baseAP2','mag','capacity','shotAP','reloadAP','units','stay[shots,apleft]','step[shots,apleft]','admitted'],'turnExamples':scen,
'reloadOverrideCounts':dict(collections.Counter(cfg.getint('RELOAD_COST',str(i)) for i in cfg['RELOAD_COST'] if i.isdigit())),
'reloadPids':{str(pid):info(pid) for pid in (8,143,313,299,300,398,399,407) if pid in uwe},'condition':'Sorted file/input order; deterministic enumeration, no sampling or RNG; no game run. No extrapolation to UI legality, release or attribution of effects.',
'falloff10hp':{'buck':[10,(10*75+50)//100,(10*45+50)//100,(10*20+50)//100,(10*10+50)//100],'slug':[10,8,5,3],'dragon':[10,5,2]}}
# Whole applicable attack-mode panel: project slot selection into primary only for
# the surrogate (temporary bytes in RAM, never written); no synthetic native action.
# Unmodeled burst/stream/explosive/hidden entries stay explicit in --mode catalog.
costcal={}; matrix=collections.defaultdict(lambda:[0,0,95,0]); checks=0
for pid,slot,mode,family,rng,ap_,bq,cap,am,dt,hasR,hasE,src,k,sh in w:
 if family not in set(roles)|{'buck/slug'}:continue
 b0,path,key=uwe[pid];alt=bytearray(b0); flags=struct.unpack_from('>I',alt,24)[0];struct.pack_into('>I',alt,24,(flags&0xfffffff0)|mode)
 if slot==2:
  struct.pack_into('>i',alt,73,rng);struct.pack_into('>i',alt,89,ap_)
 db={**uwe,pid:(bytes(alt),path,key)}
 for sk,pe,st,agi in [(65,6,5,-2),(130,8,7,0),(190,9,8,2)]:
  for dst in sorted({1,min(5,rng),min(16,rng),rng}):
   for state in ('stand','KD','KO'):
    h=eyes(db,pid,sk,pe,dst,state,st=st,gap=agi);assert h is not None and 0<=h<=95
    v=matrix[family];v[0]+=1;v[1]+=bool(h);v[2]=min(v[2],h);v[3]=max(v[3],h)
out['wholeModePanel']={'rows':sum(k[3] in set(roles)|{'buck/slug'} for k in w),'trials':sum(x[0] for x in matrix.values()),'conditional':dict(matrix),'assumptions':'Dedupe 1,5,16,max distances per mode; three (skill,PE,ST,AGgap) panel profiles and stand/KD/KO. Loaded, not blocked, same elevation, no cover. Secondary attack data projected into primary data in model memory, not engine. Min/max not measured gameplay.'}
# Three-hit timed scenario. Exact expected paid actions for constant p under
# independent trials. Victory conditions on three damaging hits (not target HP).
# Include aimed AP +1; local carry cap=2 even for an empty pre-shot magazine.
def expected_turns(p,ap0,attack,magmax,reload,required=3):
 if p<=0:return None
 ap=ap0; turn=1; mag=magmax; q=[1.0]+[0.0]*(required-1);res=0
 for n in range(1,1501):
  if mag==0:
   if ap<reload:turn+=1;ap=ap0+min(2,ap)
   ap-=reload;mag=magmax
  if ap<attack:turn+=1;ap=ap0+min(2,ap)
  assert ap>=attack>0;ap-=attack;mag-=1
  res+=turn*q[-1]*p
  q=[q[0]*(1-p)]+[q[i]*(1-p)+q[i-1]*p for i in range(1,required)]
  if sum(q)<1e-10:break
 return round(res,4)
out['tacticalScenario']={'rule':'Only for identical successful hits, victory after 3 hits. Initial full magazine, single default round, no movement/enemy turns, 9 AP plus carry up to 2, no crit, interruptions, HP, armor or ammo scarcity. Different from measured TTK. Aimed attack=first-mode AP+1. Ammunition is expected number of shots, not all are lethal.','columns':['pid','distance','hit%','apCost','reloadCost','mag','expectedRoundsUsed','expectedPlayerTurns'],'rows':[]}
for pid,d,sk,pe,state,rr,ee,h in z:
 b=uwe[pid][0];attack=iv(b,89)+1;mag=iv(b,117);reload=cfg.getint('RELOAD_COST',str(pid),fallback=3)
 out['tacticalScenario']['rows'].append([pid,d,h,attack,reload,mag,round(300/h,3),expected_turns(h/100,9,attack,mag,reload)])
out['counterexample']={'pid399_407':'Two charge units required by INI; V32 gate lists selected energy PIDs and uses one for these melee weapons; independent of whether engine rejects actual action (not established).','rawRPU143':'RPU PRO perk58 long range and ammo34 vs EcCo/UWE perk64 scope and ammo363. Same PID, not same native gun configuration.'}
print(json.dumps(out,ensure_ascii=True,separators=(',',':')))

