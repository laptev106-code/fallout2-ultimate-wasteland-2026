from pathlib import Path as P
import struct,zlib,hashlib,subprocess
hashb=lambda x:hashlib.sha256(x).hexdigest()[:12]
def getdat(p,allfiles=False,targets=()):
 out={};names=[]
 with p.open('rb') as f:
  f.seek(-8,2); size,total=struct.unpack('<II',f.read(8));assert total==f.tell(),p
  f.seek(total-size-8); n=int.from_bytes(f.read(4),'little')
  for _ in range(n):
   name=f.read(int.from_bytes(f.read(4),'little')).decode('latin1').lower().replace('\\','/')
   flag,u,c,off=struct.unpack('<BIII',f.read(13));names.append(name)
   if not allfiles and name not in targets:continue
   at=f.tell();f.seek(off);raw=f.read(c if flag else u);f.seek(at)
   data=zlib.decompress(raw) if flag else raw
   assert len(data)==u;out[name]=data
  if allfiles:assert names==sorted(set(names)) and f.tell()==total-8,p
 return out
e=P('E:/Games/Fallout2_Ultimate/Fallout2_Gameplay')
def active(p):
 return [p/'mods'/s.strip() for s in (p/'mods/mods_order.txt').read_text('latin1').splitlines() if s.strip().lower().endswith('.dat') and not s.startswith(';')]

import csv,ast,math
import numpy as np
O=P(__file__).parent
ref='3a6e6a1c4cc9b48fb413f7f55d4e9e0a30a24294'
def git(name):
 return subprocess.check_output(['git','show',ref+':Agent_Bridge/Balance_Master_2026/Ballistics_Final_Arbitration/'+name]).decode('utf-8-sig')
