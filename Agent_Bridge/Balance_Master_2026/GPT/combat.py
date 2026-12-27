from pathlib import Path
import json,itertools
p=Path(__file__).resolve().parents[1]
b=json.loads((p/'00_LIVE_BALANCE_SNAPSHOT.json').read_bytes())['target_b_d_installed']
ini=b['inis']['mods/combat_ballistics.ini']['values']
c={k:int(v) for k,v in ini['cover'].items() if v.isdigit()}
assert (c['algorithm'],c['covertorsomode'],c['coverlowchanceguard'],c['mindistance'])==(2,2,1,3)
def hit(x,z,t):
 penalty=(2*z+1)//3 if t else z
 return x-max(0,min(penalty,x//3,x-c['coverguardthreshold']))
n=0
for x,z,t in itertools.product(range(96),[0,6,12,15],[0,1]):
 y=hit(x,z,t);assert min(x,15)<=y<=x and y>=x-x//3
 if x:assert hit(x-1,z,t)<=y
 n+=1
print(n,[(x,hit(x,15,0),hit(x,15,1)) for x in [10,15,20,30,45,88,95]])
g=ini['shotgunfalloff']
def pct(i,d):
 for limit,k in {95:[(4,None),(8,'buckshotshortpct'),(12,'buckshotmidpct'),(16,'buckshotlongpct'),(99,'buckshotextremepct')],614:[(10,None),(16,'slugmidpct'),(22,'sluglongpct'),(99,'slugextremepct')],641:[(5,None),(10,'dragonmidpct'),(99,'dragonlongpct')]}[i]:
  if d<=limit:return int(g[k]) if k else 100
n=0
for w in b['items']['weapon']:
 if w['caliber']!=11:continue
 for i in [95,614,641]:
  for amount in range(1,101):
   last=amount
   for d in range(1,w['range1']+1):
    y=max(1,(amount*pct(i,d)+50)//100)
    assert 1<=y<=last
    last=y;n+=1
print(n,[(d,[pct(i,d) for i in [95,614,641]]) for d in (4,5,6,9,10,11,13,17,23)])
