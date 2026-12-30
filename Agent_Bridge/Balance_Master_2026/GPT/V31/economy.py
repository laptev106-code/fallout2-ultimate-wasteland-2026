"""Run after calibrate.py. Static expected damage, no game/launcher execution."""
from calibrate import *
from functools import lru_cache
def weights(m):
 a=[0]*6
 for r in range(1,101):a[sum(r+m>k for k in (20,45,70,90,100))]+=1
 return [n/100 for n in a]
def bonus(w,j,d):
 if not w.get('mode')==6 or w['dt'] not in (0,1,3,4) or w['ammo'] in (14,631,632,641) or w['pid'] in (574,576):return (0,0)
 if w['old'] not in ('hand','long','scope','heavy'):return (0,0)
 if j==1:return (30,12)
 if j==0 and d==1 and w['old'] in ('hand','long'):return (45,15)
 return (0,0)
def fall(w,d):
 if w['ammo']==95:return [100,75,45,20,10][sum(d>x for x in [4,8,12,16])]
 if w['ammo']==614:return [100,75,50,25][sum(d>x for x in [10,16,22])]
 return 100
def bullet(w,dt,dr,mult=1,bypass=False,finesse=False):
 # Expected EcCo bullet with stochastic rounding, +0 weapon damage, difficulty=1.
 if bypass:dt//=5;dr//=5
 else:
  if w['perk']==60:dt//=5
  if finesse:dr+=30
 dt=max(0,dt+.13*min(0,w['dr']))
 dr=max(0,min(100,dr+w['dr']))
 return [max(0,x-dt)*w['dm']/w['dd']*(1-dr/100)*mult for x in range(w['dmin'],w['dmax']+1)]
def rounded(x,fn):
 i=math.floor(x)
 return fn(i)*(1-(x-i))+fn(i+1)*(x-i)
