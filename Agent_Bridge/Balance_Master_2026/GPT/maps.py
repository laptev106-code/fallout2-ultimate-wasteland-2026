from data_gpt import *
scripts=[x.decode('latin1').split(';')[0].strip().lower() for x in raw(r'scripts\scripts.lst').splitlines()]
scens=raw(r'proto\scenery\scenery.lst').splitlines()
@functools.cache
def scenery(k):
 f=scens[k-1].decode().strip().lower()
 return u(raw('proto\\scenery\\'+f),32)
def parse(name):
 r=raw('maps\\'+name+'.map')
 pos=236+4*(u(r,32)+u(r,48))+40000*sum(not(u(r,40)&i) for i in [2,4,8])
 def get():
  nonlocal pos
  pos+=4
  return u(r,pos-4)
 refs=[]
 for kind in range(5):
  n=get(); assert 0<=n<10000,(kind,n,pos)
  for q in range((n+15)//16):
   for j in range(16):
    typ=get()>>24;pos+=4+{1:8,2:4}.get(typ,0)
    idx=u(r,pos+4);pos+=56
    if 16*q+j<n and idx>=0:refs.append(scripts[idx])
   pos+=8
 nt=get();cnt=0;rows=[]
 def obj(parent='',count=1):
  nonlocal pos
  start=pos;pid=u(r,pos+44);k=pid&0xffffff;t=pid>>24
  tile=u(r,pos+4);idx=u(r,pos+68);num=u(r,pos+72)
  assert 0<=num<=1000 and 0<=t<=5,(name,start,pid,num)
  pos+=88
  if t==1:pos+=40
  if t==0:pos+=4*{3:2,4:1,5:1,6:1}.get(items[k]['type_id'],0)
  if t==2:pos+=4*{0:1,1:2,2:2,3:2,4:2}.get(scenery(k),0)
  if t==5 and 16<=k<=23:pos+=16
  who=scripts[idx] if 0<=idx<len(scripts) else ''
  if t in [0,1]:rows.append([name,t,k,tile,who,parent,count,u(r,start+116) if t==1 else ''])
  for _ in range(num):obj(who or str(pid),get())
 for elev in range(3):
  n=get();cnt+=n
  assert 0<=n<=100000,n
  for i in range(n):obj()
 assert cnt==nt and pos==len(r),(cnt,nt,pos,len(r))
 return rows,refs
if __name__=='__main__':
 for name in ['denbus1','kladwtwn','newr1','vctyctyd','navarro','sfchina','encfite']:
  try:
   rows,refs=parse(name);print(name,len(rows),len(refs),[x[4] for x in rows if x[1]==1][:7])
  except Exception as e:print(e)

