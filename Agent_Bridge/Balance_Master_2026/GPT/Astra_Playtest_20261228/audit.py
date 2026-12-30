from pathlib import Path
import sys,hashlib,types,json,csv
root=Path(__file__).resolve().parent
r=root.parent/'V32_Rev2'
game=Path('E:/Games/Fallout2_Ultimate/Fallout2_Gameplay')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
module=types.ModuleType('r2')
module.__file__=str(r/'rev2.py')
# Use the approved V32 functions with separately pinned NIGHT VFS inputs.
script=(r/'rev2.py').read_text('utf8')
assert sha(r/'rev2.py').startswith('4aac53854ebc')
script=script.replace("allowed=['04193c5a8c64']","allowed=['ea90c925449f']").replace('4b9a016f39cf','6fd292e8a45c')
exec(compile(script,module.__file__,'exec'),module.__dict__)
f=module
import numpy as np
assert hashlib.sha256(f.V['scripts/gl_combat_ballistics.int']).hexdigest()=='ea90c925449f4c4923a8ccdfa0879709ebe563058ac499032bbf2ecf604475b8'

from collections import Counter
import re
def save(name,rows):
 with (root/name).open('w',encoding='utf-8-sig',newline='') as fp:
  csv.writer(fp).writerows(rows)
def digest(b):return hashlib.sha256(b).hexdigest()
keys=['data/ai.txt','data/party.txt','scripts/gl_pbs_ai.int','scripts/gl_party_equip.int','scripts/gl_combat_ballistics.int','scripts/gl_pbs_apcost.int','scripts/gl_pbs_hitchance_mod.int','scripts/gl_g_grenades_tohit.int','proto/critters/00000062.pro','proto/critters/00000097.pro']
data,src=f.read(keys)
rows=[['path','winner','sha256']]+[[k,src[k],digest(data[k])] for k in keys]
for name in ['mods/combat_ballistics.dat','mods/combat_ballistics.ini','mods/mods_order.txt','ecco_config/combat.ini','mods/fo2tweaks.ini','ddraw.dll','fallout2.exe']:
 rows.append([name,'Gameplay',sha(game/name)])
assert sha(game/'mods/combat_ballistics.dat')=='359e63b29ff2cd0c43a39a4446f8005a1b21031ba572372caecb66d6dbe0e7ab'
for p in ['standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl','Docs/PLAYTEST_20261228_HANDOFF.md','Docs/PATCH_INPUTS.json','Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/REVIEW_ANTIGRAVITY.md']:
 rows.append([p,'master',sha(Path(p))])
save('inputs.csv',rows)
packs=[]
for block in re.split(r'(?m)^\[',data['data/ai.txt'].decode('latin1')):
 if not re.match('PARTY (VIC|SULIK) ',block,re.I):continue
 obj=dict(line.split('=',1) for line in block.splitlines() if '=' in line)
 packs.append([block.split(']')[0]]+[obj[k] for k in ['packet_num','distance','best_weapon','attack_who','min_to_hit']])
assert len(packs)==10
save('profiles.csv',[['name','packet','distance','preference','target','min_hit']]+packs)
for k in keys[-2:]:
 print(k,[f.iv(data[k],i) for i in [0,36,80]])
# R2 and NIGHT share the hero's native light and called-shot formulas.
# d >= 4 except direct contact tests. EcCo via original VFS prototypes.
ws=[f.by[i] for i in (8,10,143,287)]
ec=f.ecco_data(ws)
out=[['version','weapon','ammo','skill','pe','st','ac','light','cover','hex','state','eyes','head','arm_L','arm_R','leg_L','leg_R','groin','torso','native_head_raw','native_eye_raw']]
for w in ws:
 for skill in [80,103,160,250]:
  for pe,ac,st,light,cover in [(8,24,3,0,0),(8,15,3,10,0),(8,15,3,25,15),(9,17,3,10,0),(8,15,5,0,0)]:
   pid=w['pid']
   assert ec[pid]['ammo']==w['ammo'] and all(ec[pid][k]==w[k] for k in ['ac','perk','st','rng'])
   z=f.snap(w,skill,pe,ac,light=light,st=st,cover=cover)
   prev=f.calc(w,'196',[skill],[pe],[ac],light=light,st=st,cover=cover)[0,0,0]
   assert np.all(z[:,0]<=z[:,1]) and np.all(z[:,:5]<=z[:,5:6]) and np.all(np.diff(z,axis=0)>=0)
   for dist in [4,8,9,16,24,30,40,50]:
    if dist>w['rng']:continue
    mod=w['perk']
    far=min(8*pe,4*({58:4,64:5}.get(mod,2)*(pe-2)-dist))
    if mod==64 and dist<8:far=-4*(dist+8)
    base=skill+far+20*(mod==59)-max(0,ac+w['ac'])-light-20*max(0,w['st']-st)
    for t,state in enumerate(['standing','KD','KO']):
     raw=base+40*(t>0)
     for label,vals in [('EcCo',np.clip(raw-np.array([60,40,30,20,30,0]),0,95)),('FIX196',prev[t,:,dist-1]),('R2=NIGHT hero',z[t,:,dist-1])]:
      out.append([label,pid,w['ammo'],skill,pe,st,ac,light,cover,dist,state,*vals[[0,1,2,2,3,3,4,5]],raw-40,raw-60])
save('zones.csv',out)
print('zones',len(out)-1)
assert f.snap(f.by[10],103,8,24,st=3)[:,:,3].tolist()==[[24,60,66,70,56,92],[35,68,74,78,64,92],[68,74,80,84,72,95]]
assert f.snap(f.by[8],103,9,17,st=3,light=10)[:,1,7].tolist()==[60,68,74]
for w in ws:
 assert not f.snap(w,103,8,24,st=3,legal=False).any()
 assert f.snap(w,250,8,15,arm=20).max()<=75
 assert f.snap(w,103,8,15,blind=True,light=40).min()>=0
# Two possible upstream orders. P2 reconstruction only, not a hook trace.
p2=[['raw','ac','night','order','arg0','arg7','NIGHT','keep_EcCo_near','erase_EcCo_near','P2_proposal']]
for raw,armor in [(51,22),(92,22),(93,22),(103,22),(126,10)]:
 for light in [10,25,40]:
  total=raw+armor
  for order in ['EcCo first','grenades first']:
   a0=min(95,total if order=='EcCo first' else total-20)
   near=max(0,min(95,total-20-light))
   no_near=max(0,min(95,total-light))
   result=near if a0==min(total-20,95) else a0
   p2.append([raw,armor,light,order,a0,total,result,near,no_near,no_near if a0!=min(total-20,95) and a0==min(total,95) else result])
edge=[i[-1] for i in p2[1:] if i[3]=='EcCo first' and i[2]==40 and i[5] in (114,115)]
assert edge==[74,55],edge
save('p2.csv',p2)
print('P2 cases',len(p2)-1)
