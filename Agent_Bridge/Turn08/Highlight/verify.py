"""Read-only fixtures for exact installed/Turn08 INT, not a game-run claim."""
from pathlib import Path
import hashlib,sys,itertools,struct,json,collections,functools
P=Path(r'E:\FALLOUT Ult pjt')
G=Path(r'E:\Games\Fallout2_Ultimate\Fallout2_Gameplay')
H=G.parent/'Fallout2_HD'
S=P/'Agent_Bridge/Turn08/Highlight'
sys.path[:0]=[str(P/'Agent_Bridge/Turn07/Mods'),str(P/'tools')]
from vm import decode,tab,mathops
import engine_full_audit as ea
assert __debug__
sha=lambda b:hashlib.sha256(b).hexdigest()
Q=r'scripts\gl_qol_interface.int';A=r'scripts\gl_highlighting.int'
def archive(path):
 d=ea.read_dat2_directory(path)
 assert list(d)==[A,Q]
 return [ea.extract_dat2_file(d[k]) for k in (A,Q)]
candidate,qo=archive(S/'mods/qa_phase4_input.dat')
original,qref=archive(G/'mods/qa_phase4_input.dat')
assert qref==qo and sha(qo)=='382e4cff9c73b13adc0dd53a1ef0a59e315b4400579ff503fe1c9116e6537399'
assert sha(candidate)=='7ffdd9d14b84d15438044da11e29785e235f848f3ac39b76fee17cbcc1b8ce9a'
if original==candidate:
 original=(S/'checks/fix181_reference.int').read_bytes()
assert sha(original)=='c36b3ade76362b2b8edb5677edf73bbe7ec044346d6fc712dfacfdf8f7b38e74'
hdref=(S/'checks/hd_reference.int').read_bytes() if (S/'checks/hd_reference.int').exists() else (H/'mods/rpu_russian_uncensored.dat'/A).read_bytes()
assert sha(hdref)=='986a988269ab6f3a163c1dc695fe0578c93dcf3d4ccbb4f3f0d751e77a3038d6'
old=(P/'Agent_Bridge/Turn07/Integration/MasterSync/tools_gl_highlighting.int').read_bytes()
assert sha(old)=='7c956734c9029a370a14c3426bcce9730cb246fed059241427b5bbfe3cc59721'
@functools.cache
def table(b):return tab(b),decode(b)
trace=collections.defaultdict(set)
metrics=collections.Counter()
def ini(path):
 return {k:int(v) for ln in path.read_bytes().decode('cp1251').splitlines() if not ln.startswith(';') and '=' in ln for k,v in [ln.split('=',1)]}
