from maps import *
from deep_balance_audit import _procedures
ce=P('E:/Projects/Fallout2_DevKit/repos/fallout2-ce/src')
selected=['denbus1','kladwtwn','newr1','vctyctyd','navarro','sfchina','encfite']
allmaps=[];errors=[];maprefs=collections.defaultdict(set)
for k in sorted(v):
 if not(k.startswith('maps\\') and k.endswith('.map')):continue
 n=k[5:-4]
 try:rows,refs=parse(n)
 except Exception as e:errors.append((k,str(e)));continue
 allmaps.extend(rows)
 for z in refs:maprefs[z].add(n)
print('maps',len({x[0] for x in allmaps}),len(errors),errors[:2])
save('map_errors.csv',[['map','error']]+errors)
save('objects.csv',[['map','type','pid','tile','script','parent','count','hp_map']]+[x for x in allmaps if x[0] in selected])
for n in selected:
 rows=[x for x in allmaps if x[0]==n]
 print(n,'N',len([x for x in rows if x[1]==1]),'40/144/41',*[sum(x[6] for x in rows if x[1]==0 and x[2]==pid) for pid in (40,144,41)])
hooks=[];skill=collections.defaultdict(set);perks=collections.defaultdict(set);invalid=[]
for k in sorted(v):
 if not k.startswith('scripts\\') or not k.endswith('.int'):continue
 name=k[8:];r=raw(k)
 try:body=min(_procedures(r).values());count=u(r,42);pool=46+24*count
 except Exception:invalid.append(k);continue
 code=r[body:]
 for m in re.finditer(rb'\xc0\x01(..)(..)\xc0\x01\x00\x00(..)\x82([\x62\x7d])',code,re.S):
  hid=int.from_bytes(m[2]);proc=int.from_bytes(m[3])
  if proc>=count or hid>100 or m[1]!=bytes(2):continue
  off=pool+u(r,46+proc*24)
  hooks.append([hid,name,'spec' if m[4]==b'}' else 'regular',r[off:r.index(0,off)].decode('latin1'),body+m.start(),v[k]['source']])
 for m in re.finditer(rb'\xc0\x01\x00\x00\x00([\x00-\x11])(?:\x80[\xaa\xab]|\xc0\x01....\x80\xac)',code,re.S):skill[m[1][0]].add(name)
 for m in re.finditer(rb'\xc0\x01\x00\x00\x00\x00\x80\xbf\xc0\x01\x00\x00\x00(.)\x80\xf3',code,re.S):perks[m[1][0]].add(name)
print('int skip',invalid,'registrations',len(hooks))
save('hooks.csv',[['hook','script','type','proc','byte','source']]+sorted(hooks))
for hid in []:print(hid,','.join(x[1][3:-4]+('/S' if x[2]=='spec' else '') for x in hooks if x[0]==hid))
rows=[]
for i,n in enumerate('Small Big Energy Unarmed Melee Throwing FirstAid Doctor Sneak Lockpick Steal Traps Science Repair Speech Barter Gambling Outdoorsman'.split()):
 refs=skill[i];places=set().union(*(maprefs[z] for z in refs))
 rows.append([i,n,len(refs),len(places),','.join(sorted(places)),','.join(sorted(refs))])
print("skill rows",len(rows))
save('skills.csv',[['id','skill','int_literal','maps_by_script','maps','scripts']]+rows)
names=dict((int(i)-101,n) for i,n in re.findall(r'\{(\d+)\}\{\}\{([^}]*)\}',raw(r'text\russian\game\perk.msg').decode('cp1251')))
defs=re.findall(r'\{ nullptr, nullptr, (.*?) \}',(ce/'perk.cc').read_text())
rows=[]
for i,line in enumerate(defs[:119]):
 parts=[int(a,0) for a in line.split(', ')]
 override=I('sfall/perks.ini').get(str(i),{})
 rows.append([i,names.get(i,'?'),parts[1],override.get('level',parts[2]),len(perks[i]),str(override),','.join(sorted(perks[i]))])
print('perks',len(rows),sum(x[2]>0 for x in rows),[x[:5] for x in rows if x[0] in [1,5,23,24,30,81,95]])
save('perks.csv',[['id','name','ranks_ce','lvl_ce_overrides','literal_dude_refs','ini','scripts']]+rows)

print("unique",len(set((x[0],x[1],x[2],x[3]) for x in hooks)))
for n in selected:
 print(n,collections.Counter(x[2] for x in allmaps if x[0]==n and x[1]==1).most_common(3))

