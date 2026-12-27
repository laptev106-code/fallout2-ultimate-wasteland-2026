from data_gpt import *
import numpy as np
lst=raw(r'proto\critters\critters.lst').decode('latin1').splitlines()
def proto(k):
 path='proto\\critters\\'+lst[k-1].split(',')[0].lower()
 r=raw(path);assert (u(r,0)&0xffffff)==k
 return [u(r,48+4*i)+u(r,188+4*i) for i in range(35)]
cfg=I('ecco_config/combat.ini')
sg=I('mods/combat_ballistics.ini')['shotgunfalloff']
def falloff(a,d):
 keys={95:[(4,None),(8,'buckshotshortpct'),(12,'buckshotmidpct'),(16,'buckshotlongpct'),(999,'buckshotextremepct')],614:[(10,None),(16,'slugmidpct'),(22,'sluglongpct'),(999,'slugextremepct')],641:[(5,None),(10,'dragonmidpct'),(999,'dragonlongpct')]}
 return next(int(sg[t]) if t else 100 for n,t in keys.get(a,[(999,None)]) if d<=n)
def eff(w,am,t,mode,fin=False,bypass=False,mult=1,hostile=1):
 a=items.get(am,{})
 typ=int(cfg['damage_type'].get(str(am),cfg['damage_type'].get(str(w['pid']),w['dmg_type'])))
 dt,dr=t[17+typ],t[24+typ]
 mod=a.get('dr_mod',0)+(int(cfg['attack_modes'].get('dr_adjust_'+str(mode),0)) if mode!=5 or typ==0 else 0)
 if bypass:dt,dr=dt//5,dr//5
 else:
  if w['perk']==60:dt=dt//5
  if fin:dr+=30
 dt=max(0,dt+.13*min(mod,0))
 dr=min(100,max(0,dr+mod))
 return dt,(1-dr/100)*a.get('dmg_mult',1)/max(1,a.get('dmg_div',1))*mult*hostile
def cost(pid,am):
 if am not in items:return items[pid]['cost'] if items[pid]['attack_mode1']==5 else 0
 return int(cfg['ammocost'].get(str(pid),1))*items[am]['cost']/max(1,items[am]['pack_size'])