hcfg=ini(P/'installer/release_defaults/Fallout2_Gameplay/mods/gl_highlighting.ini')
qcfg=ini(P/'installer/release_defaults/Fallout2_Gameplay/mods/gl_qol_interface.ini')
assert [hcfg[k] for k in ('Doors','EmptyContainers','SkipEmpty','Containers','Scenery')]==[0,1,0,1,0]
class VM:
 def __init__(self,b,**overrides):
  self.t,self.code=table(b);self.fn=list(self.t);self.b=b
  self.role={qo:'qol',candidate:'candidate',original:'original',old:'prior',hdref:'hd'}[b]
  self.g=[0]*21;self.cfg={**(qcfg if b==qo else hcfg),**overrides}
  self.fixed={};self.hooks={};self.mode=0;self.returns=[];self.taps=[];self.saved=0;self.load=1
  self.held=0;self.actors=[101];self.loopdepth={};self.near=3;self.pid=441;self.sub=1;self.locked=1;self.empty=0;self.sight=1;self.flags=0;self.out=0;self.aimed=0;self.elev=0;self.marked=[];self.displays=[];self.windows=0;self.loot=101
  self.run('start');self.load=0
  if b==qo:assert self.hooks=={19:'keypress_handler',20:'mouseclick_handler',31:'reset_loot_state'}
  else:assert self.hooks=={19:'KeyPressHandler',24:'InventoryMoveHandler',27:'RefreshAfterTurn',31:'GameModeChangeHandler'}
 def emit(self,num,*params):
  self.args=list(params);self.ax=0;self.run(self.hooks[num])
 def key(self,key,down=1):self.emit(19,down,key,0)
 def run(self,name,*args):
  _,ip,nargs,end=self.t[name];assert nargs==len(args)
  st=list(args)+[nargs];ret=[-700];pop=st.pop
  def take(n):
   assert len(st)>=n>=0
   if not n:return []
   v=st[-n:];del st[-n:];return v
  base=None
  for _ in range(600000):
   loc=ip
   assert self.t[name][1]<=ip<end,(name,loc,ip,end)
   if self.role in ('candidate','qol'):trace[self.role].add(ip)
   metrics['op']+=1
   op,val,ip=self.code[loc]
   if op=='CONST':st.append(val)
   elif op=='PUSH_BASE':
    assert pop()==nargs and len(st)==nargs;ret.append(-701);base=0
   elif op=='POP':pop()
   elif op=='DUP':st.append(st[-1])
   elif op=='SWAP':st[-2],st[-1]=st[-1],st[-2]
   elif op=='SWAPA':ret[-2],ret[-1]=ret[-1],ret[-2]
   elif op=='IF':
    cond=pop();target=pop(); assert target in self.code
    if not cond:ip=target
   elif op=='WHILE':
    cond=pop(); assert st[-1] in self.code
    h=(len(st),len(ret));assert self.loopdepth.setdefault(loc,h)==h,(name,loc,h,self.loopdepth[loc])
    metrics['loop']+=1
    if not cond:ip=pop()
   elif op=='JMP':ip=pop()
   elif op=='NOT':st.append(int(not pop()))
   elif op in mathops:
    a,b=take(2);v=mathops[op](a,b);st.append(int(v) if type(v)==bool else v)
   elif op=='D_TO_A':ret.append(pop())
   elif op=='A_TO_D':st.append(ret.pop())
   elif op=='POP_TO_BASE':
    assert base==0;st.clear()
   elif op=='POP_BASE':assert ret.pop()==-701;base=None
   elif op=='POP_RETURN':
    assert ret==[-700] and len(st)==1 and base is None,(name,loc,st,ret)
    metrics['returns']+=1;return pop()
   elif op=='CALL':
    proc=pop();argc=pop();params=take(argc)
    assert ip==ret.pop() and argc==self.t[self.fn[proc]][2]
    st.append(self.run(self.fn[proc],*params));metrics['call']+=1
   elif op=='FETCH':idx=pop();assert 0<=idx<len(st);st.append(st[idx])
   elif op=='STORE':idx=pop();v=pop();assert 0<=idx<len(st);st[idx]=v
   elif op=='FETCH_GLOBAL':idx=pop();st.append(self.g[idx])
   elif op=='STORE_GLOBAL':idx=pop();self.g[idx]=pop()
   elif op=='GET_INI_SETTING':
    cfgpath,sec,k=pop().split('|')
    assert (cfgpath,sec)==((r'mods\gl_qol_interface.ini','Settings') if self.b==qo else (r'mods\gl_highlighting.ini','Highlighting'))
    st.append(self.cfg[k])
   elif op=='GET_INI_STRING':assert pop()=='fallout2.cfg|system|language';st.append('russian')
   elif op=='SET_SFALL_GLOBAL':self.saved=pop();assert pop()=='GL_PHIGH'
   elif op=='GET_SFALL_GLOBAL_INT':assert pop()=='GL_PHIGH';st.append(self.saved)
   elif op=='SFALL_VER_MAJOR':st.append(5)
   elif op=='GAME_LOADED':st.append(self.load)
   elif op=='CREATE_ARRAY':assert take(2)==[-1,0];st.append(990)
   elif op=='FIX_ARRAY':assert pop()==990
   elif op=='FREE_ARRAY':assert pop()==990
   elif op=='REGISTER_HOOK_PROC':
    hk,pr=take(2);assert self.t[self.fn[pr]][2]==0;self.hooks[hk]=self.fn[pr]
   elif op=='SET_GLOBAL_SCRIPT_TYPE':assert pop()==1
   elif op=='SET_GLOBAL_SCRIPT_REPEAT':assert pop()==20
   elif op=='GET_GAME_MODE':st.append(self.mode)
   elif op=='GET_SFALL_ARG':st.append(self.args[self.ax]);self.ax+=1
   elif op=='GET_ACTIVE_HAND':st.append(0)
   elif op=='SET_SFALL_RETURN':self.returns.append(pop())
   elif op=='DISPLAY_MSG':self.displays.append(pop())
   elif op=='TAP_KEY':self.taps.append(pop())
   elif op=='DUDE_OBJ':st.append(900)
   elif op=='ELEVATION':st.append(0 if pop()==900 else self.elev)
   elif op=='TILE_NUM':st.append(pop()+3000)
   elif op=='TILE_DISTANCE_OBJS':take(2);st.append(self.near)
   elif op=='TILE_DISTANCE':take(2);st.append(3)
   elif op=='MAKE_STRAIGHT_PATH':assert take(3)[2]==1;st.append(0 if self.sight else 201)
   elif op=='OBJ_TYPE':pop();st.append(0)
   elif op=='OBJ_ITEM_SUBTYPE':pop();st.append(self.sub)
   elif op=='OBJ_PID':pop();st.append(self.pid)
   elif op=='OBJ_IS_LOCKED':pop();st.append(self.locked)
   elif op=='OBJ_IS_OPEN':pop();st.append(0)
   elif op=='CRITTER_INVEN_OBJ':take(2);st.append(0)
   elif op=='GET_PARTY_MEMBERS':assert pop()==0;st.append([])
   elif op=='LIST_AS_ARRAY':
    idx=pop();assert idx in (0,1,2);st.append(self.actors if idx==1 else [])
   elif op=='LEN_ARRAY':st.append(len(pop()))
   elif op=='GET_ARRAY_KEY':arr,idx=take(2);assert 0<=idx<len(arr);st.append(idx)
   elif op=='GET_ARRAY':arr,idx=take(2);st.append(arr[idx])
   elif op=='INVEN_CMDS':obj,c,k=take(3);assert (c,k)==(13,0);st.append(0 if self.empty else 902)
   elif op=='GET_MOUSE_X':st.append(120)
   elif op=='GET_MOUSE_Y':st.append(220)
   elif op.startswith('SFALL_METARULE'):
    params=take(int(op[-1]));fn=pop()
    if fn=='outlined_object':v=self.aimed
    elif fn=='get_flags':v=self.flags
    elif fn=='get_cursor_mode':v=0
    elif fn=='get_outline':v=self.out
    elif fn=='tile_refresh_display':v=0
    elif fn=='set_outline':
     x,z=params;self.out=z;self.marked.append((x,z));v=0
    elif fn=='get_sfall_arg_at':v=self.args[params[0]]
    elif fn=='loot_obj':v=self.loot
    elif fn=='get_window_attribute':v=self.windows if len(params)==1 else [0,20,20,673,376][params[1]]
    else:raise AssertionError(fn)
    st.append(v)
   else:raise AssertionError((name,hex(loc),op,st[-10:]))
  raise TimeoutError(name)

