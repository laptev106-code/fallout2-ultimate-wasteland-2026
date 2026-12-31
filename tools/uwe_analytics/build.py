"""Build the developer-only DAT locally. Never modifies installed files."""
from pathlib import Path
import tempfile,sys,struct,subprocess
from hashlib import sha256
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parent
sys.path.insert(0,str(TOOLS))
from engine_full_audit import read_dat2_directory,extract_dat2_file
from deep_balance_audit import _procedures
KEY=r'scripts\gl_zzuwestat.int'
def build(guard=False):
    stem='gl_zzvicguard' if guard else 'gl_zzuwestat'
    key='scripts\\'+stem+'.int'
    with tempfile.TemporaryDirectory() as td:
        target=Path(td)/(stem+'.int')
        subprocess.run([TOOLS/'compile.exe','-p','-q','-s','-I'+str(TOOLS/'headers'),'-O2',stem+'.ssl','-o',target],cwd=HERE,check=True)
        b=target.read_bytes()
        procs=_procedures(b)
        required=['start','next_page','sample_stock','emit']+['watch_'+v for v in 'attack roll damage chance turn death use skill mode'.split()]
        if guard: required=['start','track_turn','ready_gun','clear_target','prefer_gun','prefer_target']
        for name in required:
            if name not in procs: raise ValueError(name)
        n=key.encode()
        t=struct.pack('<II',1,len(n))+n+struct.pack('<BIII',0,len(b),len(b),0)
        data=b+t+struct.pack('<II',len(t),len(b)+len(t)+8)
        out=Path(td)/'patch099.dat'
        out.write_bytes(data)
        files=read_dat2_directory(out)
        if list(files)!=[key] or extract_dat2_file(files[key])!=b: raise ValueError('bad DAT')
        print('INT',len(b),sha256(b).hexdigest(),'DAT',len(data),sha256(data).hexdigest())
        return data
if __name__=='__main__':
    import argparse
    p = argparse.ArgumentParser(description='Build local UWE analytics DAT (patch099.dat only by default).')
    p.add_argument('--guard', action='store_true', help='Also build experimental patch098.dat (gl_zzvicguard).')
    args = p.parse_args()
    (HERE/'patch099.dat').write_bytes(build(False))
    if args.guard:
        (HERE/'patch098.dat').write_bytes(build(True))
