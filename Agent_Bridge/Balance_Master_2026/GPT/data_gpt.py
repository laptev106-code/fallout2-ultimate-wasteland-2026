from pathlib import Path as P
import sys,json,re,struct,hashlib,zlib,csv,math,random,collections,statistics,functools
here=P(__file__).resolve().parent
root=here.parents[2]
def load(k):return json.loads((here.parent/('00_'+k+'.json')).read_bytes())
d=load('LIVE_BALANCE_SNAPSHOT');b=d['target_b_d_installed'];c=load('SNAPSHOT_CHECKSUMS');s=load('SCENARIOS_v1_1')
I=lambda name:b['inis'][name]['values']
def save(name,rows):
 with (here/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
items={x['pid']:x for group in b['items'].values() for x in group}
sys.path.insert(0,str(root/'tools'))
import engine_full_audit as engine
game=P('D:/Games/Fallout2_Ultimate/Fallout2_Gameplay')
def sha(x):return hashlib.sha256(x).hexdigest()
v,*_=engine.build_profile_vfs(game)
def raw(name):
 x=v[name]
 if x['is_disk']:return P(x['disk_path']).read_bytes()
 with open(x['archive'],'rb') as f:f.seek(x['offset']);r=f.read(x['pack_size'])
 return zlib.decompress(r) if x['packed'] else r
def u(r,i):return struct.unpack_from('>i',r,i)[0]