def flow(b):
 procs,code=table(b);names=list(procs)
 reached=set();peaks={};entries=len(names)-1
 for name in names[1:]:
  _,lo,argc,hi=procs[name]
  todo=[(lo,(None,)*argc+(argc,),(-700,))];known={};peak=0
  while todo:
   ip,values,addresses=todo.pop()
   assert lo<=ip<hi and ip in code,(name,ip)
   if ip in known:
    a,c=known[ip];assert (len(a),len(c))==(len(values),len(addresses)),(name,ip,a,c,values,addresses)
    values=tuple(x if x==y else None for x,y in zip(values,a))
    addresses=tuple(x if x==y else None for x,y in zip(addresses,c))
    if (values,addresses)==known[ip]:continue
   known[ip]=(values,addresses);reached.add(ip)
   peak=max(peak,len(values));st=list(values);rt=list(addresses)
   op,x,nxt=code[ip]
   def take(n):
    assert len(st)>=n,(name,ip,op,st,n)
    out=st[len(st)-n:];del st[len(st)-n:];return out
   def edge(dest):
    assert type(dest)==int and lo<=dest<hi and dest in code,(name,ip,op,dest)
    todo.append((dest,tuple(st),tuple(rt)))
   if op=='CONST':st.append(x)
   elif op=='PUSH_BASE':assert take(1)==[argc] and len(st)==argc;rt.append(-701)
   elif op=='POP':take(1)
   elif op=='DUP':st.append(st[-1])
   elif op=='SWAP':st[-2],st[-1]=st[-1],st[-2]
   elif op=='SWAPA':rt[-2],rt[-1]=rt[-1],rt[-2]
   elif op=='D_TO_A':rt.append(take(1)[0])
   elif op=='A_TO_D':st.append(rt.pop())
   elif op=='POP_TO_BASE':st.clear()
   elif op=='POP_BASE':assert rt.pop()==-701
   elif op=='POP_RETURN':
    assert rt==[-700] and len(st)==1,(name,ip,rt,st)
    continue
   elif op=='IF':
    dest,cond=take(2);edge(dest);
   elif op=='WHILE':
    dest,cond=take(2);edge(dest);st.append(dest);
   elif op=='JMP':edge(take(1)[0]);continue
   elif op=='CALL':
    n,i=take(2);assert rt.pop()==nxt and n==procs[names[i]][2];take(n);st.append(None)
   elif op=='FETCH':
    idx=take(1)[0];assert 0<=idx<len(st);st.append(None)
   elif op=='STORE':
    v,idx=take(2);assert 0<=idx<len(st);st[idx]=None
   elif op=='FETCH_GLOBAL':
    idx=take(1)[0];assert 0<=idx<(9 if b==qo else 21);st.append(None)
   elif op=='STORE_GLOBAL':
    v,idx=take(2);assert 0<=idx<(9 if b==qo else 21)
   elif op.startswith('SFALL_METARULE'):take(1+int(op[-1]));st.append(None)
   elif op in mathops or op in ['CREATE_ARRAY','CRITTER_INVEN_OBJ','GET_ARRAY','GET_ARRAY_KEY','GET_PROTO_DATA','SCAN_ARRAY','TILE_DISTANCE','TILE_DISTANCE_OBJS']:take(2);st.append(None)
   elif op in ['DUDE_OBJ','GAME_LOADED','GET_ACTIVE_HAND','GET_GAME_MODE','GET_MOUSE_X','GET_MOUSE_Y','GET_SFALL_ARG','SFALL_VER_MAJOR']:st.append(None)
   elif op in ['DISPLAY_MSG','FIX_ARRAY','FREE_ARRAY','SET_GLOBAL_SCRIPT_REPEAT','SET_GLOBAL_SCRIPT_TYPE','SET_SFALL_RETURN','TAP_KEY']:take(1)
   elif op in ['NOT','CRITTER_STATE','ELEVATION','GET_INI_SETTING','GET_INI_STRING','GET_PARTY_MEMBERS','GET_SFALL_GLOBAL_INT','LEN_ARRAY','LIST_AS_ARRAY','OBJ_IS_LOCKED','OBJ_IS_OPEN','OBJ_ITEM_SUBTYPE','OBJ_PID','OBJ_TYPE','TILE_NUM']:take(1);st.append(None)
   elif op in ['HAS_TRAIT','INVEN_CMDS','MAKE_STRAIGHT_PATH']:take(3);st.append(None)
   elif op in ['REGISTER_HOOK_PROC','SET_SFALL_GLOBAL']:take(2)
   elif op=='SET_ARRAY':take(3)
   else:raise AssertionError((name,ip,op))
   edge(nxt)
  peaks[name]=peak
 skip=collections.Counter(op for k,(op,v,nxt) in code.items() if k not in reached)
 assert skip=={'POP_TO_BASE':entries,'POP_BASE':entries,'POP_RETURN':entries},skip
 count=collections.Counter(code[ip][0] for ip in reached)
 calls,returns,branches=count['CALL'],count['POP_RETURN'],count['IF']+count['WHILE']
 return dict(procedures=entries,unique_reachable_instructions=len(reached),decoded=len(code),calls=calls,return_paths=returns,branch_points=branches,max_per_frame_depth=max(peaks.values()),compiler_unused_epilogue_ops=3*entries)