def damage(w,dt,dr,j,d,sev=-1,B4=True,finesse=False):
 pct,lim=bonus(w,j,d) if sev==-1 else (0,0)
 m=1 if sev==-1 else {0:[4,4,4,5,5,5],1:[3,3,4,4,5,5],5:[3,3,4,4,6,6]}[j][sev]/2
 bp=(j==1 and B4 and sev>=4) or (j==5 and 1<=sev<=4)
 vals=bullet(w,dt,dr,m,bp,finesse)
 f=fall(w,d)
 def adjust(k):return (max(1,(k*f+50)//100)+min(lim,(k*pct+50)//100)) if k else 0
 return sum(rounded(v,adjust) for v in vals)/len(vals)
def critical(w,dt,dr,j,d,mod,B4=True,finesse=False):
 return sum(p*damage(w,dt,dr,j,d,i,B4,finesse) for i,p in enumerate(weights(mod)))
def crit_given_hit(hit,j):
 # reference roll, day 2+, crit stat 6, no Sniper perk
 return sum(6+{0:60,1:40,5:0}[j]+x//10 for x in range(hit))/max(1,hit)/100
def estimate(hit,norm,crit,j):
 p=crit_given_hit(hit,j);return hit/100*((1-p)*norm+p*crit)
def actions(w,j,ap,move=0,swap=False,turns=10):
 # Fire primary until empty or AP short, reload first if empty.
 # Optional free switching to a spare preloaded PID8, no spare reload.
 cap=w['mag'];mag=cap;cost=w['ap']+int(j!=5)
 rest=shots=reloads=second=0;reserve=by[8]['mag']
 seq=[]
 for _ in range(turns):
  a=ap+rest-move;n=0
  while True:
   if mag<w['cost'] and a>=3:a-=3;reloads+=1;mag=cap
   elif mag>=w['cost'] and a>=cost:a-=cost;mag-=w['cost'];shots+=1;n+=1
   elif swap and a>=by[8]['ap'] and reserve:a-=by[8]['ap'];reserve-=1;second+=1
   else:break
  rest=min(a,2);seq.append(str(n))
 return shots,reloads,second,''.join(seq)
def economy():
 rc=[['severity_mod','p0','p1','p2','p3','p4','p5','head_B4_bypass','KO_head','lose_turn_head','KD_incl_KO_head','blind_eye','head_A_143_vs_15_55_finesse','head_B4_same','eye_same']]
 for m in [-10,0,20]:
  a=weights(m);p=sum(a[4:])
  rc.append([m,*a,p,p+.3*a[3],.2*sum(a[1:3]),sum(a[2:]),p+.5*sum(a[2:4]),*[round(critical(by[143],15,55,j,16,m,b,True),3) for j,b in [(1,False),(1,True),(0,True)]]])
 csvout('critical',rc)
 rows=[['pid','ammo','dt','dr','d','zone','AP','plan','shots','reloads','pistol8','turns','normal_if_hit','crit_if_hit_B4','p196','p3','p31','DPT196','DPT3','DPT31','DPT31_no_crits','DPT31_A','DPT31_mod20','DPT31_mod-10','per_shot_KO_or_blind_pct31']]
 for w in W:
  if not w['ammo']:continue
  mat=[sample(w,v)[0] for v in VERS]
  for dt,dr in [(5,40),(15,55)]:
   for d in [1,8,16]:
    pistol=by[8]
    spare=estimate(int(sample(pistol,'31')[0,5,d-1]),damage(pistol,dt,dr,5,d),critical(pistol,dt,dr,5,d,0),5)
    for j in [5,1,0]:
     ps=[int(x[j,d-1]) for x in mat]
     norm=damage(w,dt,dr,j,d);crit=critical(w,dt,dr,j,d,0)
     base=[estimate(h,norm,crit,j) for h in ps]
     h=ps[-1]
     opt=[h/100*norm]+[estimate(h,norm,critical(w,dt,dr,j,d,m,b),j) for m,b in [(0,False),(20,True),(-10,True)]]
     control=h*crit_given_hit(h,j)*{0:.325,1:.16,5:.1}[j]
     for ap in range(8,13):
      for name,move,swap in [('static',0,False),('step',1,False),('spare',0,True)]:
       if swap and w['pid']==8:continue
       n,rel,sec,seq=actions(w,j,ap,move,swap)
       dpt=[(v*n+spare*sec)/10 for v in base+opt]
       if swap:dpt[3]=(opt[0]*n+sec*int(sample(pistol,'31')[0,5,d-1])/100*damage(pistol,dt,dr,5,d))/10
       rows.append([w['pid'],w['ammo'],dt,dr,d,ZONES[j],ap,name,n,rel,sec,seq,round(norm,3),round(crit,3),*ps,*[round(x,3) if x!=None else '' for x in dpt],round(control,3)])
 csvout('economy',rows)
 print('economy',len(rows)-1,rc[2])
def bursts():
 rows=[['pid','ammo','d','S','rounds','AP','dt','dr','pool','accuracy_input','mean_hits','zero_hit_pct','normal_damage','conditional_critical_damage']]
 for i in [12,389,395,242]:
  v=V[key(i)];ammo=iv(v,113);n=iv(v,105)
  _,_,ac,drm,dm,dd=struct.unpack('>6i',V[key(ammo)][57:81])
  w=dict(pid=i,ammo=ammo,dmin=iv(v,61),dmax=iv(v,65),dr=drm,dm=dm,dd=dd,perk=iv(v,101))
  center=(n+2)//3;direct=(center+1)//2
  for d in [1,8,16]:
   for sk in [80,130]:
    raw=sk+min(64,4*((4 if w['perk']==58 else 2)*6-d))-max(0,15+ac)-(30 if d==1 else 0)
    p=min(95,max(0,raw))/100
    for dt,dr in [(5,40),(15,55)]:
     normal=sum(bullet(w,dt,dr))/len(bullet(w,dt,dr))
     crit=sum(mass*np.mean(bullet(w,dt,dr,[3,3,4,4,6,6][s]/2,1<=s<=4)) for s,mass in enumerate(weights(0)))
     for pool in sorted({direct,center,n}):
      # Independent per-round sensitivity, conditional on fixed accuracy;
      # no side rays, critical accuracy uplift, misses redirected or scatter.
      def stat(chance):
       tot=0
       for k in range(1,pool+1):
        kept=max(1,k*.5) if chance else 0
        tot+=math.comb(pool,k)*p**k*(1-p)**(pool-k)*(kept*crit+(k-kept)*normal)
       return round(tot*fall(w,d)/100,3)
      rows.append([i,ammo,d,sk,n,iv(v,93 if i==242 else 89),dt,dr,pool,round(100*p),round(pool*p,3),round(100*(1-p)**pool,4),stat(False),stat(True)])
 csvout('bursts',rows)
def edges():
 rows=[['pid','ammo','d','fall_pct','eyes196','eyes31','head196','head31','torso196','torso31','normal_DT5_DR40_hit']]
 for w in W:
  if w['ammo'] not in (95,614):continue
  mat=[sample(w,v)[0] for v in ['196','31']]
  for d in range(1,w['rng']+1):
   rows.append([w['pid'],w['ammo'],d,fall(w,d),*[int(a[j,d-1]) for j in [0,1,5] for a in mat],round(damage(w,5,40,5,d),3)])
 csvout('shotgun',rows)
if __name__=='__main__':economy();bursts();edges()

