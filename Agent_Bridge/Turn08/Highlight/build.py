"""Turn08: native, pinned, Gameplay only. Writes exclusively in this isolated stage."""
from pathlib import Path
import os,subprocess,struct,zlib,sys,hashlib,io,difflib,json
P=Path(r'E:\FALLOUT Ult pjt')
S=P/'Agent_Bridge/Turn08/Highlight'
G=Path(r'E:\Games\Fallout2_Ultimate\Fallout2_Gameplay')
H=Path(r'E:\Games\Fallout2_Ultimate\Fallout2_HD')
sys.path.insert(0,str(P/'tools'))
import engine_full_audit as ea
sys.path.insert(0,str(P/'Agent_Bridge/Turn07/Mods'))
from vm import tab,decode
def sha(x):return hashlib.sha256(x).hexdigest()
def pin(f,d):
 b=f.read_bytes();assert sha(b)==d,(f,sha(b));return b
def output(f,b):
 assert S.resolve() in f.resolve().parents and not f.is_symlink() and (not f.exists() or f.stat().st_nlink==1),f
 if f.exists() and f.read_bytes()==b:return
 if f.exists():raise ValueError(f'not replacing existing stage artifact {f}')
 with f.open('xb') as w:w.write(b)
def compile_as(ssl,result):
 t=P/'tools'
 assert not result.exists()
 args=[str(t/'compile.exe'),'-p','-q','-s','-Iheaders','-O2','-I'+os.path.relpath(t,S/'tools'),ssl.name,'-o',result.name]
 x=subprocess.run(args,cwd=S/'tools',capture_output=True,env={**os.environ,'TEMP':str(S/'tools'),'TMP':str(S/'tools')})
 print('compile',result.name,x.returncode,x.stdout.decode('latin1')[:600],x.stderr.decode('latin1')[:600]);x.check_returncode()
 assert result.is_file()
 return result.read_bytes()
def norm(b,n):
 t=tab(b);ins=decode(b);items=[(k,o,p) for k,(o,p,_) in ins.items() if t[n][1]<=k<t[n][3]]
 rng={k:idx for idx,(k,o,p) in enumerate(items)}
 return [str(p) if o=="CONST" and p not in rng else ('=>'+str(rng[p]) if o=="CONST" else o) for k,o,p in items]