def check():
 result={'all_branches_cfg':{'candidate':flow(candidate),'qol':flow(qo),'original':flow(original)}}
 for b in [candidate,original,old,hdref]:
  rows=[];fails=[]
  for D,E,S in itertools.product((0,1),repeat=3):
   v=VM(b,Doors=D,EmptyContainers=E,SkipEmpty=S);row=[D,E,S]
   for L,M in [(1,0),(1,1),(0,0),(0,1)]:
    v.locked=L;v.empty=M;v.out=64;v.marked=[];v.run('ApplyOutlines')
    expected=2 if D and L else 8 if not M else 4 if E and not S else 0
    assert len(v.marked)==1
    row.append(v.out)
    if v.out!=expected:fails.append((D,E,S,L,M,expected,v.out))
    v.marked=[];v.run('ApplyOutlines');assert v.marked==[]
   rows.append(row)
  if b in (candidate,original):assert not fails
  else:assert len(fails)==5
  modes=[1<<i for i in range(22) if i not in (6,11)]+[1<<31]
  modal_leaks=[]
  for mode in modes:
   v=VM(b);v.mode=mode;v.key(58)
   if v.g[0]:modal_leaks.append(hex(mode))
  v=VM(b);v.locked=0;v.key(42);v.key(54);v.key(42,0);double=v.out;v.key(54,0);assert v.out==0
  v=VM(b);v.locked=0;v.key(58);v.key(42);v.key(58);cap=v.out;v.key(42,0);assert v.out==0
  if b in (candidate,old):assert not modal_leaks and double==cap==8
  else:assert modal_leaks and double==cap==0
  result[v.role]=dict(rows=rows,failures=fails,modal_leaks=modal_leaks,other_shift=double,caps_off_during_shift=cap)
 for d,e,s in itertools.product((0,1),repeat=3):
  v=VM(candidate,Doors=d,EmptyContainers=e,SkipEmpty=s)
  for pid in (148,150,154,156):
   v.empty=1;v.pid=pid;v.out=64;v.run('ApplyOutlines');assert v.out==0
  v.pid=441;v.empty=0;v.sight=0;v.out=64;v.run('ApplyOutlines');assert v.out==0
  v.sight=1;v.near=46;v.out=64;v.run('ApplyOutlines');assert v.out==0
  v.near=45;v.out=64;v.run('ApplyOutlines');assert v.out==(2 if d else 8)
  for field,value in [('flags',1),('elev',1),('aimed',101)]:
   setattr(v,field,value);v.marked=[];v.run('ApplyOutlines');assert not v.marked;setattr(v,field,0)
  v=VM(candidate,Doors=d,EmptyContainers=e,SkipEmpty=s,Containers=0);v.run('ApplyOutlines');assert not v.marked
 q=VM(qo);a=VM(candidate)
 for m in [0,64,2048,2112]:
  for key in [42,54,58]:
   q.mode=m;q.key(key);q.key(key,0);assert q.returns==q.taps==[]
   a=VM(candidate);a.mode=m;a.key(key);assert a.out==8
   a.key(key,0);assert a.out==(8 if key==58 else 0) and not a.returns
 a=VM(candidate);a.key(54);a.mode=0x10000;a.emit(31,1,0);assert a.g[1]==0 and a.out==0
 a.mode=0;a.key(58);a.out=8;a.empty=1;a.emit(31,0,0x10000);assert a.out==4
 a.emit(24,7,101);assert a.out==0
 a.key(42);a.load=1;a.run('start');assert a.g[1]==0 and a.g[0]==1
 for m in [65536,69632,4096,0x100000,0x20000,0x4000,0x110000,64,0]:
  q=VM(qo);q.mode=m;q.windows=int(m!=0)
  q.key(30);q.empty=1;q.key(30,0)
  assert q.taps==([1] if m in (65536,69632) else []) and not q.returns
  q=VM(qo);q.mode=m;q.windows=int(m!=0)
  q.emit(20,1,0);q.empty=1;q.emit(20,0,0)
  assert q.taps==([1] if m in (65536,69632) else []) and not q.returns,(m,q.taps,q.returns)
  q=VM(qo);q.mode=m;q.windows=int(m!=0)
  q.key(57);q.key(57,0);assert q.taps==([30] if m==0 else []) and q.returns==([-1,-1] if m==0 else [])
  a=VM(candidate);a.mode=m
  for key in (30,57):
   a.key(key);a.key(key,0);assert not a.returns and not a.taps and not a.marked
 for key in [42,54]:
  for other in [42,54]:
   if key==other:continue
   v=VM(candidate);v.key(key);v.key(other);v.key(key,0);assert v.out==8
   v.key(other,0);assert v.out==0
 v=VM(candidate);v.actors=list(range(1001,2025));v.run('ApplyOutlines');v.run('ClearAllOutlines');assert v.out==0
 result['stack_metrics']=dict(metrics)
 result['unique_real_instr']={k:len(v) for k,v in trace.items()}
 result['note']='Offline INT interpreter with fixture engine calls; no game run. Rows: Doors EmptyContainers SkipEmpty lockedFull lockedEmpty unlockedFull unlockedEmpty. 0 none, 2 red, 4 grey, 8 green.'
 return result
if __name__=='__main__':
 results=check()
 results['digests']={'original':sha(original),'candidate':sha(candidate),'qol':sha(qo),'hdref':sha(hdref),'prior':sha(old)}
 if '--live' in sys.argv:
  assert (G/'mods/qa_phase4_input.dat').read_bytes()==(S/'mods/qa_phase4_input.dat').read_bytes()==(P/'mods/qa_phase4_input.dat').read_bytes()
  vfs,chain,order,sources=ea.build_profile_vfs(G)
  for key,b in ((A,candidate),(Q,qo)):
   info=vfs[key]
   assert info['source']=='qa_phase4_input.dat' and ea.extract_dat2_file(info)==b
  assert (P/'tools/gl_highlighting.int').read_bytes()==candidate
  assert sha((P/'tools/gl_highlighting.ssl').read_bytes())=='836612cc021c0975a7683be5e4ff0c5e69748fc82371ec7783b06e46998a0bb5'
  results['live']='verified installed Gameplay hashes and VFS, no game launch'
 print(json.dumps(results,ensure_ascii=False))
