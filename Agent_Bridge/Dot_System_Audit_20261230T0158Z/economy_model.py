"""UWE economy verification; Python 3 standard library. Read-only default; python -B economy_model.py
Optional --coverage prints CSV to stdout instead of JSON. Deterministic, no RNG/network, no imports from the game.
Static nominal prices (not in-game wallet/stock). Paths override via --profile. Never writes to the game."""
from pathlib import Path
import re, hashlib, struct,zlib, math
P=Path('E:/FALLOUT Ult pjt')
G=Path('E:/Games/Fallout2_Ultimate/Fallout2_Gameplay')
D=G/'mods'
sha=lambda b:hashlib.sha256(b).hexdigest()
import argparse,csv,configparser,json,sys
arg=argparse.ArgumentParser();arg.add_argument('--profile',type=Path,default=G);arg.add_argument('--coverage',action='store_true');args=arg.parse_args();G=args.profile;D=G/'mods'
from collections import defaultdict, Counter
idx=defaultdict(list)
order=[G/'master.dat',G/'critter.dat',G/'DATA',G/'sfall.dat']+sorted(G.glob('patch*.dat'))+[D/s.strip() for s in (D/'mods_order.txt').read_text('utf-8-sig').splitlines() if s.strip() and not s.strip().startswith(';')]
for f in order:
 if f.is_dir():
  for ff in f.rglob('*'):
   if ff.is_file(): idx[ff.relative_to(f).as_posix().lower()].append((f,ff))
 elif f.is_file():
  with f.open('rb') as h:
   h.seek(-8,2); sz,ar=struct.unpack('<II',h.read(8));h.seek(-8-sz,2);t=h.read(sz)
  n=struct.unpack_from('<I',t)[0];pos=4
  for i in range(n):
   nl=struct.unpack_from('<I',t,pos)[0];pos+=4; k=t[pos:pos+nl].decode('cp1252',errors='replace').lower().replace(chr(92),'/');pos+=nl
   flag,un,cs,offset=struct.unpack_from('<BIII',t,pos);pos+=13; idx[k].append((f,(flag,un,cs,offset)))
def data_at(x):
 f,d=x
 if isinstance(d,Path):return d.read_bytes()
 flag,un,cs,offset=d
 with f.open('rb') as h:h.seek(offset);b=h.read(cs)
 return zlib.decompress(b) if flag else b
def read(k): return data_at(idx[k][-1])
def ini(text):
 c=configparser.ConfigParser(interpolation=None,strict=False)
 c.read_string('\n'.join(l.split(';')[0].strip() for l in text.splitlines()))
 return c
def cfg(rel): return ini((G/rel).read_bytes().decode('utf-8-sig',errors='replace'))
def shaf(rel):return sha((G/rel).read_bytes())
bar=cfg('ecco_config/barter.ini'); rest=cfg('mods/survival_rest.ini');misc=cfg('ecco_config/misc.ini');loot=cfg('ecco_config/loot.ini');theft=cfg('mods/dynamic_theft.ini')
ch=bar['SELL'];bu=bar['BUY'];ty=bar['PRICE_PER_TYPE'];town={int(t):{int(a):float(b) for a,b in (pair.split('*') for pair in v.split('|'))} for t,v in bar['TOWNDEMAND'].items()}
craft=ini(read('config/pbs_craft.ini').decode('latin1'));recipes={k:craft[k] for k in craft if k.startswith('Recipe ')}
fl=[l.strip().lower().split(';')[0] for l in read('proto/items/items.lst').decode('latin1').splitlines() if l.strip()]
def pro(pid):
 b=read('proto/items/'+fl[pid-1]);pid0=struct.unpack_from('>I',b)[0];assert pid0==pid,(pid,pid0)
 return struct.unpack_from('>I',b,32)[0],struct.unpack_from('>I',b,48)[0]
def rq(t):
 p,_,q=t.partition(':');return int(p),int(q) if q else 1
rows=[]
def row(i,cat,src,promise,file,h,dep,method,ev,st='code',fid=''):
 rows.append(dict(zip('stable_id category source promise profile mode active_file sha256 dependencies method evidence status finding_id'.split(),[i,cat,src,promise,'Gameplay','UWE',file,h,dep,method,ev,st,fid])))
