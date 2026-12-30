"""UWE V3.2 research. Run py -3.13 -B .../v32.py from project root, reads V31 and Git."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'V31'))
from calibrate import *
import economy as eco
import bisect
def save(name,rows):
 with (ROOT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f).writerows(rows)
D=[1,5,9,13,17,25,33,41,50]
PROFILE={
'melee':[64,48,32,15,5,2,2,2,2],
'throw':[46,38,26,15,8,2,2,2,2],
'hand':[56,45,33,21,13,5,2,2,2],
'smg':[49,39,28,17,10,3,2,2,2],
'buck':[44,30,16,7,3,2,2,2,2],
'slug':[48,42,33,24,16,6,2,2,2],
'long':[25,38,47,48,44,31,16,6,2],
'scope':[18,30,42,49,53,45,26,10,3],
'heavy':[16,28,36,37,32,21,10,3,2],
'bozar':[12,25,37,44,46,36,19,7,2]}
SK=[1,50,80,90,130,160,190,210,250,300]
GAIN=[24,40,59,68,100,109,115,118,123,126]
HAND={'long':(12,4,12,4),'scope':(16,8,20,8),'heavy':(26,5,26,5),'bozar':(30,8,30,8)}
def lerp(x,xs,ys):return np.floor(np.interp(x,xs,ys)+.5).astype(np.int32)
def native_load():
 k='proto/items/items.lst'
 def readm(keys):return getdat(e/'master.dat',False,keys)
 lst=readm([k])[k].decode('latin1').splitlines()
 def mk(i):return 'proto/items/'+lst[i-1].split()[0].lower() if 0<i<=len(lst) else None
 ids={w['pid'] for w in W if w['pid']}|{12,389,395}
 items=readm({mk(i) for i in ids})
 ammo=readm({mk(iv(x,113)) for x in items.values() if len(x)>=121 and iv(x,113)>0})
 v={0:dict(by[0])}
 for i in ids:
  x=items.get(mk(i))
  if not x or len(x)<121:continue
  assert iv(x,0)==i
  a=iv(x,113);mode=iv(x,24)&15
  v[i]=dict(pid=i,mode=mode,melee=mode<5,ammo=a,ac=iv(ammo[mk(a)],65) if a>0 else 0,perk=iv(x,101),rng=iv(x,73),st=iv(x,85),sha=hashb(x),ap=iv(x,89))
 return v
VAN=native_load()
def compatible(w):
 i=w['pid']
 return i in VAN and VAN[i].get('mode')==w.get('mode') and w['ammo']!=614
def vanilla(w,skills=S,pes=PE,acs=ACS):
 if not compatible(w):return None
 v=VAN[w['pid']];sk=arr(skills,0);pe=arr(pes,1);ac=arr(acs,2)
 d=arr(range(1,v['rng']+1),5)
 f=v['perk'];far=mn(8*pe,4*({58:4,64:5}.get(f,2)*(pe-2)-d))
 if f==64:far=choose(d<8,-4*(d+8),far)
 pen=zones(60,40,30,20,30,0)//(2 if v['melee'] else 1)
 return c(sk-pen+(0*far if v['melee'] else far)+20*(f==59)-mx(0,ac+v['ac'])+40*down-20*max(0,v['st']-8),0,95)
def v32(w,skills=S,pes=PE,acs=ACS,*,cover=0,ag=0,arm=0,light=0,st=8,blind=False,sharp=0,legal=True,scale=100):
 sk=arr(skills,0);pe=arr(pes,1);ac=arr(acs,2);d=arr(range(1,w['rng']+1),5)
 r=w['role'];m=w['melee'];p=pe+2*sharp
 f=w['perk'];far=mn(8*p,4*({58:4,64:5}.get(f,2)*(p-2)-d))
 if f==64:
  low=8*mx(0,p-7);top=8*p
  mid=mn(top,low+16)
  ramp=choose(d<=9,low+2*(d-1),mid+((top-mid)*(d-9)+3)//7)
  far=choose(d<=16,mn(ramp,far),far)
 if blind:far=mn(far,0)*3+mx(far,0)
 if f==66:light=0
 armor=mx(0,ac+w['ac'])
 raw=sk+(0*far if m else far)+20*(f==59)-armor+40*down-25*blind-light-20*max(0,w['st']-st)-arm
 ht,nt,ha,na=HAND.get('long' if w['pid'] in (283,352,391) else r,(0,1,0,1))
 ht=ht*mx(0,nt+1-d)//nt;ha=ha*mx(0,na+1-d)//na
 h=choose(ko,0,choose(tor,ht,mx(ht,ha)))
 pen=zones(60,40,30,20,30,0)//(2 if m else 1)
 raw=raw-pen+choose(tor,0,c(ag,-4,4)-24*kd)+ko*(not blind)*(pen*mx(0,11-d)//15)
 E0=lerp(d,D,PROFILE[r]);G=lerp(sk,SK,GAIN)
 F=100 if m else c(100+mn(8*(p-8),5*(p-8)),44,110)
 b=(E0*G*F+5000)//10000
 if r in HAND:b=b+(c(sk-130,0,120)*c((d-16)//2,0,12)+60)//120
 b=mn(82,(b*scale+50)//100)
 # Accuracy against a prone target. No extra hit floor.
 close=mx(0,51-4*(d-1));finish=mx(0,90-3*(d-1))
 eyes=choose(ko,mx(finish,b+mx(5,22-d//2)),choose(kd,mx(close,b+mx(3,12-d//3)),b))
 other=mn(zones(95,90,93,95,88,95),zones(0,50,56,60,46,0)+b//2)
 other=mx(other+kd*8+ko*14,eyes+4)
 penalty=(light+arm+mx(0,armor-15)+25*blind)//3
 cap=choose(tor,95,choose(eye,eyes,other)-penalty)
 hit=c(mn(mn(raw,95)-h,cap),0,75 if arm else 95)
 if cover and not m and r!='throw':
  hit=hit-mx(0,mn(mn(choose(tor,(2*cover+1)//3,cover),hit//3),hit-15))
 torso=hit[:,:,:,:,5:6,:]
 hit=mx(mn(2,torso)*eye,hit)
 if not legal:return hit*0
 if r=='throw':hit=choose(d<=3*min(10,st),hit,0)
 return hit
def models(w,*args):
 return [vanilla(w,*args),calc(w,'196',*args),calc(w,'31',*args),v32(w,*args)]
def test(w,sk=130,pe=8,ac=15,**kw):
 return v32(w,[sk],[pe],[ac],**kw)[0,0,0]


def stats(a):
 dd=abs(np.diff(a,axis=-1))
 return [a.size,dd.size,int(dd.max(initial=0)),int((dd>8).sum()),int((np.diff(a,axis=0)<0).sum()),int((np.diff(a,axis=1)<0).sum()),int((np.diff(a,axis=2)>0).sum()),int((np.diff(a,axis=3)<0).sum()),int((a[:,:,:,:,:5,:]>a[:,:,:,:,5:6,:]).sum())]
def total(rows):
 v=np.array(rows)
 res=v.sum(axis=0);res[2]=v[:,2].max()
 return res.tolist()
names=['vanilla','FIX196','V31','V32']
def grid():
 rows=[['scenario','model','pid','ammo','cases','edges','max_jump','over8','skill_drop','PE_drop','AC_gain','down_worse','aim_over_torso','S','PE','AC','posture','zone','d1','p1','p_next']]
 def record(a,name,v,w,ss=S,pp=PE,aa=ACS):
  if a is None:return
  dd=abs(np.diff(a,axis=-1));info=['']*8
  if dd.size:
   ix=np.unravel_index(dd.argmax(),dd.shape);s,p,f,t,j,n=ix
   info=[ss[s],pp[p],aa[f],STATES[t],ZONES[j],n+1,a[ix],a[(*ix[:-1],n+1)]]
  rows.append([name,v,w['pid'],w['ammo'],*stats(a),*info])
 for w in W:
  for a,v in zip(models(w),names):record(a,'main',v,w)
  assert not test(w,legal=False).any()
 for name,args in [('cover15',dict(cover=15)),('night+cover',dict(light=40,cover=15,ag=-4,st=4)),('arm20+KD/KO',dict(arm=20)),('sharp',dict(sharp=1)),('blind',dict(blind=True,sharp=1)),('dense_skill',{}),('dense_PE',dict(ag=4))]:
  for w in W:
   if 'arm' in args and w['pid'] not in [8,16,241,394,9,45]:continue
   ss,pp,aa=(range(1,301),[8],[15]) if name=='dense_skill' else (S,range(1,11),[0,15,40,60]) if name=='dense_PE' else (S,PE,ACS)
   a=v32(w,ss,pp,aa,**args)
   if w['role']=='throw' and 3*args.get('st',8)<w['rng']:
    reach=3*args['st'];assert not a[...,reach:].any()
    a=a[...,:reach]
   if 'arm' in args:assert a.max()<=75
   record(a,name,'V32',w,ss,pp,aa)
 save('grid',rows)
 for name,v in dict.fromkeys((r[0],r[1]) for r in rows[1:]):
  sub=[r for r in rows if r[:2]==[name,v]]
  print(name,v,total([r[4:13] for r in sub]),max(sub,key=lambda r:r[6])[2:4],max(sub,key=lambda r:r[6])[13:])

def survey():
 from collections import Counter
 allkeys={key(i) for i in range(1,len(lst)+1) if lst[i-1].strip()}
 data,source=read(allkeys)
 rows=[['PID','mode_slot','mode','damage','animation','class_or_reason','range','default_ammo','source','panel','V32_cases','max_step','violations','eyes_d1','eyes_d6','eyes_d16','eyes_d30']] 
 for k,v in sorted(data.items()):
  if len(v)<121 or iv(v,32)!=3:continue
  i=iv(v,0);flags=iv(v,24);anim=iv(v,57);dt=iv(v,69);ammo=iv(v,113)
  for slot in (0,1):
   mode=(flags>>(slot*4))&15
   if slot and not mode:continue
   if flags&0x8000000:r='hidden'
   elif not iv(v,73+4*slot):r='zero_reach'
   elif mode==0:r='inactive'
   elif mode in (7,8):r='burst' if mode==7 else 'stream'
   elif mode>8 or mode<1:r='unsupported'
   elif dt in (2,5,6):r='fire_EMP_explosion'
   elif mode==5:r='throw' if dt==0 and i not in (79,205,365,583) else 'special_throw'
   elif mode<5:r='melee'
   elif i in (498,531):r='embedded'
   elif iv(v,109)==11:r='12ga_by_ammo'
   elif i==350:r='bozar'
   elif flags&256:r='heavy'
   elif i in (143,287) and iv(v,101)==64:r='scope'
   elif i in (22,241):r='hand'
   elif i==283 or anim==6:r='smg'
   elif anim==5 and not flags&512:r='hand'
   elif anim in (7,8,13):r='long'
   elif i in (574,576):r='melee'
   else:r='unknown'
   rows.append([i,slot+1,mode,dt,anim,r,iv(v,73+4*slot),ammo,source[k],int(i in by and not slot)])
 print('catalog',len({r[0] for r in rows[1:]}),Counter(r[5] for r in rows[1:]))
 results=[]
 for row in rows[1:]:
  i,slot,mode,dt,anim,r,rng,ammo,src,panel=row
  v=data[key(i)]
  if r=='12ga_by_ammo':r='slug' if ammo==614 else 'buck'
  if r not in PROFILE:row.extend(['']*7);continue
  if r=='throw':rng=min(rng,24)
  w=dict(pid=i,role=r,melee=mode<5,perk=iv(v,101),st=iv(v,85),rng=rng,ac=iv(data[key(ammo)],65) if ammo>0 else 0)
  a=v32(w)
  if panel:
   ref=next(x for x in W if x['pid']==i and x['ammo']==max(0,ammo))
   assert np.array_equal(a,v32(ref)),(i,w)
  u=stats(a);results.append(u)
  row.extend([u[0],u[2],sum(u[3:]),*[a[3,3,1,0,0,d-1] if rng>=d else '' for d in (1,6,16,30)]])
 print('catalog tested',len(results),len(set(r[0] for r in rows[1:] if r[10])),total(results))
 save('catalog',rows)
 return data,rows

def comparison():
 import json,base64,zlib
 ss=[50,80,90,100,130,160,190,210,250,300]
 pp=[4,6,7,8,9,10]
 rows=[['PID','ammo','name','role','d','vanilla','FIX196','V31','V32','KD32','KO32','S80PE7','S190PE9','S250PE10','S300PE10']]
 data=[]
 for w in W:
  group=models(w,ss,pp,[15])
  dct=dict(name=w['name'],pid=w['pid'],ammo=w['ammo'],role=w['role'],range=w['rng'],van=VAN[w['pid']] if compatible(w) else None)
  dct['mat']=[base64.b64encode(zlib.compress(a.astype('uint8').tobytes(),9)).decode() if a is not None else None for a in group]
  data.append(dct)
  for d in range(w['rng']):
   a=group[-1];rows.append([w['pid'],w['ammo'],w['name'],w['role'],d+1,*[x[4,3,0,0,0,d] if x is not None and x.shape[-1]>d else '' for x in group],a[4,3,0,1,0,d],a[4,3,0,2,0,d],*[a[s,p,0,0,0,d] for s,p in [(1,2),(6,4),(8,5),(9,5)]]])
 save('comparison',rows)
 template=ROOT/'chart.template'
 if template.exists():
  (ROOT/'balance.html').write_text(template.read_text(encoding='utf8').replace('__DATA__',json.dumps([ss,pp,data],ensure_ascii=False,separators=(',',':'))),encoding='utf8')


def fight():
 rows=[['PID','ammo','skill','PE','d','DT','DR','AP','body_part','attempts','p196','p31','p32','DPT196','DPT31','DPT32','crit_if_hit','KO_or_blind_per_shot','DPT32_plus20','KO_or_blind_plus20','DPT32_step']]
 candidates=[['zone','hit','stat_bonus','DT','DR','crit_given_hit','blind_or_KO_per_shot','DPT10']]
 def event(j,p,m):
  a=eco.weights(m);q=eco.crit_given_hit(p,j)
  k=sum(a[4:])+(sum(a[2:4])*.5 if j==0 else .3*a[3]) if j!=5 else a[4]
  return round(100*q,3),round(p*q*k,3)
 for w in W:
  if not w['ammo']:continue
  # Identical UWE weapon and AP, isolated change of precision. No vanilla damage here.
  cases=[(80,7),(130,8),(190,9),(250,10),(300,10)]
  allm=[[sample(w,v,s,p)[0] for v in ['196','31']]+[test(w,s,p)[0]] for s,p in cases]
  for d in [1,6,8,16,24,30,40]:
   if d>w['rng']:continue
   points=[[u[:,d-1] for u in group] for group in allm]
   for dt,dr in [(5,40),(15,55)]:
    for j in [5,1,0]:
     damage=eco.damage(w,dt,dr,j,d)
     crits={m:eco.critical(w,dt,dr,j,d,m) for m in [0,20]}
     def mean(p,m=0):return eco.estimate(p,damage,crits[m],j)
     if w['pid']==143 and d==16:
      for p in {0:[31,45,52,55,60,65,72,95],1:[76,81,86],5:[95]}[j]:
       for m in [0,20]:
        candidates.append([ZONES[j],p,m,dt,dr,*event(j,p,m),round(mean(p,m)*eco.actions(w,j,10)[0]/10,3)])
     for (s,pe),group in zip(cases,points):
      ps=[int(u[j]) for u in group];p=ps[-1]
      for ap in ([8,9,10,11,12] if s==130 else [10]):
       n=eco.actions(w,j,ap)[0];step=eco.actions(w,j,ap,move=1)[0]
       rows.append([w['pid'],w['ammo'],s,pe,d,dt,dr,ap,ZONES[j],n,*ps,*[round(mean(h)*n/10,3) for h in ps],*event(j,p,0),round(mean(p,20)*n/10,3),event(j,p,20)[1],round(mean(p)*step/10,3)])
 save('zones',rows);save('sniper',candidates)
 print('DPT',len(rows)-1)

if __name__=='__main__':grid();survey();comparison();fight()
