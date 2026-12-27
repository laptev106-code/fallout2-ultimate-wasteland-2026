"""Small offline regression harness for the exact compiled Fallout INT subset
exercised here. It interprets integer ops and branches; all engine calls below
use fixtures, never a game process or a save. Unknown opcodes fail closed.
"""
from common import *
import operator,random
def u4(b,off):return struct.unpack_from('>I',b,off)[0]
ops={};oi=0x8000
for h in ('opcodes.h','oplib.h','opextra.h'):
 s=(D/'sslc'/h).read_text('latin1')
 if h=='opextra.h':
  s=re.sub(r'#if \(FALLOUT_VERSION == 2\)\s*(.*?)#else.*?#endif',r'\1',s,flags=re.S)
 for name in re.findall(r'^\s*O_([A-Za-z0-9_]+)',s.split('enum {')[1].split('}')[0],re.M):
  if name not in ('END_CORE','END_LIB','END_OP'):ops[oi]=name.replace("TS_","");oi+=1
assert ops[0x8164]=='GAME_LOADED' and ops[0x8040]=='BWAND' and ops[0x8262]=='REGISTER_HOOK_PROC'
def tab(b):
 r={}
 n=u4(b,42); base=46+24*n
 for i in range(n):
  off,flag,_,_,pos,argc=struct.unpack_from('>6I',b,46+24*i)
  name=b[base+off:b.index(b'\0',base+off)].decode('cp1251')
  r[name]=(i,pos,argc,u4(b,46+24*(i+1)+16) if i+1<n else len(b))
 return r

def decode(b,extra=()):
 strings=46+24*u4(b,42)
 strings+=u4(b,strings)+8
 ins={};a=u4(b,62)
 while a<len(b):
  ix=a;opc=struct.unpack_from('>H',b,a)[0];a+=2
  if opc in (0x9001,0xc001,0xa001):
   val=u4(b,a);a+=4
   if opc==0x9001:
    start=strings+val
    val=b[start:b.index(b'\0',start)].decode('cp1251','replace')
   elif opc==0xa001:val=struct.unpack_from('>f',b,a-4)[0]
   elif val>0x7fffffff:val-=0x100000000
   ins[ix]=('CONST',val,a)
  else:ins[ix]=(ops.get(opc,hex(opc)),None,a)
 assert a==len(b)
 return ins
