"""Run from master with py -3.13 -B. No writes outside this folder."""
from pathlib import Path
import csv, hashlib, collections
root=Path(__file__).resolve().parent
game=Path('E:/Games/Fallout2_Ultimate/Fallout2_Gameplay')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for row in csv.DictReader((root.parent/'inputs.csv').open(encoding='utf-8-sig')):
    if row['winner']=='Gameplay':assert sha(game/row['path'])==row['sha256'],row
# Reuse only the audited R2 bootstrap. Do not execute report/CSV writes.
boot=(root.parent/'audit.py').read_text(encoding='utf8').split('from collections import Counter')[0]
ns={'__file__':str(root.parent/'audit.py')}
exec(compile(boot,'r2_boot','exec'),ns)
f=ns['f']
rows=[r for r in csv.DictReader((root.parent.parent/'V32_Rev2/catalog.csv').open(encoding='utf-8-sig')) if r['mode']=='6' and r['Final_cases'] and int(r['PID']) not in (574,576)]
assert len(rows)==57
data,src=f.read({f.key(int(r['PID'])) for r in rows})
def sim(ap,cost,mag,ammo,load,rule,n=10):
    stock=mag;carry=0;prev=False; firing=[]; used=[]
    for turn in range(n):
        bank=ap+carry; k=0;spent=False
        while True:
            if stock<ammo:
                if bank<load:break
                stock=mag;bank-=load
            else:
                discount=int(prev and not spent and cost>=4)
                if bank<cost-discount:break
                bank-=cost-discount;stock-=ammo;k+=1;spent|=bool(discount)
        carry=min(2,bank)
        prev=bool(k and (rule=='always' or rule=='alternate' and not spent or rule=='zero' and not spent and not carry))
        firing.append(k);used.append(int(spent))
    return firing,used
rules=['base','always','alternate','zero']
table=[]
for row in rows:
    pid=int(row['PID']);slot=int(row['mode_slot']);p=data[f.key(pid)]
    assert src[f.key(pid)]==row['source']
    mag=f.iv(p,117); cost=f.iv(p,89+4*(slot-1)); load=1 if f.iv(p,101)==65 else 3
    ammo={24:2,406:2,15:2,233:2,648:2,396:3,397:3}.get(pid,1)
    assert mag>0
    assert cost>0 and mag>=ammo
    for aimed in range(2):
        for ap in range(6,13):
            trials=[sim(ap,cost+aimed,mag,ammo,load,r) for r in rules]
            sums=[sum(t[0]) for t in trials]
            assert all(not (x and y) for t in trials[2:] for x,y in zip(t[1],t[1][1:]))
            table.append([pid,slot,ap,aimed,cost+aimed,mag,ammo,load,*sums,*[''.join(map(str,t[0])) for t in trials]])
with (root/'shots.csv').open('w',newline='',encoding='utf8') as fp:
    w=csv.writer(fp);w.writerow(['pid','slot','AP','aimed','cost','mag','ammo','reload',*rules,*['turns_'+r for r in rules]]);w.writerows(table)
print('modes/pids/rows',len(rows),len({r[0] for r in table}),len(table))
for i in range(9,12):
    diff=[(r[i]-r[8])/r[8] for r in table if r[8]]
    print(rules[i-8],'mean/max gain %',round(sum(diff)/len(diff)*100,2),round(max(diff)*100,2),'improved/worse',sum(d>0 for d in diff),sum(d<0 for d in diff),'max',max((r[i]/r[8],r[:12]) for r in table if r[8]))
for r in table:
    if r[0] in (8,10,143,392) and r[2] in (8,9,10) and (not r[3] or r[0]==10):print(r[:5],r[8:12],r[12],r[15])
