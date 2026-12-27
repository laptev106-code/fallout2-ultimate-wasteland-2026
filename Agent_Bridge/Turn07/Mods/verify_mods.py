from vm import *
import json,re
from collections import Counter
import configparser,itertools
def profile_matrix(g):
 v,*_=build_profile_vfs(str(g));base=set(v)
 for n in ('master.dat','critter.dat','patch000.dat'):
  if (g/n).is_file():base.update(read_dat2_directory(str(g/n)))
 cfg=configparser.ConfigParser();cfg.read(g/'mods/npcarmor.ini',encoding='cp1251')
 lst=rb(v[r'art\critters\critters.lst']).decode('latin1').split('\n')

 for sect in cfg.sections():
  if not sect.isdigit():continue
  j=cfg[sect]
  arm=set([int(j['Default']) & 4095]+[int(j.get(k,cfg['Default'].get(k,j['Default'])))&4095 for k in cfg['ArmorTypes']])
  for a,w in itertools.product(sorted(arm),map(int,j['WeaponAnims'].split(','))):
   n=lst[a].split(',')[0].strip().lower()
   char=chr(99+{11:16,15:17}.get(w,w))
   obs=''.join(last for last in 'abcd' if (f'art\\critters\\{n}{char}{last}.frm') in base or all((f'art\\critters\\{n}{char}{last}.fr{rot}') in base for rot in range(6)))
   yield (int(j['PID']),a,w,n,char,obs)

def sliced(vm,name):
 _,a,_,z=vm.tab[name];return [(op,val) for p,(op,val,end) in vm.ins.items() if a<=p<z]
def hooks(vm):
 ins=sliced(vm,'start')
 return {(ins[i-2][1],vm.fns[ins[i-1][1]]) for i,(op,_) in enumerate(ins) if op.startswith('REGISTER_HOOK_PROC')}
