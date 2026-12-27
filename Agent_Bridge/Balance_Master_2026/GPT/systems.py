from data_gpt import *
from itertools import product
from combat import hit
# Conditional table, raw head chance includes range/part. Fixed input to isolate modifiers.
M=[['role','class','d','raw','night_delta','arm','heavy','before_cover','after','interaction_night_cover']]
def chance(who,cl,d,raw,night,arm,z):
 cq=I('mods/combat_ballistics.ini')['cqbpenalty']
 y=raw-20*night-20*arm
 e=max(0,d-{'short':8,'long':16,'heavy':18}[cl])*(1+(cl=='short'))
 if who=='':y=min(y+4-e,{'short':84,'long':84,'heavy':82}[cl]-e//2)
 y=max(0,min(y,75 if arm else 95))
 if d<3 and cl!='short':y=max(min(15,y),y-int(cq[who+cl+'d'+str(d)]))
 return hit(y,z*15 if d>=3 else 0,False)
for who,cl,d0,r,n,h,z in product(['','npc','party'],['short','long','heavy'],s['mandatory_cross_mechanic_scenarios'][0]['distances_hex'],[30,60,90,120],range(2),range(2),range(2)):
 if h and cl!='short' or z and d0<3 or cl=='short' and d0>18:continue
 y=lambda q,v:chance(who,cl,d0,r,q,h,v)
 M.append([who or 'player',cl,d0,r,20*n,h,z,y(n,0),y(n,z),y(1,1)-y(1,0)-y(0,1)+y(0,0)])
save('m1.csv',M)
C=I('mods/companion_revive.ini')['bleedoutv3']
S=[['maxhp','depth','adjust','fatal','pass_to_native','extra_hits20_to_fatal','band','rounds_en6','post_sec']]
for hp,dep,adj in product([40,70,100,160],[0,10,15,16,50,51,89,90,94,95,99,100,104,105,119,120],[0,-5,-10]):
 lim=max(90,min(120,80+math.ceil(hp/4)+adj));band='light' if dep<=15 else ('serious' if dep<=50 else 'critical')
 val=lambda k:int(C[band+k])
 S.append([hp,dep,adj,lim,int(dep>=lim),max(0,math.ceil((lim-dep)/20)),band,math.ceil(1.5*(val('turnsbase')+6//val('turnsendiv'))),val('postbasesec')+6*val('postperensec')])
save('m3.csv',S)
cfg=I('ecco_config/barter.ini')
dem={int(t):{int(x.split('*')[0]):float(x.split('*')[1]) for x in l.split('|')} for t,l in cfg['towndemand'].items()}
def val(t,D,A,delta,perk,goods,sell=False):
 y=0
 for pid,num in goods:
  i=items[pid];w=i['cost'] if sell else {40:300,144:550}.get(pid,i['cost'])
  mult=min(.6,.35*(1+.008*D)*(1-.0015*A)*(1+.15*perk)*float(cfg['price_per_type'][str(i['type_id'])])) if sell else max(.65,.8*(175+A)/(120+D)*(1-.25*perk)*(1+.2*delta))
  y+=num*w*mult*dem.get(t,{}).get(pid,1)
 return math.floor(y+.5)
routes=[(1,93,40,29,8),(4,93,80,34,10),(14,154,120,358,24)]
R=[['build','stage','barter','merchant','difficulty','before','sale_pid','sale','ammo_pid','buy_ammo_and_one_stim','after','weight_delta','after_without_loot','cash_needed_from_merchant','ammo_pack','after_ammo_only_no_sale']]
for a in s['archetypes']:
 for j,(t,A,D,am,l) in enumerate(routes):
  st=list(a['progression'].values())[j]
  for diff in (-1,0,1):
   pay=val(t,D,A,diff,0,[(am,1),(40,1)]);sale=val(t,D,A,diff,0,[(l,1)],True)
   cap=st['caps']
   R.append([a['id'],j+1,D,A,diff+1,cap,l,sale,am,pay,cap+sale-pay,items[am]['weight']-items[l]['weight'],cap-pay,max(0,sale-pay),items[am]['pack_size'],cap-val(t,D,A,diff,0,[(am,1)])])
save('routes.csv',R)
G=[['town','M','D','master','difficulty','recipe','buy_in','sell_out','margin','sell_out_minus_sell_in','minutes','weight_delta_no_tool']]
recipes=b['craft']['config/pbs_craft.ini']['values']
for t,A in [(1,93),(4,93),(14,154)]:
 for D,pk,df,name in product([40,80,120,180,300],[0,1],[-1,0,1],['223_ap','762_ap','stimpak','super_stimpak']):
  r=recipes['recipe '+name]
  def pair(p):return tuple(map(int,p.split('|')[0].split(':'))) if ':' in p else (int(p),1)
  ins=[pair(x) for k,x in r.items() if k.startswith('input')];outs=[pair(r['output'])]
  v0=lambda goods,ss:val(t,D,A,df,pk,goods,ss)
  buy=v0(ins,0);sale=v0(outs,1)
  G.append([t,A,D,pk,df+1,name,buy,sale,sale-buy,sale-v0(ins,1),r['time'],sum(items[p]['weight']*n for p,n in outs)-sum(items[p]['weight']*n for p,n in ins)])
save('craft.csv',G)
F=[['skill','pickpocket','attempt','wpen','adjusted','roll','catch_if_success','catch_if_failure','net_success_no_crits','caught_no_crits','fail_unseen_no_crits']]
for sk,pk,at,E in product([40,80,120,160],range(2),[1,2,5,10],[0,15,30,45]):
 m=-at-2*(1-pk);e=E*65//100 if pk else E
 p=max(0,min(95,sk+m-e-6))/100;cs=min(100,-m+e*40//100)/100;cf=min(100,18-m+e)/100
 F.append([sk,pk,at,E,e,*[round(x,5) for x in (p,cs,cf,p*(1-cs),p*cs+(1-p)*cf,(1-p)*(1-cf))]])
save('theft.csv',F)
T=[['FA','Doctor','kit','effective_doc','limb','eye','FA_cap','FA_p_LK5','FA_at_least_one_in3','expected_minutes_to_one_FA','FA_mean_normal','Doc_mean_normal']]
for fa,doc,kit in product([0,45,49,50,75,89,90,100,125],[20,35,45,50,59,60,74,75,100],[0,91,409]):
 eff=doc-10+{0:0,91:10,409:30}[kit];p=min(100,max(15,fa))/100
 tier=lambda z:sum(z>=q for q in [50,75,100,125])
 T.append([fa,doc,kit,eff,int(eff>=50),int(eff>=65),50 if fa<50 else 65 if fa<90 else 75,p,round(1-(1-p)**3,5),round(30/p,2),[8,13,18,22,27][tier(fa)],[4,6.5,9,11,13.5][tier(eff)]])
save('m5.csv',T)
print('rows',*[len(z)-1 for z in [M,S,R,G,F,T]])
for z in R[2:10:3]:print(z)
for name in ['223_ap','762_ap','stimpak','super_stimpak']:
 a=[r for r in G[1:] if r[5]==name]
 print(name,max(r[8] for r in a),[r[6:10] for r in a if r[2]==80 and r[3:5]==[0,1]])
for z in F[1:]:
 if z[0]==80 and z[2]==1 and z[3] in [0,45]:print(z)
for t in [40,80,120,180]:
 print('Jet',t,val(7,t,93,0,0,[(259,1)]),val(13,t,154,0,0,[(259,1)],True))