def build():
 assert S.resolve()==S and __debug__
 for d in (S/'tools',S/'mods'):
  d.mkdir(exist_ok=True,parents=True); assert d.resolve()==d
 t=P/'tools';comp=pin(t/'compile.exe','99c6bc86861a451047ab84a776b918b20e588303b36a98f77f81df3decc7cfcf')
 source=pin(t/'gl_highlighting.ssl','feb030f92c32fd614c6edd66052b542fea5452a7cbc61469897178f050714de7')
 live=pin(t/'gl_highlighting.int','c36b3ade76362b2b8edb5677edf73bbe7ec044346d6fc712dfacfdf8f7b38e74')
 prev=pin(P/'Agent_Bridge/Turn07/Integration/MasterSync/tools_gl_highlighting.int','7c956734c9029a370a14c3426bcce9730cb246fed059241427b5bbfe3cc59721')
 current=G/'mods/qa_phase4_input.dat';raw=pin(current,'d84c441289b8219960663d310a34fc6e4d83c45879bbe7812efe0d67736e22cb')
 assert raw==(P/'mods/qa_phase4_input.dat').read_bytes()
 d=ea.read_dat2_directory(current)
 HKEY=r'scripts\gl_highlighting.int';QKEY=r'scripts\gl_qol_interface.int';assert list(d)==[HKEY,QKEY]
 assert ea.extract_dat2_file(d[HKEY])==live
 qos=ea.extract_dat2_file(d[QKEY]);assert sha(qos)=='382e4cff9c73b13adc0dd53a1ef0a59e315b4400579ff503fe1c9116e6537399'
 lines=source.decode('cp1251').splitlines()
 assert len(lines)==517
 def line(n,s): lines[n-1]=s
 line(86,lines[85]+'\n      shift_hold_active := 0; // 1=left, 2=right, 3=both. Never carry a held key across loads.')
 line(105,'      if ((gmode bwand (COMBAT bwor PCOMBAT)) == gmode) then begin')
 line(119,'         if ((gmode bwand (COMBAT bwor PCOMBAT)) == gmode) then begin')
 line(447,'         if (scanCode == 42) then shift_hold_active := shift_hold_active bwand 2;\n         else shift_hold_active := shift_hold_active bwand 1;')
 line(448,'         if (not persistent_active and not shift_hold_active) then call ClearAllOutlines;')
 line(454,'   gmode := get_game_mode;')
 line(455,'   if (not ((gmode bwand (COMBAT bwor PCOMBAT)) == gmode)) then return;')
 line(465,'         if (not shift_hold_active) then call ClearAllOutlines;')
 line(486,'   if (not ((gmode bwand (COMBAT bwor PCOMBAT)) == gmode)) then begin')
 lines[472:479]=['      if (pressed) then begin','         if (not shift_hold_active and not persistent_active) then call ApplyOutlines;','         if (scanCode == 42) then shift_hold_active := shift_hold_active bwor 1;','         else shift_hold_active := shift_hold_active bwor 2;','      end']
 newsource=('\n'.join(lines)+'\n').replace('\n','\r\n').encode('cp1251')
 ssl=S/'tools/gl_highlighting.ssl';dest=S/'tools/gl_highlighting.int'
 output(ssl,newsource)
 if dest.exists():new=dest.read_bytes()
 else:new=compile_as(ssl,dest)
 print("compiled",sha(new),len(new),"ssl",sha(newsource),len(newsource))
 assert list(tab(prev))==list(tab(new))==list(tab(live))
 for fun,x in tab(new).items():
  donor=live if fun=='ApplyOutlines' else prev
  a,b=norm(donor,fun),norm(new,fun)
  if a!=b:print(fun,'delta',list(difflib.unified_diff(a,b,n=3))[:50])
  assert a==b,fun
  assert x[2]==tab(donor)[fun][2]
 assert len(new)==len(prev)+172 and new[46+24*len(tab(new)):tab(new)['start'][1]]==prev[46+24*len(tab(prev)):tab(prev)['start'][1]]
 assert set(n for n in tab(new) if norm(new,n)!=norm(prev,n))=={'ApplyOutlines'}
 assert set(n for n in tab(new) if norm(new,n)!=norm(live,n))=={'start','KeyPressHandler','GameModeChangeHandler'}
 payload=bytearray();tree=bytearray(struct.pack('<I',2))
 for k in sorted(d):
  it=d[k];name=it['name'].encode('ascii')
  if k==HKEY:
   b=new;compressed=zlib.compress(b,9)
  else:
   b=qos;compressed=raw[it['offset']:it['offset']+it['pack_size']]
  tree.extend(struct.pack('<I',len(name))+name+struct.pack('<BIII',1,len(b),len(compressed),len(payload)))
  payload.extend(compressed)
 packed=bytes(payload+tree)+struct.pack('<II',len(tree),len(payload)+len(tree)+8)
 out=S/'mods/qa_phase4_input.dat';output(out,packed)
 dd=ea.read_dat2_directory(out);assert list(dd)==[HKEY,QKEY] and ea.extract_dat2_file(dd[HKEY])==new and ea.extract_dat2_file(dd[QKEY])==qos
 assert raw[d[QKEY]['offset']:d[QKEY]['offset']+d[QKEY]['pack_size']]==packed[dd[QKEY]['offset']:dd[QKEY]['offset']+dd[QKEY]['pack_size']]
 receipt={'scope':'Gameplay only; never deploy this DAT to Canon','before':{str(x):sha(x.read_bytes()) for x in (t/'gl_highlighting.ssl',t/'gl_highlighting.int',current,P/'mods/qa_phase4_input.dat')},'after':{str(x.relative_to(S)):{'size':x.stat().st_size,'sha256':sha(x.read_bytes())} for x in (ssl,dest,out)},'donor':sha(prev),'compiler':sha(comp),'qol_original_both_raw_and_zlib':sha(qos),'verified':'normalized INT procedures 1..15: ApplyOutlines = FIX-181; every other procedure = Turn07; strings/global table equal'}
 print(json.dumps(receipt,indent=2));output(S/'manifest.json',(json.dumps(receipt,indent=2)+'\n').encode())
if __name__=='__main__':build()
