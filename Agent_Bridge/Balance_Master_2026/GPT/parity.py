from data_gpt import *
import tempfile,subprocess
inc=P('E:/Projects/Fallout2_DevKit/repos/fo2_ecco/scripts_src')
with tempfile.TemporaryDirectory(dir=here) as path:
 p=P(path)
 for src in [root/'tools/_pbs_fork'/('gl_pbs_'+k+'.ssl') for k in ['apcost','healing_skills','barter']]+[inc/k for k in ['den/ditubbox.ssl','den/diflibox.ssl','sanfran/figuntbl.ssl','valtcity/viharbox.ssl']]:
  name=key=src.stem
  dst=p/(name+'.int')
  (p/src.name).write_bytes(src.read_bytes())
  a=subprocess.run([str(root/'tools/compile.exe'),'-p','-q','-s','-I'+(root/'tools/headers').as_posix(),'-I'+(inc/'_pbs_main').as_posix(),'-I'+(inc/'headers').as_posix(),'-I'+(inc.parent.parent/'Fallout2_Restoration_Project/scripts_src/den').as_posix(),'-O2',src.name,'-o',dst.name],cwd=p,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
  orig=raw('scripts\\'+dst.name)
  if dst.exists() and dst.read_bytes()!=orig:
   def values(x):return [int.from_bytes(h,'big') for h in re.findall(b'\xc0\x01(.{4})',x,re.S) if int.from_bytes(h,'big')<=1000 or int.from_bytes(h,'big') in [864000,2592000,8000]]
   l,r=values(orig),values(dst.read_bytes())
   print('literal slice',len(l),len(r),l==r,collections.Counter(l)-collections.Counter(r),collections.Counter(r)-collections.Counter(l))
  print(key,a.returncode,len(orig),sha(orig)[:12], (len(dst.read_bytes()),sha(dst.read_bytes())[:12],dst.read_bytes()==orig) if dst.exists() else (a.stdout+a.stderr)[-330:])
assert not p.exists()