def means(w,am,t,mode,d):
 dt,f=eff(w,am,t,mode);pct=falloff(am,d);out=[]
 for n in range(w['dmg_min'],w['dmg_max']+1):
  x=max(0,n-dt)*f;i=int(x)
  def rounded(z):return max(1,(z*pct+50)//100) if z else 0
  out.append(rounded(i)*(1-x+i)+rounded(i+1)*(x-i))
 return round(statistics.mean(out),3)
targets=[54,188,250,291,288]
rows=[['pid','name','class_hint','mode','type','AP','distance','range','ammo','base_cost_per_unit_attack','burst_nominal','dt_type']+['net_hit_'+str(i) for i in targets]]
for w in b['items']['weapon']:
 for m in '12':
  mode=w['attack_mode'+m]
  if not mode:continue
  ammo=[a['pid'] for a in b['items']['ammo'] if a['caliber']==w['caliber'] and w['caliber']] or [-1]
  for am in ammo:
   for dist in ([1,5,6,9,10,11,13,17,23] if w['caliber']==11 else [1]):
    if dist>w['range'+m] and dist>1:continue
    rows.append([w['pid'],w['name_en'],w['access_class'],m,mode,w['ap'+m],dist,w['range'+m],am,round(cost(w['pid'],am),2),w['burst_rounds'],w['dmg_type']]+[means(w,am,proto(t),mode,dist) for t in targets])
save('weapons.csv',rows)
print('curves',len(rows)-1,len(set(x[0] for x in rows[1:])))
N=5000;horizon=12
def sim(pid,am,t,p,ap,dist,crit,fin,frac,enemy,walk=0):
 w=items[pid];idx='2' if frac and w['attack_mode2']==7 else '1'
 mode=w['attack_mode'+idx];apc=w['ap'+idx];q=int(cfg['ammocost'].get(str(pid),1));cap=w['mag_size']
 assert apc>0 and dist<=w['range'+idx] and mode not in (7,8) or (frac and mode==7)
 mag=cap//q if am>0 else 1000
 a0=eff(w,am,t,mode,fin,False,1,enemy);a1=eff(w,am,t,mode,fin,True,2,enemy)
 pct=falloff(am,dist);rngs=[np.random.default_rng(k) for k in s['seeds']]
 def rand():return np.concatenate([r.random(N//len(rngs)) for r in rngs])
 aps=np.zeros(N,int);hp=np.full(N,t[7]);turn=np.zeros(N,int);shots=np.zeros(N,int)
 rem=0;left=mag;reserve=1;bur=w['burst_rounds'] if frac else 1
 for z in range(1,horizon+1):
  points=ap+rem;move=min(points,walk);walk-=move;points-=move;aps+=(hp>0)*move
  while True:
   if not left:
    if points<3 or not reserve:break
    points-=3;aps+=(hp>0)*3;left=mag;reserve-=1
   if points<apc:break
   points-=apc;aps+=(hp>0)*apc;spent=min(bur,left);left-=spent;shots+=(hp>0)*spent
   # Identical uniforms for normal / critical, compare paired changes
   hit=rand()<p;cr=rand()<crit
   landed=max(1,int(spent*frac+.5)) if frac else 1
   dmg=np.zeros(N,int)
   for i in range(landed):
    use=cr & (i<(landed+1)//2)
    rawd=np.concatenate([r.integers(w['dmg_min'],w['dmg_max']+1,N//len(rngs)) for r in rngs])
    dmg+=np.floor(np.maximum(0,rawd-np.where(use,a1[0],a0[0]))*np.where(use,a1[1],a0[1])+rand()).astype(int)
   hp-=np.where(hit&(dmg>0),np.maximum(1,(dmg*pct+50)//100),0)
   turn[(hp<=0)&(turn==0)]=z
  rem=min(points,2)
  if not left and not reserve:break
 rate=[np.mean((turn>0)&(turn<=z)) for z in (1,2,3)]
 return [*map(lambda a:round(float(a),4),rate),*[int(np.sort(np.where(turn,turn,99))[int(N*r)-1]) for r in (.5,.9)],round(float(np.mean(turn==0)),4),round(float(shots.mean()),2),round(float(shots.mean()*cost(pid,am)),2),round(float(np.mean(np.where(turn>0,turn-1,horizon))),2),round(float(aps.mean()),2),*sum((wilson(p) for p in [*rate,np.mean(turn==0)]),[])]
def wilson(p):
 z=1.96
 return [round(float((p+z*z/(2*N)+sign*z*(p*(1-p)/N+z*z/(4*N*N))**.5)/(1+z*z/N)),5) for sign in (-1,1)]
out=[['case','pid','ammo','hp','p_hit','AP','d','crit_proxy','finesse','burst_fraction','difficulty_factor','p1','p2','p3','median','p90','unresolved12','units','base_cost','enemy_turns_max12','APspent','L1','U1','L2','U2','L3','U3','Lfail','Ufail']]
def test(label,pid,am,t,p=.75,ap=9,dist=1,crit=0,fin=False,frac=0,enemy=1,walk=0):
 out.append([label,pid,am,t[7],p,ap,dist,crit,fin,frac,enemy]+sim(pid,am,t,p,ap,dist,crit,fin,frac,enemy,walk))
for arche in s['archetypes']:
 for j,st in enumerate(arche['progression'].values()):
  t=proto([54,188,250][j])
  for pid in st['weapons_pid']:
   w=items[pid]
   for am in ([i for i in st['ammo_pid'] if items[i]['caliber']==w['caliber']] or [-1]):
    test(arche['id']+'_'+str(j+1),pid,am,t,ap=5+arche['special']['AG']//2,dist=min(8,w['range1']),fin='Finesse' in arche['traits'])
for pid,am in [(8,29),(10,34),(10,615),(143,363),(143,642),(350,610),(392,358),(394,358),(396,38),(15,39),(235,38),(407,38),(45,-1),(25,-1),(115,-1),(234,-1)]:
 for p in [.45,.75,.95]:
  for ap in [8,9,10]:
   test('patrol',pid,am,proto(250),p,ap,min(10,items[pid]['range1']))
for am in [95,614,641]:
 for dist in s['mandatory_cross_mechanic_scenarios'][1]['distances_hex']:
  test('12ga',242,am,proto(188),dist=dist)
for pid,am in [(9,29),(23,35),(242,95),(12,36),(395,359)]:
 for frac in [0.25,0.5,1]:
  for crit in [0,.15]:test('burst',pid,am,proto(188),dist=5,frac=frac,crit=crit)
for pid,am in [(143,363),(350,610),(392,358),(396,38)]:
 for fin in [False,True]:
  for crit in [0,.15,.4]:test('boss',pid,am,proto(288),fin=fin,crit=crit,dist=10)
for f in [.75,1,1.25]:test('hostile',392,358,proto(188),enemy=f,dist=10)
for k,ref in enumerate([217,140,250,288]):
 t=proto(ref)
 print('crit',ref,t[7],t[17],t[24])
 for pid in [8,10,143,242,350,392,407,115,25,45]:
  w=items[pid];dist=[10,14,18,12][k]
  test('real_'+str(ref),pid,w['ammo_pid'],t,dist=min(w['range1'],dist),walk=max(0,dist-w['range1']))
for st in s['stages']:
 for e in st['enemy_groups']:
  t=proto(54);t[7]=e['typical_hp'];t[17],t[24]=e['dt_dr_normal']
  for pid in [8,10,143,242,350,392,407,115,25,45]:
   w=items[pid];dist=e['range_hex']
   if w['dmg_type']!=0:continue
   test(e['id'],pid,w['ammo_pid'],t,dist=min(w['range1'],dist),walk=max(0,dist-w['range1']))
save('ttk.csv',out)
armor=[['pid','vs','ammo','mult','expected_landed','expected_turn_p50']]
for a in b['items']['armor']:
 t=[0]*35
 for key,idx in [('dt',17),('dr',24)]:
  for i,name in enumerate('normal laser fire plasma electrical emp explode'.split()): t[idx+i]=a[key][name]
 for pid in [8,9,10,24,15,394,392,242]:
  w=items[pid]
  for mult in [.75,1,1.25]:
   am=w['ammo_pid'];dt,f=eff(w,am,t,w['attack_mode1'],hostile=mult)
   val=statistics.mean(max(0,z-dt)*f for z in range(w['dmg_min'],w['dmg_max']+1))
   armor.append([a['pid'],pid,am,mult,round(val,3),round(val*.5,3)])
save('armor.csv',armor)
ex=[['scenario','weapon','ammo','armor','one_enemy_weapon','mean_damage_received_unbounded','if_three']]
for j in out[1:]:
 if not j[0].startswith('A'):continue
 k=int(j[0][-1])-1;aprot=list(s['archetypes'][int(j[0][1])-1]['progression'].values())[k]['armor_pid']
 ew=[10,9,15][k]
 val=next(z[-1] for z in armor if z[0]==aprot and z[1]==ew and z[3]==1)*j[19]
 ex.append([j[0],j[1],j[2],aprot,ew,round(val,2),round(3*val,2)])
save('exposure.csv',ex)
print('cases',len(out)-1)
for x in out[1:]:
 if x[0] in ('hostile','A1_RIFLEMAN_1') or (x[0]=='patrol' and x[4]==.75 and x[5]==9) or (x[0]=='12ga' and x[6] in [4,10,11]):print(x[0],x[1:3],x[6],x[11:21])

