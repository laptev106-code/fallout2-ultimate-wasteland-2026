from data_gpt import *
ce=P('E:/Projects/Fallout2_DevKit/repos/fallout2-ce/src')
names=re.findall(r'^\s*PERK_(\w+),',(ce/'perk_defs.h').read_text(),re.M)
defs=re.findall(r'\{ nullptr, nullptr, (.*?) \}',(ce/'perk.cc').read_text())
assert names[5]=='BONUS_RATE_OF_FIRE' and names[105]=='THIEF'
ps=[]
for i,line in enumerate(defs[:119]):
 r=[int(a,0) for a in line.split(', ')]
 for idx,k in [(2,'level'),(7,'type'),(8,'skill2'),(9,'skill2mag')]:
  r[idx]=int(I('sfall/perks.ini').get(str(i),{}).get(k,r[idx]))
 ps.append(r)
chars='ST PE EN CH IN AG LK'.split()
A=[['id','perk','ranks','minlevel','stat','modifier','param1','threshold1','logic','param2','threshold2',*chars,'other_same_level_gate']]
for i,p in enumerate(ps):
 alt=[j for j,q in enumerate(ps) if j!=i and p[1]>0 and q[1]>0 and p[2]==q[2] and p[2]<100]
 A.append([i,names[i],*p[1:],','.join(map(str,alt))])
save('perk_gates.csv',A)
Z=[['build','level','sum','budget_if_effective','AP_base','SP_ce_gross','main_assumed','start_tag','goal','min_SP_for_main_alone','perk_gate_failures_without_boosts','weapon_below_ST']]
for a in s['archetypes']:
 st=a['special'];g=int('Gifted'in a['traits']);G=int('Good Natured'in a['traits'])
 h,p,e,ch,i,ag,l=st.values()
 init=[4*ag,4*ag,20+2*(ag+h),10+p+2*i,3*ag,6*ch][int(a['id'][1])-1]-10*g+15*G+20
 for row in a['progression'].values():
  fail=[];lv=row['level']
  for name in row['perks']:
   j=names.index(name.upper().replace(' ','_'));t=ps[j]
   problems=([f'Lv{t[2]}'] if t[2]>lv else [])+[f'{k}{v}'for k,v in zip(chars,t[10:]) if v>st[k]]
   if problems:fail.append(name+' '+'+'.join(problems))
  z=init;cost=0
  while z<row['main_skill']:
   cost+=1+sum(z>=q for q in (101,126,151,176,201));z+=2
  Z.append([a['id'],lv,sum(st.values()),40+7*g+int('Small Frame' in a['traits']),5+ag//2,(lv-1)*(5+2*i-5*g),a['tags'][0],init,row['main_skill'],cost,', '.join(fail),','.join(str(k) for k in row['weapons_pid'] if items[k]['min_st']>h)])
save('builds.csv',Z)
for z in Z[1:]:
 if z[-2] or z[9]>z[5]:print(z[0],z[1],z[5:10],z[-2:])
print('slots',len(ps),'level310+',[(k,names[k])for k,p in enumerate(ps) if p[1]>0 and p[2]>99])
Q=[['pid','name','class','static_objects_7_maps','map_script_or_container','recipe_keys','worldmap_wielded_refs']]
ob=list(csv.DictReader((here/'objects.csv').open(encoding='utf-8-sig')))
wm=raw(r'data\worldmap.txt').decode('latin1')
for row in b['items']['weapon']+b['items']['ammo']+b['items']['armor']:
 k=row['pid'];f=[y for y in ob if y['type']=='0' and int(y['pid'])==k]
 recipes=[n for n,r in b['craft']['config/pbs_craft.ini']['values'].items() if r.get('output','').split(':')[0]==str(k)]
 Q.append([k,row['name_en'],row.get('access_class',row['type']),sum(int(y['count'])for y in f),','.join(sorted(set(y['map']+'/'+(y['parent'] or y['script'] or y['tile'])for y in f))),','.join(recipes),len(re.findall(r'Item:\s*'+str(k)+r'\(wielded',wm,re.I))])
save('access.csv',Q)
print('direct',sum(int(z[3]>0)for z in Q[1:130]),'at least one',sum(bool(z[3] or z[5] or z[6]) for z in Q[1:130]))
for z in Q[1:]:
 if z[0] in [350,392,396,358,610,615,642,143]:print(z[:4],z[-2:])