def test():
 proof={}
 hd=G.parent/'Fallout2_HD'
 armor=VM('npcarmor')
 for g in G,hd:
  rows=list(profile_matrix(g));assert len(rows)==345
  gaps={(a,w) for pid,a,w,n,c,frames in rows if not frames}
  assert len(gaps)==25 and all(len(r[-1]) in (0,4) for r in rows)
  denied={(a,w) for a in range(162) for w in range(16) if armor.run('known_missing_pair',a,w)}
  assert gaps==denied
  for a,w in gaps:
   armor.art=lambda x:0;assert armor.run('missing_pair',0x1000000+a,w)==1
   armor.art=lambda x:1;assert armor.run('missing_pair',0x1000000+a,w)==0
  proof[g.name]={'armor_rows':len(rows),'unique_gaps':len(gaps),'tested_pairs':162*16}
 assert {q[0] for q in hooks(armor)}=={25,26,24,48}
 n=VM('npc_variety')
 assert all(n.run('get_script_class',q)==0 for q in (1119,74,336,447,468,348,747,1150,350,409,410,799))
 assert n.run('get_script_class',35)==n.run('get_script_class',1372)==2
 assert n.run('crowd_pid',0x1000000+398,336,0)==0 and n.run('crowd_pid',0x1000000+144,468,0)==0
 for gender,body in ((0,{39,40,41,43,48}),(1,{33,36,37})):
  assert set(n.arr[n.run('build_pool',6,2,gender,0)])==body
 forbidden={26,38,42,56,69,74,77,78,83,84,87,91,92,93,95,96,138,139,153}
 for m in (6,7,8,9,10,15,18,19,23,26,29,30,31,38,45,62,70,88,103,112,150):
  for cls,gender,armorflag in itertools.product(range(1,6),(0,1),(0,1)):
   pool=n.arr[n.run('build_pool',m,cls,gender,armorflag)]
   assert pool and not(set(pool)&forbidden)
 for keep,change,load,legacy in itertools.product((0,100),(False,True),(False,True),(0,4,5)):
  n=VM('npc_variety');n.cfg['KeepClassicPct']=keep;n.change=change;n.loading=load
  for j in range(22):n.add(id=52+j)
  n.add(id=90,pid=65,sid=1119,fid=39)
  if legacy:n.saved['NV_MAPS'+str(legacy)]=n.new({6:1})
  n.run('apply_variety_on_map');counts=Counter(q['fid'] for q in n.cr.values())
  assert n.cr[90]['fid']==39 and all(v<=2 for k,v in counts.items() if k!=43)
  changed=(change and not load and legacy==0 and keep==0)
  assert bool(n.hooks)==changed
  assert n.arr[n.saved['NV_MAPS5']].get(6,0)==int(changed or legacy==5)
  state=[q['fid'] for q in n.cr.values()]
  if changed:n.run('apply_variety_on_map');assert [q['fid'] for q in n.cr.values()]==state
 proof['npc']={'map_fixtures':24,'pool_fixtures':420,'retains_NV5':True}
 k=VM('invenfilter');k.g[61]=32
 for mode,event in itertools.product((0x10000,0x110000,0x10800,0x110800),(0,1,2)):
  k.mode=mode;k.calls=[];k.run('KeyPressHook',event,32,at=0x558c,stop=0x5724)
  assert k.calls==(['key_drop_release'] if event==0 else ['key_drop_press'] if event==1 and not(mode&0x100000) else [])
 proof['filter']={'press_release_fixtures':12,'source':'hash-locked INT script only'}
 for lang,enc in [('russian','cp1251'),('english','latin1')]:
  data=(O/'text'/lang/'game/ukeys.msg').read_bytes().decode(enc)
  assert re.findall(r'^\{(\d+)\}\{\}\{[^{}]+\}\r?$',data,re.M)==[str(i) for i in range(100,112)]
  assert all(q in data for q in ('F4:','F9:','F5:','F8:'))
  assert ('клавиши' in data if lang=='russian' else data.isascii())
 k=VM('keyshelp');ins=sliced(k,'create')
 assert [ins[i-1][1] for i,(op,_) in enumerate(ins) if op=='MESSAGE_STR_GAME']==list(range(100,112))
 assert b'ukeys.msg' in k.b and not re.search(rb'[\xc0-\xff]{5,}',k.b)
 proof['keyshelp']={'ids':'100..111','external_strings':12,'encodings':['cp1251','latin1']}
 g=VM('g_grenades_anywhere')
 assert {q[0] for q in hooks(g)}=={42,36,31,5,27} and b'objects_in_radius' not in g.b
 for code in ('record_hit','explosion_handler','settle_hits'):
  assert not any(op=='SET_SFALL_RETURN' for op,v in sliced(g,code))
 for case in ('hit','wall','preview','zero','cancelled','party','owner','otherhit','gone','dead','reused','wrongthrow'):
  g=VM('g_grenades_anywhere');g.g[0]=623;g.g[1]=1;g.add(id=50);g.add(id=51)
  if case=='party':g.party=[50]
  g.hook=[int(case=='preview'),911,500,502,50,623,int(case!='wrongthrow')];g.run('explosion_handler')
  g.hook=[51 if case=='otherhit' else 50,800 if case=='owner' else 911,0 if case=='zero' else 5]
  if case!='wall':g.run('record_hit')
  if case!='cancelled':g.cr[50]['hp']-=5
  if case=='gone':g.actors.remove(50);del g.cr[50]
  if case=='dead':g.cr[50]['dead']=1
  if case=='reused':g.cr[50]['pid']+=10
  g.run('settle_hits');g.run('settle_hits')
  assert g.hooks==([(50,84,911)] if case=='hit' else []),(case,g.hooks)
 proof['grenades']={'cases':12,'source_recompiled_baseline_sha256':sha((T/'gl_g_grenades_anywhere.int').read_bytes())}
 b=(G/'ddraw.dll').read_bytes()
 assert sha(b)=='6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22'
 assert b==(hd/'ddraw.dll').read_bytes()
 pe=struct.unpack_from('<I',b,60)[0]; opt=pe+24
 base=struct.unpack_from('<I',b,opt+28)[0];sections=opt+struct.unpack_from('<H',b,pe+20)[0]
 def off(va):
  for i in range(struct.unpack_from('<H',b,pe+6)[0]):
   vs,rva,rs,rp=struct.unpack_from('<4I',b,sections+40*i+8)
   if rva<=va-base<rva+rs:return rp+va-base-rva
  raise AssertionError(va)
 h,t=struct.unpack_from('<II',b,0x197370);ptr=off(t)
 assert h==60 and b[ptr:b.index(b'\0',ptr)]==b'hs_buildsfxweapon' and b[0x197384:0x197398]==bytes(20)
 d=read_dat2_directory(str(G/'mods/rpu_y_ecco.dat'))
 src=extract_dat2_file(d[r'scripts\gl_weapon_sfx_variation.int']);out=VM('weapon_sfx_variation')
 assert sha(src)=='9fc028e6b781d3954d32f58c5c0290efd16744440967f4af55606d36d7baca40'
 assert src[0xe2d]==61 and out.b==src[:0xe2d]+bytes([60])+src[0xe2e:]
 assert hooks(out)=={(60,'buildsfxweapon_handler')}
 proof['sound']={'hook':60,'single_changed_byte':'0xe2d','dll_sha256':sha(b)}
 return proof
if __name__=='__main__':print(json.dumps(test(),indent=2))
