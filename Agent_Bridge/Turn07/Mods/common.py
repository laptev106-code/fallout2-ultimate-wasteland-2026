from pathlib import Path
import struct,hashlib,sys,re,os,subprocess
P=Path(r'E:\FALLOUT Ult pjt')
G=Path(r'E:\Games\Fallout2_Ultimate\Fallout2_Gameplay')
D=Path(r'E:\Projects\Fallout2_DevKit\repos')
M=Path(__file__).resolve().parent
S=M/'src'; O=M/'overlay'; T=M/'checks'
sys.path.insert(0,str(P))
from tools.engine_full_audit import build_profile_vfs,read_dat2_directory,extract_dat2_file
def rb(x):return Path(x['disk_path']).read_bytes() if x['is_disk'] else extract_dat2_file(x)
def sha(x):return hashlib.sha256(x).hexdigest()
def compile_ssl(n,test=False):
 f=S/(n+'.ssl');out=(T if test else O/'scripts')/(n+'.int')
 cmd=[str(P/'tools'/'compile.exe'),'-p','-q','-s','-Iheaders','-O2','-I'+os.path.relpath(P/'tools',S),f.name,'-o',os.path.relpath(out,S)]
 r=subprocess.run(cmd,cwd=S,capture_output=True,env={**os.environ,'TEMP':str(T),'TMP':str(T)})
 print(n, r.returncode,r.stdout.decode('latin1')[:1200],r.stderr.decode('latin1')[:1800])
 assert r.returncode==0 and out.is_file() and out.stat().st_size>42
 b=out.read_bytes()
 print(len(b),sha(b))
 return b
def ipt(n):
 v,*_=build_profile_vfs(str(G))
 return rb(v['scripts\\'+n+'.int'])