def active(k):return str(idx[k][-1][0].name)+':'+k,sha(read(k))
def supply(B,M):
 def sell(t):return min(float(ch['MaxPriceCoef']),float(ty[str(t)])*float(ch['Bias'])*(1+B*float(ch['DudeSkillCoef']))*(1+M*float(ch['MerchantSkillCoef'])))
 buy=max(float(bu['MinPriceCoef']),float(bu['Bias'])*(float(bu['MerchantSkillOffset'])+M)/(float(bu['DudeSkillOffset'])+B))
 def quote(pid,side,city=-1):
  typ,val=pro(pid);bm=rest['Stimpaks']
  if pid in (40,144):
   if side=='buy':val=int(bm['StimpakCost' if pid==40 else 'SuperStimpakCost'])
   else:val={40:150,144:350}[pid]
  return val*town.get(city,{}).get(pid,1)*(buy if side=='buy' else sell(typ))
 return buy,sell,quote
runs={};recgrid={k:[] for k in recipes}
rr=lambda n:math.floor(n+0.5)
for M in [35,60,95]:
 for B in [20,80,120]:
  buy,sell,q=supply(B,M);margins=[]
  for name,r in recipes.items():
   po,qo=rq(r['output']);inputs=[[rq(t) for t in s.split('|')] for k,s in r.items() if k.startswith('input') and k[5:].isdigit()]
   mat=sum(min(q(p,'buy')*n for p,n in alternatives) for alternatives in inputs)
   opp=sum(min(q(p,'sell')*n for p,n in alternatives) for alternatives in inputs)
   sold=q(po,'sell')*qo; margins.append(sold-mat);recgrid[name].append([M,B,round(sold-mat,3),round(sold-opp,3)])
  # 5 Jet: aggregate round by transaction; 1 Stimpak, 1 sealed 10mm JHP pack for cash outlays, neutral vendor (no stock claim).
  buy5=rr(5*q(259,'buy',7));sell5=rr(5*q(259,'sell',13));medical=rr(q(40,'buy'));box=rr(q(29,'buy'))
  runs[f'M{M}/B{B}']={'buy':round(buy,6),'sell_weapon':round(sell(3),6),'recipesPositive':sum(x>0 for x in margins),'jet5':sell5-buy5,'stim':medical,'10mmPack':box,'net_after_example_costs':sell5-buy5-medical-box}
pids={rq(r['output'])[0] for r in recipes.values()}|{rq(t)[0] for r in recipes.values() for k,v in r.items() if re.fullmatch(r'input\d+',k) for t in v.split('|')}
for pid in pids:pro(pid)
m,b,q=supply(80,60);kit={};bag={}
for pid in (47,91,408,409):
 t,val=pro(pid);high=int(misc['HEALING_SKILLS'][f'skill_item_{pid}'].split(',')[-1]);frac=float(bar['MISC_ITEM_CHARGES_COST_FRACTION'][str(pid)])
 kit[pid]={j:rr(val*b(t)*(1-frac+frac*j/high if j>0 else 1)) for j in (0,1,high)}
for pid in [16,40,144,259,29]:
 t,val=pro(pid);# qty full/unloaded, neutral town. In-container Stimpak uses runtime purchase base (also used for BUY).
 raw=int(rest['Stimpaks']['StimpakCost']) if pid==40 else int(rest['Stimpaks']['SuperStimpakCost']) if pid==144 else val
 bag[pid]={'loose':round(q(pid,'sell'),3),'bag_minus_container_pre_round':raw,'delta_raw':round(raw-q(pid,'sell'),3)}
for k,r in recipes.items():row('ECO:RECIPE:'+k[7:],'craft',k,'nominal recipe inputs/output; not proof of available supply',*active('config/pbs_craft.ini'),'gl_pbs_craft; items.lst; PRO; barter.ini','alternative min per ingredient; nine B/M pairs','M,B,purchased margin,opportunity margin='+str(recgrid[k]),'model')
for sec in bar.sections():
 for k,v in bar[sec].items():
  row('ECO:PRICE:'+sec+':'+k,'setting','barter.ini:'+sec,'configured pricing coefficient or demand','ecco_config/barter.ini',shaf('ecco_config/barter.ini'),'gl_pbs_barter','read config; selected pricing path modelled','value='+v,'read-config')
for sec in loot.sections():
 for k,v in loot[sec].items():
  row('ECO:LOOT:'+sec+':'+k,'loot',sec,'map vs corpse economics','ecco_config/loot.ini',shaf('ecco_config/loot.ini'),'gl_pbs_map_tweaks_loot; gl_pbs_critter_loot','read actual config; named binary handlers',k+'='+v,'read-config')
for sec in theft.sections():
 for k,v in theft[sec].items():
  row('ECO:THEFT:'+sec+':'+k,'theft',sec,'detection, jurisdiction or response input','mods/dynamic_theft.ini',shaf('mods/dynamic_theft.ini'),'gl_dynamic_theft; gl_pbs_steal','read actual config and code',k+'='+v,'read-config')
