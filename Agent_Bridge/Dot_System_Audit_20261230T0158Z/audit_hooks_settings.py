from pathlib import Path, PureWindowsPath
import re, struct, hashlib, csv, runpy, collections, json, datetime, argparse

# Reads project data; writes only files in this script's own audit directory.
p=Path(r'E:\FALLOUT Ult pjt')
root=Path(r'E:\Games\Fallout2_Ultimate')
outdir=Path(__file__).resolve().parent
assert outdir.parent == p/'Agent_Bridge' and outdir.name.startswith('Dot_System_Audit_')
efa=runpy.run_path(str(p/'tools/engine_full_audit.py'))
fields='stable_id category source promise profile mode active_file sha256 dependencies method evidence status finding_id'.split()
rows=[]; summary={}
sha=lambda b:hashlib.sha256(b).hexdigest()
def rec(**kw):rows.append({f:str(kw.get(f,'')) for f in fields})
def configs(f):
    if not f.is_file():return {}
    sec=''; vals=collections.defaultdict(list)
    for i,line in enumerate(f.read_bytes().decode('cp1251',errors='replace').splitlines(),1):
        s=line.split(';',1)[0].strip()
        if not s or s.startswith('#'):continue
        if s.startswith('[') and s.endswith(']'): sec=s[1:-1].strip()
        elif '=' in s:
            k,v=s.split('=',1); vals[(sec.lower(),k.strip().lower())].append((i,v.strip()))
    return dict(vals)
def proc_table(b):
    n=struct.unpack_from('>I',b,42)[0]; ids=46+n*24
    assert 0<n<10000 and ids<len(b)
    result=[]
    for j in range(n):
        a=struct.unpack_from('>6I',b,46+j*24)
        off=ids+a[0]; name=b[off:b.index(b'\0',off)].decode('ascii','replace')
        result.append((name,a[4]))
    return result
def parse_hook(b,procs):
    starts=sorted({x for _,x in procs if 0<x<len(b)})
    for j,start in enumerate(starts):
        end=starts[j+1] if j+1<len(starts) else len(b)
        names='/'.join(n for n,off in procs if off==start)
        pos=start; prev=[]
        while pos+2<=end:
            op=struct.unpack_from('>H',b,pos)[0]; a=pos; pos+=2; val=None
            if op&0x3ff==1:
                if pos+4>end:break
                val=struct.unpack_from('>i',b,pos)[0];pos+=4
            if op in [0x8207,0x8262,0x827d]:
                argc=1 if op==0x8207 else 2
                args=prev[-argc:]; h=args[0][2] if len(args)==argc and all(t[1]==0xc001 for t in args) else None
                idx=args[1][2] if h is not None and argc==2 else None
                target=procs[idx][0] if idx is not None and 0<idx<len(procs) else 'UNREGISTER' if idx==0 else 'start' if argc==1 else '?'
                yield 'hook',names,hex(a),hex(op),h,target,hex(procs[idx][1]) if idx is not None and 0<idx<len(procs) else ''
            if op in [0x816a,0x819b]:
                val0=prev[-1][2] if prev and prev[-1][1]==0xc001 else None
                yield 'repeat' if op==0x816a else 'type',names,hex(a),hex(op),val0,'',''
            prev.append((a,op,val));prev=prev[-2:]
