from pathlib import Path as P
import hashlib,sys,json,struct,zlib,re,copy
root=P(__file__).resolve().parents[1]
def load(k):return json.loads((root/('00_'+k+'.json')).read_bytes())
d=load('LIVE_BALANCE_SNAPSHOT');b=d['target_b_d_installed'];c=load('SNAPSHOT_CHECKSUMS');s=load('SCENARIOS_v1_1')
def sha(x):return hashlib.sha256(x).hexdigest()
for k,x in c['stage0_outputs'].items():
 if k.startswith('00_'):assert sha((root/k).read_bytes())==x,k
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

assert sha((root/'00_SCENARIOS_v1_1.json').read_bytes())=='9f761ee22ba23a11d0f8f0c0777f89ae5d7df2492420523b3a732b0fb7eb8e6c'
for rec in b['hooks_and_scripts']['scripts']:
 for q in rec['ssl_candidates']:
  f=root.parents[1]/q['ssl_path']
  if not f.is_file() or sha(f.read_bytes())!=q['ssl_sha256']:print('source drift',f)
a=d['target_a_rc195_factory']
for k,g in b['items'].items():
 assert len(g)==len(a['items'][k])
 for x,y in zip(g,a['items'][k]):assert all(y[t]==x[t] for t in x if t!='name_ru')
print('A/B settings differences',[k for k in b['inis'] if b['inis'][k]['values']!=a['inis'].get(k,{}).get('values')])
print('All reference assertions passed')

