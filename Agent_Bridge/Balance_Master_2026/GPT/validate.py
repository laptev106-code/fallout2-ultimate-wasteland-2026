from pathlib import Path as P
import hashlib,sys,json,struct,zlib,re,copy
root=P(__file__).resolve().parents[1]
def load(k):return json.loads((root/('00_'+k+'.json')).read_bytes())
d=load('LIVE_BALANCE_SNAPSHOT');b=d['target_b_d_installed'];c=load('SNAPSHOT_CHECKSUMS');s=load('SCENARIOS')
def sha(x):return hashlib.sha256(x).hexdigest()
for k,x in c['stage0_outputs'].items():assert sha((root/k).read_bytes())==x,k
sys.path.insert(0,str(root.parents[1]/'tools'))
import engine_full_audit as engine
p=P('D:/Games/Fallout2_Ultimate/Fallout2_Gameplay')
for f,k in [('fallout2.exe','d_exe'),('ddraw.dll','d_ddraw_dll'),('mods/mods_order.txt','d_mods_order'),('mods/combat_ballistics.dat','combat_ballistics_d')]:
 assert sha((p/f).read_bytes())==c[k+'_sha256'],k
for f,x in b['inis'].items():assert sha((p/f).read_bytes())==x['sha256'],f
for drive,k in [('E','e_mods_order'),('E','combat_ballistics_e')]:
 f='mods/mods_order.txt' if 'order' in k else 'mods/combat_ballistics.dat'
 assert sha((P(str(p).replace('D:',drive+':'))/f).read_bytes())==c[k+'_sha256']
for f,k in [('manifest.json','manifest'),('files.iss','files_iss')]:assert sha((root.parents[1]/'installer/release_stage'/f).read_bytes())==c[k+'_sha256']
v,*_=engine.build_profile_vfs(p)
def raw(name):
 x=v[name]
 if x['is_disk']:return P(x['disk_path']).read_bytes()
 with open(x['archive'],'rb') as f:f.seek(x['offset']);r=f.read(x['pack_size'])
 return zlib.decompress(r) if x['packed'] else r
for x in b['independent_10_pid_spot_check']:assert sha(raw(x['vfs_path']))==x['raw_sha256']
for x in b['hooks_and_scripts']['scripts']:assert sha(raw(x['int_path']))==x['int_sha256']
for kind,fields in [('weapon','anim_code dmg_min dmg_max dmg_type range1 range2 proj_pid min_st ap1 ap2 crit_fail perk burst_rounds caliber ammo_pid mag_size'),('ammo','caliber pack_size ac_mod dr_mod dmg_mult dmg_div'),('armor','ac')]:
 for x in b['items'][kind]:
  r=raw(x['vfs_path']);assert int.from_bytes(r[:4],'big')==x['pid']
  for i,key in enumerate(fields.split()):assert struct.unpack_from('>i',r,57+4*i)[0]==x[key],(x['pid'],key)
  if kind=='armor':assert list(struct.unpack_from('>14i',r,61))==list(x['dr'].values())+list(x['dt'].values())
 print(kind,len(b['items'][kind]))
print('VFS',len(v),'INT',len(b['hooks_and_scripts']['scripts']),'INI',len(b['inis']))
for st in s['stages']:
 print([(m,'maps\\'+m in v) for m in re.findall(r'\w+\.map',st['map_ref'])])
weapons,ammo=[{x['pid']:x for x in b['items'][k]} for k in ('weapon','ammo')]
fix=copy.deepcopy(s);bad=0
for char in fix['archetypes']:
 for stage,row in char['progression'].items():
  ids=row['ammo_pid'];new=[i for i in ids if i in ammo and any(weapons[j]["caliber"]==ammo[i]["caliber"] for j in row["weapons_pid"])]
  for wid in row['weapons_pid']:
   w=weapons[wid]
   if w['caliber'] and not any(ammo[i]['caliber']==w['caliber'] for i in new):new.append(w['ammo_pid'])
  if ids!=new:
   bad+=1;print(char['id'],stage,ids,new);row['ammo_pid']=new
  assert all(not weapons[j]['caliber'] or any(ammo[i]['caliber']==weapons[j]['caliber'] for i in new) for j in row['weapons_pid'])
print('changed',bad)
print(fix['mandatory_cross_mechanic_scenarios'][1])

fix['scenarios_version']='stage1-controls-v1.1'
fix['mandatory_cross_mechanic_scenarios'][1]['distances_hex']=[1,4,5,6,8,9,10,11,12,13,16,17,22,23]
fix['scope']='Synthetic controls only. No campaign or build legality claims. Common per-weapon test: 1 full magazine and 1 reserve magazine, each compatible ammo separately. No bonus ammo in economy.'
out=root/'00_SCENARIOS_v1_1.json'
blob=(json.dumps(fix,ensure_ascii=False,indent=2)+'\n').encode()
if not out.exists():out.write_bytes(blob)
assert out.read_bytes()==blob
print(sha(blob))