hooknames={int(n):k for k,n in re.findall(r'#define\s+(HOOK_\w+)\s+\((\d+)\)',(p/'tools/headers/sfall/sfall.h').read_text('utf8',errors='replace'))}
hooknames.update({49:'MED_EFFECT',50:'TOTAL_WEIGHT',55:'ATTACK_PHASE',56:'AFTER_ROLL',57:'REST_SELECTION'})
maintext=(p/'launcher_nextgen/main.py').read_text('utf8').splitlines()
uptext=(p/'launcher_nextgen/updater.py').read_text('utf8').splitlines()
for prof in ['Fallout2_Gameplay','Fallout2_HD']:
    g=root/prof
    v,c,o,s=efa['build_profile_vfs'](g)
    shorts='GP' if 'Gameplay' in prof else 'HD'
    cfgfiles=[g/'ddraw.ini',g/'f2_res.ini',g/'fallout2.cfg',*g.joinpath('mods').glob('*.ini'),*g.joinpath('ecco_config').glob('*.ini'),*g.joinpath('sfall').glob('*.ini')]
    cfgfiles=[f for f in cfgfiles if f.is_file()]
    conf={f:configs(f) for f in cfgfiles}
    keys=set(k.encode('ascii',errors='ignore') for cf in conf.values() for _,k in cf if k)
    reader=collections.defaultdict(set)
    gls=0; scriptcount=0; regs=collections.Counter(); unregister=0; repeatcount=0; skipped=[]; literals=0
    for k,i in v.items():
        if not (k.startswith('scripts\\') and k.endswith('.int')):continue
        scriptcount+=1
        b=efa['extract_dat2_file'](i) if not i['is_disk'] else Path(i['disk_path']).read_bytes()
        gl=PureWindowsPath(k).name.startswith('gl_')
        for word in set(re.findall(rb'[A-Za-z_][A-Za-z_0-9]{1,63}',b.lower()))&keys:
            reader[word].add(k+'@'+i['source'])
        if not gl and not any(x in b for x in [b'\x82\x07',b'\x82\x62',b'\x82\x7d']):continue
        if gl:gls+=1
        try: procs=proc_table(b)
        except Exception as e: skipped.append((k,str(e)));continue
        h=sha(b); src=i['source']
        for typ,proc,off,op,vv,target,addr in parse_hook(b,procs):
            if typ=='hook':
                if target=='UNREGISTER':unregister+=1
                else:regs[vv]+=1
                label=hooknames.get(vv,'ID_'+str(vv))
                priority='reverse-registration' if op in ['0x8207','0x8262'] else 'after normal, registration order'
                evidence=f'{proc}@{off} {op}, {label}={vv}, target={target}@{addr}, {priority}; registration may be conditional, not execution evidence'
            else:
                repeatcount+=1
                label=typ
                evidence=f'{proc}@{off} {op}, literal={vv}; branch dependent, not per-second measurement'
            rec(stable_id=f'{shorts}:HOOK:{k}:{off}',category=typ,source=src,promise=label,profile=prof,mode='configured VFS',active_file=k,sha256=h,dependencies='sFall exact ABI/runtime order not proven',method='INT procedure table, big-endian aligned opcode',evidence=evidence,status='STATIC_REGISTRATION_SITE' if typ=='hook' else 'STATIC_REPEAT_SITE')
    for exe in ['ddraw.dll','f2_res.dll','fallout2.exe','dustlight.exe','fallout2-ce.exe']:
        f=g/exe
        if f.is_file():
            b=f.read_bytes()
            for word in set(re.findall(rb'[A-Za-z_][A-Za-z_0-9]{1,63}',b.lower()))&keys:reader[word].add(exe)
    settings=0; duplicate=0; found=0; mfound=0; candidate_setting=0
    for f,cf in conf.items():
        rel=str(f.relative_to(g)).replace('\\','/')
        m= p/rel if shorts=='GP' else p/'profile_overrides'/'Fallout2_HD'/rel
        default=configs(m)
        filehash=sha(f.read_bytes())
        for (section,key),vals in cf.items():
            settings+=1; duplicate+=len(vals)>1
            lit=sorted(reader[key.encode('ascii',errors='ignore')])
            defcode=default.get((section,key),[])
            mfound+=bool(defcode)
            found+=bool(lit)
            ml=[str(i) for i,l in enumerate(maintext,1) if re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)',l,re.I)]
            ul=[str(i) for i,l in enumerate(uptext,1) if re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)',l,re.I)]
            candidate_setting+=bool(ml or ul)
            evidence=f'live lines={vals}; master candidate={defcode}; reader literal (not necessarily executed): {", ".join(lit[:16]) or "none"}; launcher main.py lines {",".join(ml[:20])}; updater.py lines {",".join(ul[:20])}'
            rec(stable_id=f'{shorts}:CFG:{rel}:{section}:{key}',category='setting',source=str(m.relative_to(p)) if m.is_file() else 'no matched master path',promise=f'[{section}] {key}',profile=prof,mode='working config',active_file=str(f),sha256=filehash,dependencies='; '.join(lit[:16]),method='parse key, compare master candidate, literal index across all winning script INT and engine binaries; semantic reader requires follow-up',evidence=evidence,status='STATIC_KEY_LITERAL_CANDIDATE' if lit else 'STATIC_KEY_READER_UNRESOLVED')
    summary[prof]={'vfs':len(v),'mods':len(o),'scripts':scriptcount,'global':gls,'registrations':sum(regs.values()),'unregister':unregister,'unique_hook_ids':len(regs),'repeat_type_sites':repeatcount,'hook_histogram':sorted(regs.items(),key=lambda x:str(x[0])),'decoder_skips':skipped,'setting_files':len(cfgfiles),'settings':settings,'settings_literal_candidates':found,'settings_master_candidates':mfound,'setting_launcher_or_updater_mentions':candidate_setting,'duplicate_keys':duplicate}
with (outdir/'coverage_core.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print(json.dumps(summary,ensure_ascii=True))