mathops={'EQUAL':operator.eq,'NOT_EQUAL':operator.ne,'LESS':operator.lt,'GREATER':operator.gt,'LESS_EQUAL':operator.le,'GREATER_EQUAL':operator.ge,'BWAND':operator.and_,'BWOR':operator.or_,'ADD':operator.add,'SUB':operator.sub,'MUL':operator.mul,'DIV':lambda a,b:int(a/b)}
class VM:
 def __init__(self,n,buf=None):
  self.b=buf or (O/'scripts'/('gl_'+n+'.int')).read_bytes()
  self.tab=tab(self.b); self.ins=decode(self.b);self.fns=list(self.tab)
  self.g={};self.arr={};self.ix=10000;self.saved={};self.dude=911;self.m=6;self.loading=0;self.mode=0;self.calls=[];self.hooks=[];self.hook=[];self.cr={};self.actors=[];self.party=[];self.cfg={'Enabled':1,'PerModelCap':2,'KeepClassicPct':50,'DebugLog':0}
  self.art=lambda fid:1;self.change=True;self.rng=random.Random(781)
 def new(self,x):
  self.ix+=1;self.arr[self.ix]=x;return self.ix
 def add(self,id=50,pid=54,fid=43,sid=35,gender=0,kill=0,hp=30,**kw):
  self.cr[id]=dict(pid=0x1000000+pid,fid=fid,orig=fid,sid=sid,gender=gender,kill=kill,hp=hp,flags=0,dead=0,head=-1,kind=1)
  self.cr[id].update(kw);self.actors.append(id);return id
 def run(self,name,*args,at=None,stop=None):
  ip=at if at!=None else self.tab[name][1]
  assert at!=None or len(args)==self.tab[name][2]
  st=list(args);rt=[];pop=st.pop
  def take(n):
   if not n:return []
   r=st[-n:];del st[-n:];return r
  for _ in range(400000):
   if ip==stop:return
   loc=ip
   op,val,ip=self.ins[loc]
   if op=='CONST':st.append(val)
   elif op=='PUSH_BASE':pass
   elif op=='POP':pop()
   elif op=='DUP':st.append(st[-1])
   elif op=='SWAP':st[-2],st[-1]=st[-1],st[-2]
   elif op=='IF':
    cond=pop();dest=pop()
    if not cond:ip=dest
   elif op=='WHILE':
    if not pop():ip=pop()
   elif op=='JMP':ip=pop()
   elif op=='NOT':st.append(int(not pop()))
   elif op in mathops:
    y=pop();x=pop();st.append(int(mathops[op](x,y)) if type(x)!=str else mathops[op](x,y))
   elif op=='D_TO_A':
    if self.ins[ip][0]=='SWAPA':return pop()
    rt.append(pop())
   elif op=='CALL':
    proc=pop();arity=pop();params=take(arity)
    assert ip==rt.pop()
    fun=self.fns[proc]; self.calls.append(fun)
    if fun in ('key_drop_press','key_drop_release'):st.append(0)
    else:st.append(self.run(fun,*params))
   elif op=='FETCH':j=pop();st.append(st[j])
   elif op=='STORE':j=pop();st[j]=pop()
   elif op=='FETCH_GLOBAL':st.append(self.g.get(pop(),0))
   elif op=='STORE_GLOBAL':j=pop();self.g[j]=pop()
   elif op=='GET_GAME_MODE':st.append(self.mode)
   elif op=='CUR_MAP_INDEX':st.append(self.m)
   elif op=='DUDE_OBJ':st.append(self.dude)
   elif op=='ART_EXISTS':st.append(self.art(pop()))
   elif op in ('CREATE_ARRAY','TEMP_ARRAY'):
    flag=pop();size=pop();st.append(self.new({} if size==-1 else [0]*size))
   elif op=='SAVE_ARRAY':arr=pop();key=pop();self.saved[key]=arr
   elif op=='LOAD_ARRAY':st.append(self.saved.get(pop(),0))
   elif op=='LEN_ARRAY':st.append(len(self.arr[pop()]))
   elif op=='GET_ARRAY_KEY':k=pop();a=self.arr[pop()];st.append(k if isinstance(a,list) else list(a.keys())[k])
   elif op=='GET_ARRAY':k=pop();a=self.arr[pop()];st.append(a[k] if isinstance(a,list) else a.get(k,0))
   elif op=='SET_ARRAY':
    v=pop();key=pop();a=self.arr[pop()];a[key]=v
   elif op=='RESIZE_ARRAY':
    k=pop();a=self.arr[pop()];a[:]=a[:k]+[0]*max(k-len(a),0)
   elif op=='FREE_ARRAY':del self.arr[pop()]
   elif op=='SCAN_ARRAY':
    v=pop();arr=self.arr[pop()];st.append(arr.index(v) if v in arr else -1)
   elif op=='LIST_AS_ARRAY':assert pop()==0;st.append(self.new(self.actors[:]))
   elif op=='GET_PARTY_MEMBERS':assert pop()==0;st.append(self.new(self.party[:]))
   elif op=='GET_INI_SETTING':st.append(self.cfg[pop().split('|')[-1]])
   elif op=='PARTY_MEMBER_OBJ':pid=pop();st.append(next((i for i in self.party if self.cr[i]['pid']==pid),0))
   elif op=='GET_CRITTER_STAT':
    stat=pop();x=self.cr[pop()];st.append(x[{34:'gender',35:'hp'}[stat]])
   elif op=='CRITTER_STATE':st.append(self.cr[pop()]['dead'])
   elif op=='OBJ_TYPE':st.append(self.cr[pop()]['kind'])
   elif op=='OBJ_ART_FID':st.append(0x1000000+self.cr[pop()]['fid'])
   elif op=='OBJ_PID':st.append(self.cr[pop()]['pid'])
   elif op=='CRITTER_INVEN_OBJ':take(2);st.append(0)
   elif op=='RANDOM':hi=pop();lo=pop();st.append(self.rng.randint(lo,hi))
   elif op=='GET_PROTO_DATA':
    off=pop();pid=pop();c=next(x for x in self.cr.values() if x['pid']==pid)
    st.append(c[{404:'head',8:'orig'}[off]])
   elif op=='METARULE':
    arg=pop();rule=pop();assert rule in (22,51);st.append(self.loading if rule==22 else self.cr[arg]['kill'])
   elif op=='METARULE3':
    rule,id,fid,zero=take(4);assert rule==107 and zero==0
    if self.change:self.cr[id]['fid']=fid&4095
    st.append(0)
   elif op.startswith('SFALL_METARULE'):
    params=take(int(op[-1]));fn=pop()
    if fn=='get_sfall_arg_at':st.append(self.hook[params[0]])
    elif fn=='get_object_data':st.append(self.cr[params[0]][{36:'flags',128:'sid'}[params[1]]])
    elif fn=='set_object_data':
     assert params[1]==84;self.hooks.append(tuple(params));st.append(0)
    elif fn=='tile_refresh_display':self.hooks.append(tuple([fn]));st.append(0)
    else:raise AssertionError(fn)
   else:raise AssertionError((name,hex(loc),op,st[-10:]))
  raise TimeoutError(name)