def csvout(n,rows):
 with (O/(n+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerows(rows)
import warnings
warnings.filterwarnings('ignore',category=SyntaxWarning)
ag=ast.parse(git('arbitration_calc.py'))
def const(n):
 x=next(a.value for a in ag.body if isinstance(a,ast.Assign) and getattr(a.targets[0],'id',None)==n)
 if n=='WEAPONS':return [{p.arg:ast.literal_eval(p.value) for p in v.keywords} for v in x.elts]
 return ast.literal_eval(x)
W=const('WEAPONS');E=const('V3_E');H=const('V3_H');K=const('V3_KO_EXEC')
paths=[e/'master.dat',e/'critter.dat',e/'sfall.dat',*active(e),e/'data']
def read(keys):
 out={};src={}
 for p in paths:
  block=getdat(p,False,keys) if p.is_file() else {k:(p/k).read_bytes() for k in keys if (p/k).is_file()}
  out.update(block);src.update(dict.fromkeys(block,p.name))
 return out,src
lst=read({'proto/items/items.lst'})[0]['proto/items/items.lst'].decode('latin1').splitlines()
def key(i):return 'proto/items/'+lst[i-1].split()[0].lower()
items={i for w in W for i in (w['pid'],w['ammo']) if i}|{12,395,389,359,610,642,95,242,358,392,29,39,38}
def iv(v,a):return int.from_bytes(v[a:a+4],'big',signed=True)
V,L=read({key(i) for i in items}|{'scripts/gl_combat_ballistics.int','scripts/gl_pbs_critical_table.int'})
for name,digest in [('gl_combat_ballistics','cb2e57227369'),('gl_pbs_critical_table','a712e20f00ed')]:
 assert hashb(V['scripts/'+name+'.int'])==digest, 'Profile changed, recheck baseline'
assert hashb((e/'mods/combat_ballistics.ini').read_bytes())=='2aa7f4f64ff4'
for w in W:
 i=w['pid'];w.update(st=0,cost=2 if i==233 else 1,burst=1)
 if i:
  v=V[key(i)];assert iv(v,0)==i
  z=dict(zip('anim dmin dmax dt rng rng2 proj st ap ap2 cf perk burst cal default mag'.split(),struct.unpack('>16i',v[57:121])))
  z['mode']=iv(v,24)&15
  if w['ammo']:
   a=V[key(w['ammo'])];cal,pack,ac,dr,dm,dd=struct.unpack('>6i',a[57:81]);z.update(ac=ac,dr=dr,dm=dm,dd=dd);assert cal==z['cal'],(i,w['ammo'],cal,z)
  w.update(z)
  w['class']=w['old']
  w.update(src=L[key(i)],sha=hashb(v))
print([(k,hashb(v)) for k,v in V.items() if k.endswith('int')])

# Arrays indexed by skill, PE, AC, posture, zone, distance. Uncalled=torso.
from collections import defaultdict
def arr(v,axis):
 shape=[1]*6;shape[axis]=-1
 return np.array(v,dtype=np.int32).reshape(shape)
mn,mx,c=np.minimum,np.maximum,np.clip
def div(x,n):return np.sign(x)*(abs(x)//n)
ZONES='eyes head arms legs groin torso'.split()
STATES=['standing','KD','KO']
S=[50,80,90,130,190,210,220,250,300];PE=[4,6,7,8,9,10];ACS=[0,15,25,40]
z=arr(range(6),4);tier=arr(range(3),3)
eye=z==0;tor=z==5;ko=tier==2;kd=tier==1;down=tier>0
choose=np.where
def zones(*x):return np.choose(z,x)
def curve(r,d,peak):
 vals=list(E[r])
 if r=='scope':vals[3]=vals[4]=peak
 anchors=[1,5,9,13,17,25,41]
 return arr([int(v+.5) for v in np.interp(d.ravel(),anchors,vals)],5)
def calc(w,ver,skills=S,pes=PE,acs=ACS,*,cover=0,ag=0,arm=0,beast=False,light=0,st=8,blind=False,sharp=0,peak=48,order='main',tail=True):
 sk,pe,ac,d=[arr(x,i) for i,x in [(0,skills),(1,pes),(2,acs),(5,range(1,w['rng']+1))]]
 r=w['role'];m=w['melee'];p=pe+2*sharp
 pen=arr([-60,-40,-30,-20,-30,0],4)//(2 if m else 1)
 scope=w['perk']==64
 far=mn(8*p,4*((5 if scope else 4 if w['perk']==58 else 2)*(p-2)-d))
 if scope:
  low=8*mx(0,p-7)
  ramp=low+((8*p-low)*(d-1)+7)//15
  far=choose(d<8,-4*(d+8),far) if ver=='196' else choose(d<=16,mn(ramp,far),far)
 if blind:far=mn(far,0)*3+mx(far,0)
 raw=sk+pen+(0*pe if m else far)+20*(w['perk']==59)-mx(0,ac+w['ac'])+40*down-25*blind-(0 if w["perk"]==66 else light)-20*max(0,w['st']-st)-arm+15*beast
 armcap=75 if arm else 95
 def cv(x):
  if not cover or beast or m or r=="throw":return x
  return x-mx(0,mn(mn(choose(tor,(2*cover+1)//3,cover),x//3),x-15))
 if ver=='196':
  # Standard organic opponent, FIX-193 direct shot list normalizes near modifier.
  old=w['old'];lim,slope={'melee':(2,0),'hand':(8,2),'throw':(7,3),'buck':(6,3),'scope':(22,1),'heavy':(18,1),'long':(16,1)}[old]
  loss=mx(0,d-lim)*slope
  aa=c(div(sk-100,25),-2,4)+c(pe-6,-2,4)+c(ag,-4,4)-10*beast
  ec={'melee':choose(d==1,72,55),'hand':choose(d<=3,64-12*d,0),'buck':choose(d<=2,64-12*d,0),'long':52*(d==1)}.get(old,0)
  base=88 if old=='scope' else 82 if old=='heavy' else 84
  caps=zones(ec,mx(32,base-loss//2),mx(40,88-loss//2),mx(48,92-loss//2),mx(18,76-loss),95)
  extra=aa+zones(-4*(d-1),-loss,6-loss,8-loss,4-2*loss,0)
  extra=choose(tor,0,mn(extra,-pen-2))
  if m:bon,lo,up=choose(d==1,35,25),choose(d==1,25,15),choose(d==1,90,75)
  elif r=='throw':bon,lo,up=choose(d<=3,20,10),10*(d<=3),choose(d<=3,50,10)
  else:
   bon=np.select([d<=3,d<=10],[25,15],10)
   lo=np.select([d<=3,d<=10],[25-5*d,5],3*eye)
   up=np.select([d<=3,d<=6,d<=10,d<=16],[choose(d==3,50,85-10*d),25,15,10],5)
  floor=mx(eye*choose(d<=3,5,2),down*lo)
  other=95 if m else 95*(d<=3) if r=='throw' else choose(d<=3,95,choose(z==1,choose(d<=10,90,88),95*(d<=10)))
  caps=mx(mn(armcap,caps),mx(floor,down*choose(eye,up,other)))
  x=mn(caps,c(raw+extra+bon*down,0,95))
  hitpen=choose(d==1,30,14) if old=='heavy' else choose(d==1,16,4) if w['pid'] in [10,23,118,143,233,283,287,351,392,403,643] else 0
  return mx(floor,cv(x-choose(d<=2,mn(hitpen,mx(0,x-15)),0)))
 # V3 uses draft SSL truncation; v3py for original negative division.
 v31=ver=='31'
 e0=curve(r,d,peak)
 q=c(50+(((sk-90)*5)//12 if ver=='3py' else div((sk-90)*5,12))+(0 if m else 2*(pe-8)),40,100)
 t=c((sk-210)//15,0,6) if tail else 0
 h=choose(tor,*H[r])*mx(0,5-d)//4
 if v31:
  # CQB for primary shots: preserve distinct roles and the 350/394 contact trade.
  handling='long' if r=='smg' and w['old']=='long' else r
  if handling in ['long','scope','heavy','bozar']:
   h1,n={'long':(12,4),'scope':(14,4),'heavy':(26,5),'bozar':(30,8)}[handling]
   h=choose(tor,h1*mx(0,n+1-d)//n,H[handling][1]*mx(0,5-d)//4)
 if v31 and scope:
  width=6 if r=='bozar' else 5
  h=choose(tor,h,H[r][1]*mx(0,width+1-d)//width)
 h=choose(ko if v31 else ko & (d<=3),0,h)
 raw=raw+choose(tor,0,c(ag,-4,4)-24*kd)
 extra=kd*mn(10,e0//3)+ko*mn(22,2*e0//3)
 def mastery(base):
  if v31 and tail:return base+(base*c(sk-210,0,90)+750)//1500
  return base*(100+t)//100
 cap=mastery(e0*q//100+extra)
 k=K[r];scale=c(q+20,65,100)
 if v31:
  # Lower bound on ceiling, not a guaranteed hit
  cap=mx(cap,ko*mx(0,k-6*(d-1))*scale//100)
 else:
  kf=choose(d<=6,(k*(6-d)+mx(e0,k//2)*(d-1)+2)//5,mn(95,e0+extra))
  cap=choose(ko & (kf>cap),kf*scale//100,cap)
 other=mastery(mn(zones(95,90,93,95,88,95),zones(0,44,52,56,40,0)+2*e0//3+extra))
 near=choose(z==1,80,90)
 other=mx(other,ko*(mx(0,near-5*(d-1)) if v31 else near*(d<=3)))
 cap=choose(tor,95,mn(armcap,choose(eye,cap,other)))
 if v31 and beast:raw=raw-10*eye;cap=cap-10*eye
 if v31 and order=='main':cap=mn(cap,95-h)
 if order=='hybrid':cap=mn(cap,95-h//2)
 if order=='post':raw=mn(raw,95)
 if v31:cap=mn(armcap,cap)
 result=cv(mx(0,mn(raw-h,cap)))
 return mx(eye*2,result)


by={w['pid']:w for w in W}
VERS=['196','3','31']
def sample(w,ver,sk=130,pe=8,ac=15,**kw):
 return calc(w,ver,[sk],[pe],[ac],**kw)[0,0,0]
def grid():
 rows=[['version','pid','ammo','n','steps','over8','skill_drop','KD_worse','KO_worse','max_step','skill','PE','AC','state','zone','d','p','p_next']]
 curves=[['pid','ammo','skill','pe','ac','state','zone','d','FIX196','V3','V31']]
 for w in W:
  group=[]
  for ver in VERS:
   a=calc(w,ver);group.append(a)
   dd=abs(np.diff(a,axis=-1))
   row=[ver,w['pid'],w['ammo'],a.size,dd.size,int((dd>8).sum()),int((np.diff(a,axis=0)<0).sum()),int((a[:,:,:,1]<a[:,:,:,0]).sum()),int((a[:,:,:,2]<a[:,:,:,1]).sum())]
   if dd.size:
    ix=np.unravel_index(dd.argmax(),dd.shape);s,p,f,t,j,n=ix
    row+=[int(dd[ix]),S[s],PE[p],ACS[f],STATES[t],ZONES[j],n+1,a[ix],a[(*ix[:-1],n+1)]]
   else: row+=[0]+['']*8
   rows.append(row)
  for si in [1,3,4,5,7,8]:
   for t,j in [(0,0),(1,0),(2,0),(0,1),(0,5)]:
    for n in range(w['rng']):
     curves.append([w['pid'],w['ammo'],S[si],8,15,STATES[t],ZONES[j],n+1,*[a[si,3,1,t,j,n] for a in group]])
 csvout('grid',rows);csvout('curves',curves)
 for ver in VERS:
  sub=[r for r in rows if r[0]==ver];print(ver,[sum(r[i] for r in sub) for i in range(3,9)],max(sub,key=lambda r:r[9]))
 for i in [143,10,8,350]:
  print(i,by[i]['old'],[sample(by[i],v,80)[2,0,:8].tolist() for v in ['196','3py','3','31']])
if __name__=='__main__':grid()


def scalar(w,ver,sk,pe,ac,t,j,d):
 # Independent scalar transcription in SSL operation order for normal conditions.
 r=w['role']; m=w['melee'];v=ver=='31'
 mod=max(-2*pe,d-({64:5,58:4}.get(w['perk'],2))*(pe-2))
 if w['perk']==64 and d<=16:
  low=max(pe-7,0)*8
  dist=min(-4*mod,low+((8*pe-low)*(d-1)+7)//15)
 else:dist=-4*mod
 raw=sk+(0 if m else dist)+20*(w['perk']==59)-max(0,ac+w['ac'])-20*max(0,w['st']-8)+40*(t!=0)-[60,40,30,20,30,0][j]//(2 if m else 1)
 n=4 if j==5 or not v else {'scope':5,'bozar':6}.get(r,4)
 h=0 if t==2 and (v or d<=3) else H[r][int(j!=5)]*max(n+1-d,0)//n
 if v and not (t==2):
  kind='long' if r=='smg' and w['old']=='long' else r
  if j==5:
   amt,span={'long':(12,4),'scope':(14,4),'heavy':(26,5),'bozar':(30,8)}.get(kind,(0,4))
   h=amt*max(0,span+1-d)//span
  elif kind!=r:h=10*max(0,5-d)//4
 if j==5:return max(0,min(95 if not v else 95-h,raw-h))
 if t==1:raw-=24
 x=[1,5,9,13,17,25,41];y=E[r];e0=y[-1]
 for k in range(6):
  if d<=x[k+1]:
   a,b=x[k:k+2];e0=(y[k]*(b-d)+y[k+1]*(d-a)+(b-a)//2)//(b-a);break
 q=max(40,min(100,50+int((sk-90)*5/12)+(0 if m else 2*(pe-8))))
 extra=[0,min(10,e0//3),min(22,2*e0//3)][t]
 base=e0*q//100+extra if j==0 else min([0,90,93,95,88][j],[0,44,52,56,40][j]+2*e0//3+extra)
 cap=base*(100+max(0,min(6,int((sk-210)/15))))//100
 if v:cap=(base*(1500+min(90,max(0,sk-210)))+750)//1500
 if t==2:
  if j==0:
   p=K[r];g=max(65,min(100,q+20))
   if v:cap=max(cap,max(0,p-6*(d-1))*g//100)
   else:
    f=(p*(6-d)+max(e0,p//2)*(d-1)+2)//5 if d<=6 else min(95,e0+extra)
    if f>cap:cap=f*g//100
  else:
   k=80 if j==1 else 90
   cap=max(cap,k-5*(d-1) if v else k*int(d<=3))
 return max(2 if j==0 else 0,min(95-h if v else 95,raw-h,cap))
def validate():
 cases=0
 for w in W:
  for ver in ['3','31']:
   for sk,pe,ac in [(50,4,0),(80,8,15),(130,7,25),(190,9,40),(300,10,0)]:
    a=sample(w,ver,sk,pe,ac)
    for (t,j,d),x in np.ndenumerate(a):
     assert x==scalar(w,ver,sk,pe,ac,t,j,d+1),(w['pid'],ver,sk,pe,ac,t,j,d+1,x)
     cases+=1
 print('scalar',cases)
 rows=[['scenario','cases','max_step','over8','skill_drop','KD_worse','KO_worse','min','max']]
 for name,args in [('regular',{}),('cover15',dict(cover=15)),('night',dict(light=40,ag=-4)),('one_arm_pid8',dict(arm=20)),('multihex',dict(beast=True)),('sharp',dict(sharp=1)),('blind',dict(blind=True)),('all_skill_PE8_AC15',{})]:
  n=worst=bad=dec=kdw=kow=hi=0;lo=100
  for w in W:
   if name=='one_arm_pid8' and w['pid']!=8:continue
   a=calc(w,'31',range(50,301),[8],[15]) if name.startswith('all_') else calc(w,'31',**args)
   n+=a.size;dd=abs(np.diff(a,axis=-1));worst=max(worst,dd.max(initial=0));bad+=int((dd>8).sum());hi=max(hi,a.max());lo=min(lo,a.min())
   dec+=int((np.diff(a,axis=0)<0).sum());kdw+=int((a[:,:,:,1]<a[:,:,:,0]).sum());kow+=int((a[:,:,:,2]<a[:,:,:,1]).sum())
  rows.append([name,n,worst,bad,dec,kdw,kow,lo,hi]);print(*rows[-1])
 csvout('checks',rows)
 rows=[['pid','S','d','state','zone','FIX196','V3','V31','H_before95','H_half','peak44','peak52','no_tail','cover15','AGminus4','AGplus4','multihex']]
 for i in [8,10,143,350,392,394]:
  for s in S:
   vec=[sample(by[i],v,s) for v in VERS]+[sample(by[i],'31',s,**kw) for kw in [dict(order='pre'),dict(order='hybrid'),dict(peak=44),dict(peak=52),dict(tail=False),dict(cover=15),dict(ag=-4),dict(ag=4),dict(beast=True)]]
   for dist in [1,2,4,7,8,13,16,17,25,40]:
    if dist>by[i]['rng']:continue
    for t,j in [(0,0),(1,0),(2,0),(0,1),(0,2),(0,5)]:
     rows.append([i,s,dist,STATES[t],ZONES[j],*[v[t,j,dist-1] for v in vec]])
 csvout('options',rows)
 cols='pid ammo name role old rng ap mag cost perk st anim dt dmin dmax ac dr dm dd src sha'.split()
 csvout('weapons',[cols+['ammo_src','ammo_sha']]+[[w.get(k) for k in cols]+([L[key(w['ammo'])],hashb(V[key(w['ammo'])])] if w['ammo'] else ['','']) for w in W])
if __name__=='__main__':validate()

