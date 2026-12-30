"""AI-A: isolated decision table. No emulator, no save reads."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parent

def shots(ap,base,cost,mag=10,reserve=10):
    # Single fire, one ammo PID; base reload=3. No aiming, perks or swaps.
    out=[]
    for _ in range(2):
        n=0
        while True:
            if mag and ap>=cost:
                ap-=cost; mag-=1; n+=1
            elif not mag and reserve and ap>=3:
                mag=min(reserve,10); reserve-=mag; ap-=3
            else: break
        out.append(n)
        ap=base+min(2,ap)
    return out

def ag16(ap,base,cost,mag=10):
    if ap<=2:return False
    stay,step=(shots(ap-i,base,cost,mag) for i in [0,1])
    return step[0]>=stay[0] and sum(step)>=sum(stay)

def gate(new,*,ap=9,base=8,cost=4,mag=10,kind='hostile',distance='stay_close',actor='party',
         loaded=False,down=False,blocked=False,door=False,front=True,back=True,visible=True,
         melee=False,range_ok=True,lost_line=False,contact=False,leaves_close=False):
    if loaded or down or actor!='party' or distance=='stay' or ap<=2 or door or blocked or not front:return False
    if not melee and not ag16(ap,base,cost,mag):return False
    if kind=='ally':return False
    if new:
        if kind!='hostile' or not visible or not back or contact:return False
        if distance=='stay_close' and leaves_close:return False
        if not melee and (not range_ok or lost_line):return False
    return True

tests=[
 ('clear',{},1,1),('civilian',dict(kind='neutral'),1,0),('ally',dict(kind='ally'),0,0),
 ('vic8',dict(ap=8),0,0),('vic9',dict(ap=9),1,1),('one round spare point',dict(ap=10,mag=1),1,1),('reload and fire twice',dict(ap=11,mag=1),0,0),
 ('reload',dict(ap=8,mag=0),1,1),('wall past ally',dict(back=False),1,0),
 ('wall in front',dict(front=False),0,0),('door',dict(door=True),0,0),
 ('occupied',dict(blocked=True),0,0),('line lost',dict(lost_line=True),1,0),
 ('out of range',dict(range_ok=False),1,0),('unseen',dict(visible=False),1,0),
 ('stay close boundary',dict(leaves_close=True),1,0),('snipe',dict(distance='snipe',leaves_close=True),1,1),
 ('stay',dict(distance='stay'),0,0),('charge melee',dict(melee=True,distance='charge'),1,1),
 ('melee in contact',dict(melee=True,contact=True),1,0),('enemy turn',dict(actor='enemy'),0,0),
 ('bystander turn',dict(actor='npc'),0,0),('first callback after load',dict(loaded=True),0,0),
 ('incapacitated',dict(down=True),0,0),('no reserve',dict(ap=2),0,0)]
rows=[['case','before','after']]
for case,kw,old,new in tests:
    actual=[int(gate(flag,**kw)) for flag in [False,True]]
    assert actual==[old,new],(case,actual,old,new)
    rows.append([case,*actual])
with (root/'sidestep.csv').open('w',newline='') as fp:csv.writer(fp).writerows(rows)
print('cases',len(tests),'vetoed',sum(b-c for _,b,c in rows[1:]))
assert shots(8,8,4)==[2,2] and shots(7,8,4)==[1,2]
assert shots(9,8,4)==[2,2] and shots(8,8,4)==[2,2]
assert shots(9-1-1,8,4)==[1,2] # a second, native step falls outside AG16
with (root/'profiles.csv').open(encoding='utf-8-sig') as file:
    packs=list(csv.DictReader(file))
assert len(packs)==10
n=0
for pack in packs:
    for ap in range(3,13):
        for base in range(6,11):
            for cost in [3,4,5,6]:
                for mag in [0,1,2,10]:
                    kw=dict(ap=ap,base=base,cost=cost,mag=mag,distance=pack['distance'])
                    ok=gate(True,**kw)
                    assert ok==gate(False,**kw)
                    assert not gate(True,kind='neutral',**kw)
                    assert not gate(True,actor='npc',**kw)
                    n+=1
print('single-mode grid',n)
