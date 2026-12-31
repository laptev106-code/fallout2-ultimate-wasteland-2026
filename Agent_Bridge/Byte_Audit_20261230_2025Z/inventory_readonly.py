import pathlib, sys, os, hashlib, csv, json, time, collections, re
P=pathlib.Path(r'E:\FALLOUT Ult pjt')
G=pathlib.Path(r'E:\Games\Fallout2_Ultimate')
OUT=P/'Agent_Bridge'/'Byte_Audit_20261230_2025Z'
sys.path.insert(0,str(P/'tools'))
from engine_full_audit import build_profile_vfs, read_dat2_directory, extract_dat2_file
def sha(data): return hashlib.sha256(data).hexdigest()
def filehash(p):
    before=p.stat()
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    after=p.stat()
    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns): raise RuntimeError(f'changed {p}')
    return h.hexdigest(),after.st_size,after.st_mtime_ns
def profiles():
    for name in ('Fallout2_Gameplay','Fallout2_HD'):
        root=G/name
        vfs, collisions, order, stats=build_profile_vfs(root, verify_payloads=False)
        yield name,root,vfs,collisions,order,stats
def inventory():
    if not OUT.exists(): OUT.mkdir()
    with (OUT/'coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['scope','kind','resource','layer','offset','size','sha256','evidence','detail'])
        for name,root,vfs,collisions,order,stats in profiles():
            counts=collections.Counter()
            for n,c in stats.items(): w.writerow([name,'VFS_LAYER',n,'','','','','INVENTORY_VERIFIED',str(c)+' indexed entries'])
            # Physical files; no reading raw audio content beyond hashing DAT as a complete artifact.
            for base,dirs,files in os.walk(root,followlinks=False):
                dirs[:]=[d for d in dirs if d.lower() not in ('savegame','uwe_analytics','backups') and not (pathlib.Path(base)/d).is_junction()]
                for fn in files:
                    p=pathlib.Path(base)/fn
                    if p.suffix.lower() not in ('.dat','.int','.ini','.cfg') and fn.lower() not in ('ddraw.dll','fallout2.exe','fallout2-ce.exe','dustlight.exe'): continue
                    if p.is_symlink(): continue
                    try:
                        h,n,mtime=filehash(p)
                        w.writerow([name,'PHYSICAL',str(p.relative_to(root)),'','','%s'%n,h,'INVENTORY_VERIFIED',f'mtime_ns={mtime}'])
                        counts['physical']+=1
                        if p.suffix.lower()=='.dat':
                            try:
                                d=read_dat2_directory(p);w.writerow([name,'DAT2_DIRECTORY',str(p.relative_to(root)),'','','',h,'INVENTORY_VERIFIED',f'{len(d)} entries strict sort/bounds'])
                                counts['DAT2']+=1
                            except Exception as e:
                                w.writerow([name,'DAT2_DIRECTORY',str(p.relative_to(root)),'','','',h,'SOURCE_MISSING',str(e)]);counts['DAT2_ERR']+=1
                    except Exception as e:
                        w.writerow([name,'PHYSICAL',str(p),'','','','','SOURCE_MISSING',str(e)]);counts['ERR']+=1
            for key,info in sorted(vfs.items()):
                if pathlib.PureWindowsPath(key).suffix.lower() not in ('.int','.ini'): continue
                try:
                    data=pathlib.Path(info['disk_path']).read_bytes() if info.get('is_disk') else extract_dat2_file(info)
                    h=sha(data); layer=info['source']; offset=info.get('offset','')
                    detail='; '.join(['winner','candidates='+','.join(collisions.get(key,[]))])
                    w.writerow([name,'VFS_WINNER',key,layer,offset,len(data),h,'INVENTORY_VERIFIED',detail]);counts['winner']+=1
                    if key.lower().endswith('.ini'):
                        sec='';n=0
                        for lineno,line in enumerate(data.decode('cp1251',errors='replace').splitlines(),1):
                            v=line.split(';',1)[0].strip()
                            if v.startswith('[') and v.endswith(']'): sec=v[1:-1]
                            elif '=' in v and not v.startswith(('#',';')):
                                k,val=v.split('=',1); w.writerow([name,'INI_KEY',key,layer,offset,'',h,'INVENTORY_VERIFIED',f'{lineno} [{sec}] {k.strip()}={val.strip()}']);counts['ini_key']+=1
                except Exception as e:
                    w.writerow([name,'VFS_WINNER',key,info.get('source'),'','','','SOURCE_MISSING',str(e)]);counts['ERR']+=1
            print(json.dumps({'profile':name,'vfs':len(vfs),'layers':len(stats),'mod_order':len(order),'shadowed':sum(1 for x in collisions.values() if len(x)>1),'counts':dict(counts)},ensure_ascii=True),flush=True)
if __name__=='__main__':inventory()

