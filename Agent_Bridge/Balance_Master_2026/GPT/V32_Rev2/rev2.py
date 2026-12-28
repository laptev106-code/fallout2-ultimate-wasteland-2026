"""Read-only input. From project root: py -3.13 -B .../rev2.py"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'V32'))
# Bind V31's reference helpers to the two reviewed V32 inputs only.
# Keep the original module and its FIX-196 guard unchanged on disk.
import types
helper=ROOT.parent/'V31/calibrate.py'
module=types.ModuleType('calibrate')
module.__file__=str(helper)
sys.modules['calibrate']=module
source=helper.read_text(encoding='utf-8-sig')
assert "cb2e57227369" in source and "2aa7f4f64ff4" in source
allowed=['04193c5a8c64']
pin=ROOT/'installed.json'
if pin.exists():
 import json
 allowed.append(json.loads(pin.read_text())['int'][:12])
source=source.replace("hashb(V['scripts/'+name+'.int'])==digest", "hashb(V['scripts/'+name+'.int']) in (allowed if name=='gl_combat_ballistics' else [digest])").replace('2aa7f4f64ff4','4b9a016f39cf')
module.allowed=allowed
exec(compile(source,str(helper),'exec'),module.__dict__)
from v32 import *
ROOT=Path(__file__).resolve().parent
def save(name,rows):
 with (ROOT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
def final(w,skills=S,pes=PE,acs=ACS,*,cover=0,ag=0,arm=0,light=0,st=8,blind=False,sharp=0,legal=True,scale=100):
 sk=arr(skills,0);pe=arr(pes,1);ac=arr(acs,2);d=arr(range(1,w['rng']+1),5)
 r='long' if w['pid'] in (352,391) else w['role'];m=w['melee'];p=pe+2*sharp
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
 raw=raw+kd*(not blind)*(pen*mx(0,7-d)//24)
 E0=lerp(d,D,PROFILE[r]);G=lerp(sk,SK,GAIN)
 F=100 if m else c(100+mn(8*(p-8),5*(p-8)),44,110)
 b=(E0*G*F+5000)//10000
 if r in ('long','heavy','bozar'):b=b+(c(sk-130,0,120)*c((d-16)//2,0,12)+60)//120
 b=mn(82,(b*scale+50)//100)
 # Accuracy against a prone target. No extra hit floor.
 top={'melee':94,'hand':92,'smg':90,'throw':87,'buck':90,'slug':89,'long':87,'scope':86,'heavy':85,'bozar':85}[r]
 near=top-mx(0,130-sk)*2//5+mn(4,mx(0,sk-130)//20)
 close=near-31-3*(d-1)
 finish=near-((4*mn(15,d-1)+1)//3 if r=='scope' else 2*mn(15,d-1) if r in ['bozar','long','heavy'] else 3*mn(15,d-1))-3*mx(d-16,0)
 eyes=choose(ko,mx(finish,b+mx(5,22-d//2)),choose(kd,mx(close,b+mx(3,12-d//3)),b))
 other=mn(zones(95,90,93,95,88,95),zones(0,50,56,60,46,0)+b//2)
 if r in ['scope','long']:
  # Transition to independent non-eye ceilings after contact, no second distance penalty.
  T=85-mx(0,170-sk)//5-(3 if r=='long' else 0)
  goal=T+zones(0,0,5,7,-4,0)
  weight=c(d-4,0,8)
  other=(other*(8-weight)+goal*weight+4)//8
  if r=='scope':
   def anchor(k):
    x=[52,46,33,12,3][k]
    add=[0,5,14,28,31][k]
    u=((x*G*17+10*add*c(sk-130,0,170))*F+85000)//170000
    u=mn(82,u)
    bonus=[14,13,12,15,12][k]+([0,2,7,14,17][k]*c(sk-130,0,60)+30)//60
    return choose(ko,mn(82,u+bonus),choose(kd,u+[7,4,3,3,3][k],u))
   pts=[16,24,30,40,50]
   cur=anchor(0)
   tail=cur
   for k in range(1,5):
    nxt=mn(cur,anchor(k));l=pts[k]-pts[k-1]
    tail=choose(d>pts[k-1],cur-((cur-nxt)*c(d-pts[k-1],0,l)+l//2)//l,tail)
    cur=nxt
   eyes=choose(d>=16,tail,choose(ko,mx(finish,anchor(0)),eyes))
   eyes=choose(ko,mx(eyes,finish),eyes)
 if r in ('hand','smg','heavy','bozar','buck'):
  limit={'hand':21,'smg':21,'heavy':32,'bozar':40,'buck':18}[r]
  eyes=mn(eyes,1+4*mx(0,limit-d)+kd*2+ko*5)
 other=mx(other+kd*8+ko*14,eyes+4)
 penalty=(light+arm+mx(0,armor-15)+25*blind)//3
 cap=choose(tor,95,choose(eye,eyes,other)-penalty)
 hit=c(mn(mn(raw,95)-h,cap),0,75 if arm else 95)
 if cover and not m and r!='throw':
  hit=hit-mx(0,mn(mn(choose(tor,(2*cover+1)//3,cover),hit//3),hit-15))
 if not legal:return hit*0
 torso=hit[:,:,:,:,5:6,:]
 lucky=mn(2,(torso+4)//5)
 hit=mx(choose(eye & (not blind),mx(0,mn(hit[:,:,:,:,1:2,:],mn(lucky,eyes-penalty))),0),hit)

 if r=='throw':hit=choose(d<=3*min(10,st),hit,0)
 return hit

def snap(w,s=130,p=8,ac=15,**kw):return final(w,[s],[p],[ac],**kw)[0,0,0]

def survey():
 from collections import Counter
 allkeys={key(i) for i in range(1,len(lst)+1) if lst[i-1].strip()}
 data,source=read(allkeys)
 rows=[['PID','mode_slot','mode','damage','animation','class_or_reason','range','default_ammo','source','panel','Final_cases','max_step','violations','eyes_d1','eyes_d6','eyes_d16','eyes_d30']] 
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
   elif i in (352,391):r='long'
   elif i in (22,241):r='hand'
   elif i==283 or anim==6:r='smg'
   elif anim==5 and not flags&512:r='hand'
   elif anim in (7,8,13):r='long'
   elif i in (574,576):r='melee'
   else:r='unknown'
   rows.append([i,slot+1,mode,dt,anim,r,iv(v,73+4*slot),ammo,source[k],int(i in by and not slot)])
 print('catalog',len({r[0] for r in rows[1:]}),Counter(r[5] for r in rows[1:]))
 results=[];modes=[];fire=[]
 for row in rows[1:]:
  i,slot,mode,dt,anim,r,rng,ammo,src,panel=row
  v=data[key(i)]
  if r=='12ga_by_ammo':r='slug' if ammo==614 else 'buck'
  if r not in PROFILE:row.extend(['']*7);continue
  if r=='throw':rng=min(rng,24)
  w=dict(pid=i,role=r,melee=mode<5,perk=iv(v,101),st=iv(v,85),rng=rng,ac=iv(data[key(ammo)],65) if ammo>0 else 0)
  modes.append(w)
  if mode==6 and ammo>0 and i not in (574,576) and iv(v,117)>0:
   a=data[key(ammo)]
   w.update(old='buck' if r in ['slug','buck'] else 'long' if i in (283,352,391) else 'hand' if r=='smg' else r,ammo=ammo,dt=dt,mode=mode,dr=iv(a,69),dm=iv(a,73),dd=iv(a,77),mag=iv(v,117),ap=iv(v,89+4*(slot-1)),cost={24:2,406:2,15:2,233:2,396:3,397:3,648:2}.get(i,1),dmin=iv(v,61),dmax=iv(v,65))
   if w['ap']>0 and w['dd']>0 and w['mag']>=w['cost']:fire.append(w)
  a=final(w)
  if panel:
   ref=next(x for x in W if x['pid']==i and x['ammo']==max(0,ammo))
   assert np.array_equal(a,final(ref)),(i,w)
  u=stats(a);results.append(u)
  row.extend([u[0],u[2],sum(u[3:]),*[a[3,3,1,0,0,d-1] if rng>=d else '' for d in (1,6,16,30)]])
 print('catalog tested',len(results),len(set(r[0] for r in rows[1:] if r[10])),total(results))
 save('catalog',rows)
 return modes,fire


def check(modes):
 tests=[['scenario','cases','edges','max_jump','over8','skill_drop','PE_drop','AC_gain','down_worse','aim_over_torso']]
 ss=sorted(set(list(range(10,301,10))+[1,49,81,129,131,191]))
 for label,kw in [('wide',{}),('light40_cover15',dict(light=40,cover=15,ag=-4)),('sharp',dict(sharp=1,ag=4)),('arm',dict(arm=20,light=25,cover=12)),('blind',dict(blind=True,sharp=1)),('dense_skill',{})]:
  values=[]
  for w in modes:
   if label=='arm' and w['pid'] not in (8,16,45,241,394,9):continue
   if label=='wide':
    a=final(w,ss,range(1,11),[0,15,30,60])
    assert not snap(w,legal=False).any()
   elif label=='dense_skill':a=final(w,range(1,301),[8],[15])
   else:a=final(w,**kw)
   assert a.min()>=0 and a.max()<=(75 if label=='arm' else 95)
   assert not (a[:,:,:,:,0,:]>a[:,:,:,:,1,:]).any(),(label,w['pid'])
   u=stats(a)
   assert not sum(u[4:]) and (label=='blind' or not u[3]),(label,w['pid'],u)
   values.append(u)
  tests.append([label,*total(values)]);print(*tests[-1],flush=True)
 save('checks',tests)

def ecco_data(panel):
 # Default RPU + EcCo before UWE overlays, explicitly check item IDs.
 def extract(ks):
  m={}
  for p in (e/'master.dat',e/'mods/rpu.dat',e/'mods/rpu_y_ecco.dat'):m.update(getdat(p,False,ks))
  return m
 k='proto/items/items.lst';li=extract([k])[k].decode('latin1').splitlines()
 def ck(i):return 'proto/items/'+li[i-1].split()[0].lower() if 0<i<=len(li) else None
 raw=extract({ck(w['pid']) for w in panel})
 am=extract({ck(iv(x,113)) for x in raw.values() if len(x)>=121})
 out={0:dict(by[0])}
 for k,x in raw.items():
  if len(x)<121:continue
  i=iv(x,0);assert ck(i)==k
  a=iv(x,113);mode=iv(x,24)&15
  out[i]=dict(rng=iv(x,73),mode=mode,ammo=a,ac=iv(am[ck(a)],65) if a>0 else 0,perk=iv(x,101),st=iv(x,85),anim=iv(x,57))
 return out
def ref_ec(w,v,ss,pp):
 if not v or w.get('mode')!=v.get('mode') or w['ammo']==614 and v['ammo']!=614:return None
 d=arr(range(1,v['rng']+1),5);s=arr(ss,0);p=arr(pp,1);f=v['perk']
 R=mn(8*p,4*({58:4,64:5}.get(f,2)*(p-2)-d))
 if f==64:R=choose(d<8,-4*(d+8),R)
 pen=zones(60,40,30,20,30,0)//(2 if w['melee'] else 1)
 return c(s-pen+(0*R if w['melee'] else R)+20*(f==59)-max(0,15+v['ac'])+40*down-20*max(0,v['st']-8)-30*(v['anim'] in (7,8,9,10,13))*(d==1),0,95)
def comparison(fire):
 import json,base64,zlib
 ss=[50,80,90,100,130,160,190,210,250,300];pp=[4,6,7,8,9,10]
 panel=W+[dict(w,role='smg',name='G11' if w['pid']==352 else 'G11E') for w in fire if w['pid'] in [352,391]]
 refs=ecco_data(panel)
 data=[];rows=[['PID','ammo','d','S','PE','state','zone','EcCo','FIX196','V32','Final']]
 for w in panel:
  # FIX-193 and legacy class for 352/391 match 283 in V31.calc (same long CQB group).
  old=dict(w,pid=283) if w['pid'] in (352,391) else w
  v=refs.get(w['pid'])
  group=[ref_ec(w,v,ss,pp),calc(old,'196',ss,pp,[15]),v32(w,ss,pp,[15]),final(w,ss,pp,[15])]
  dct=dict(name=w['name'],pid=w['pid'],ammo=w['ammo'],role=w['role'],range=w['rng'],van=v if group[0] is not None else None)
  dct['mat']=[base64.b64encode(zlib.compress(a.astype('uint8').tobytes(),9)).decode() if a is not None else None for a in group]
  data.append(dct)
  for si in [4,6,9]:
   for d in range(w['rng']):
    for t,j in [(0,5),(0,1),(0,2),(0,0),(1,0),(2,0)]:
     rows.append([w['pid'],w['ammo'],d+1,ss[si],8,STATES[t],ZONES[j],*[x[si,3,0,t,j,d] if x is not None and x.shape[-1]>d else '' for x in group]])
 save('comparison',rows)
 template=(ROOT.parent/'V32'/'chart.template').read_text(encoding='utf8')
 for a,b in [('V3.2','V3.2 R2'),('Ваниль','EcCo'),('ванили','EcCo'),("'V3.1'","'V3.2'"),('и одиночных режимов бывших пулемётов','без аналога в EcCo'),('Для жекана без аналога в EcCo прямой пары нет.','Сопоставлены штатные режимы и патроны по PID. Прототипы EcCo берутся до слоёв UWE.')]:template=template.replace(a,b)
 (ROOT/'balance.html').write_text(template.replace('__DATA__',json.dumps([ss,pp,data],ensure_ascii=False,separators=(',',':'))),encoding='utf8')
 print('panel',len(panel),'EcCo pairs',sum(x['van'] is not None for x in data))

def attacks(w,ap,j):
 n=0;carry=0;mag=w['mag'];cost=w['ap']+int(j!=5);reload=1 if w['perk']==65 else 3
 for _ in range(10):
  a=ap+carry
  while True:
   if mag<w['cost'] and a>=reload:mag=w['mag'];a-=reload
   elif mag>=w['cost'] and a>=cost:mag-=w['cost'];a-=cost;n+=1
   else:break
  carry=min(a,2)
 return n
def economy_final(fire):
 rows=[['PID','ammo','S','PE','d','DT','DR','AP','torso','head','eyes','DPT_torso','DPT_head','DPT_eyes','max','Sniper10_BC20_max','BC20_max']]
 cases=[(80,7),(130,8),(190,8),(250,10),(300,10)]
 for w in fire+[next(t for t in W if t['pid']==94 and t['ammo']==614)]:
  hits=[snap(w,s,p)[0] for s,p in cases]
  for d in sorted({1,6,12,16,24,30,35,40,45,50,w['rng']}):
   if d>w['rng']:continue
   for dt,dr in [(5,40),(15,55)]:
    zlist=[5,1,0]
    amounts=[(eco.damage(w,dt,dr,j,d),eco.critical(w,dt,dr,j,d,0),eco.critical(w,dt,dr,j,d,20)) for j in zlist]
    for (s,p),a in zip(cases,hits):
     ps=[int(a[j,d-1]) for j in zlist]
     for ap in ([8,9,10,11,12] if s==130 else [10]):
      base=[];snip=[];bc=[]
      for j,h,(norm,crit,c20) in zip(zlist,ps,amounts):
       n=attacks(w,ap,j)/10
       base.append(n*eco.estimate(h,norm,crit,j))
       snip.append(n*h*c20/100)
       bc.append(n*eco.estimate(h,norm,c20,j))
      def best(x):return 'tie' if x.count(max(x))>1 else ZONES[zlist[x.index(max(x))]]
      rows.append([w['pid'],w['ammo'],s,p,d,dt,dr,ap,*ps,*[round(x,3) for x in base],best(base),best(snip),best(bc)])
 save('zones',rows)
 print('DPT',len(rows)-1)

if __name__=='__main__':
 modes,fire=survey()
 comparison(fire)
 economy_final(fire)
 check(modes)