for k,v in misc['CAR_TRAVEL'].items():row('ECO:CAR:'+k,'transport','CAR_TRAVEL','travel resource cost','ecco_config/misc.ini',shaf('ecco_config/misc.ini'),'gl_pbs_car_rebalance','configured per-update coefficients; not measured per-mile',v,'read-config')
facts={'gl_pbs_barter':('barterprice_handler@15E8; item_cost@2284; CALL proc12 args(2) including literal 0 @2368; charges conditional @2526/2544','ECO-BAG;ECO-Q0'),'vcdrtroy':('Node017b/c D538/D644 SET L4|512 before D566/D672 CALL; MSG 750 @3F66/4088','ECO-TROY'),'scmerk':('Node012: 52CE op80CA(stat15), >60; 52F8 MSG155; not 80AA/has_skill, verify opcode table','ECO-MERK'),'gl_dynamic_theft':('dt_scan@52A0; is_town_guard@B4FC; find_nearest_guard@B6A8; play_alert_reaction@9F48; adult fallback; consequences@DB18; E55A,E5FA,E69A=216000 ticks; E922=72000','ECO-GUARD'),'gl_pbs_steal':('steal_hook@2E76 joint DYN_BLK1',''),'gl_pbs_critter_loot':('try_drop_weapons@1CB4, try_reduce_loot@2024',''),'gl_pbs_map_tweaks_loot':('ground/inventory reduction@09C4/0B9C; map_enter@133A',''),'gl_pbs_healing_skills':('apply_kit_charges_to_proto@5760; qa_init_map_kit_charges@6086','ECO-Q0'),'gl_pbs_craft':('recipe_is_available@74C8; 44 recipe definitions',''),'gl_pbs_car_rebalance':('cartravel_hook@352 (fuel per world update, distinct from net wallet)',''),'dcsmitty':('smitty_charge_parts@51FA; alternate upgrade path, not free universal vehicle',''),'gl_survival_rest':('resttimer_hook@976; confirm_sleep@1962, only qualified sleep healing',''),'gl_status_bleeding':('apply_bleed_loss@2002; process_elapsed_time@2BAA; jail itself is not rest','')}
for n,(ev,fi) in facts.items():row('ECO:BIN:'+n,'binary',n,'resolved active packed bytecode',*active('scripts/'+n+'.int'),'Gameplay order/INT','content and procedure anchors',ev,'code',fi)
def findbytes(k,off,seq):return read('scripts/'+k+'.int')[off:off+len(seq)]==seq
anchors=[('scmerk',0x52ce,b'\x80\xca'),('gl_pbs_barter',0x2368,b'\x80\x05'),('gl_pbs_barter',0x2362,b'\xc0\x01\0\0\0\x0c'),('vcdrtroy',0xd538,b'\x80\xc2'),('vcdrtroy',0xd644,b'\x80\xc2'),('vcdrtroy',0xd566,b'\x80\x05'),('vcdrtroy',0xd672,b'\x80\x05')]+[('gl_dynamic_theft',o,b'\xc0\x01'+n.to_bytes(4,'big')+b'\x80\xfc') for o,n in [(0xe55a,216000),(0xe5fa,216000),(0xe69a,216000),(0xe922,72000)]]
assert all(findbytes(*a) for a in anchors),'Source drift: re-evaluate findings; do not treat as game crash'
bag46=q(46,'sell')
for example in bag.values():
 example['paid_for_filled46_minus_empty46']=rr(bag46+example['bag_minus_container_pre_round'])-rr(bag46)
 example['loose_rounded']=rr(example['loose'])
out={'verified_byte_anchors':len(anchors),'neutral_bag46_empty':rr(bag46),'assumptions':'Normal difficulty, no Master Trader, no better party member or dialogue price mod, full ammo packs, no stock/cash/XP guarantees. Merchant skill scenarios are NOT game chapters. No RNG. Per-basket half-up, unsplit transactions. Q0 is artificial unless surviving instance found. Net excludes all other travel/time costs.','scenarios':runs,'kit_final_quotes_0_1_full':kit,'bag_delta_before_independent_rounding':bag,'recipe_count':len(recipes),'material_output_unique_pids':len(pids),'recipe_spike_mk2':recgrid['Recipe TRAP_KIT_SPIKE_MK2'],'towns':len(town),'demand_entries':sum(map(len,town.values())),'coverage_rows':len(rows)}
if args.coverage:
 w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
else: print(json.dumps(out,indent=2))

