"""Build the two patch channels only. No signing, installer, live writes or launcher invocation."""
import hashlib,sys,struct,json,zipfile,tempfile,shutil,subprocess,zlib,datetime
from pathlib import Path as P
ROOT=P(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'launcher_nextgen')]
from engine_full_audit import read_dat2_directory,extract_dat2_file
from deep_balance_audit import _procedures
import updater
SRC=ROOT/'standalone_mods/combat_ballistics/scripts'
BASE=P('E:/Projects/Fallout2_Dist/Candidates/v1.1.4_RC2')
V='1.1.5'
REL='Fallout2_Gameplay/mods/combat_ballistics.dat'
NOTE='UWE 1.1.5. Стрелки с картечью могут сделать платный шаг к цели с учётом укрытия. Для спутников с приоритетом стрельбы ограничена погоня. Смягчён спад урона картечи на 9–18 гексах. Восстановлены анимации жителей, исправлена повторная потеря сознания вылеченных спутников. Включены исправления 1.1.4 RC2.'
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(b):return dict(size=len(b),sha256=sha(b))
def js(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def dat(d):
    body=bytearray();tree=bytearray(struct.pack('<I',len(d)))
    for k,data in sorted(d.items()):
        n=k.encode('ascii');z=zlib.compress(data,9)
        tree+=struct.pack('<I',len(n))+n+struct.pack('<BIII',1,len(data),len(z),len(body))
        body+=z
    return bytes(body+tree+struct.pack('<II',len(tree),len(body)+len(tree)+8))
def unpack(path):return {k:extract_dat2_file(v) for k,v in read_dat2_directory(path).items()}
def build_dat(orig,tmp):
    assert sha(orig)=='630e5cfb4b95344de69b682ebe42f741750c4f1f04a2e21a3badf95ac66db321'
    path=tmp/'module.dat';path.write_bytes(orig)
    d=unpack(path)
    assert sha(d['scripts\\gl_combat_ballistics.int']).startswith('9ca568d79009')
    for name in ('gl_combat_ballistics','gl_uwe_range'):
        out=tmp/(name+'.int')
        subprocess.run([ROOT/'tools/compile.exe','-p','-q','-s','-I'+str(ROOT/'tools/headers'),'-O2',name+'.ssl','-o',out],cwd=SRC,check=True)
        b=out.read_bytes()
        funcs=_procedures(b)
        for f in (['start','range_turn','escort_limit','seek_band','ranged_choice'] if name=='gl_uwe_range' else ['v32_compute_tohit','cb_ag16_can_step_ap','combatturn_handler']):
            assert f in funcs,f
        d['scripts\\'+out.name]=b
        print(name,sha(b))
    result=dat(d);path.write_bytes(result)
    assert unpack(path)==d
    return result
def patchzip(old,new,changes):
    with zipfile.ZipFile(old) as z, zipfile.ZipFile(new,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as out:
        assert set(changes)<=set(z.namelist())
        for info in z.infolist():
            k=info.filename
            if k in changes:out.writestr(k,changes[k])
            else:
                with z.open(info) as r,out.open(k,'w') as w:shutil.copyfileobj(r,w,1024*1024)
    with zipfile.ZipFile(new) as z:
        assert not z.testzip()
        assert len(z.namelist())==len(set(z.namelist()))
        assert all(z.read(k)==b for k,b in changes.items())
        assert not any(bad in k.lower() for k in z.namelist() for bad in ['patch098.dat','patch099.dat','uwe_analytics','savegame/','private.key'])
def fix_med(orig,tmp):
    assert sha(orig)=='81cf6d8d51121ed756b3da6d4317df6cb1470ff4da1f485a8aaf9bbcd7277b3d'
    path=tmp/'med.dat';path.write_bytes(orig)
    d=unpack(path);k='scripts\\gl_companion_revive.int'
    assert sha(d[k]).startswith('3990e8397ca4')
    base=ROOT/'tools/_e_live_patch_20261225/build/gl_companion_revive.ssl'
    lines=base.read_bytes().splitlines()
    for part in (ROOT/'tools/ai115/revive.diff').read_bytes().split(b'@@ -')[1:]:
        hdr,body=part.split(b'@@\n',1)
        pos=int(hdr.split(b'+')[1].split(b',')[0])-1
        old=[x[1:] for x in body.splitlines() if x.startswith((b'-',b' '))]
        new=[x[1:] for x in body.splitlines() if x.startswith((b'+',b' '))]
        assert lines[pos:pos+len(old)]==old
        lines[pos:pos+len(old)]=new
    (tmp/base.name).write_bytes(b'\n'.join(lines)+b'\n')
    out=tmp/base.with_suffix('.int').name
    subprocess.run([ROOT/'tools/compile.exe','-p','-q','-s','-I'+str(ROOT/'tools/headers'),'-O2',base.name,'-o',out],cwd=tmp,check=True)
    b=out.read_bytes()
    assert set(_procedures(b))==set(_procedures(d[k]))|{'reconcile_rescue'}
    d[k]=b;outdata=dat(d);path.write_bytes(outdata)
    assert unpack(path)==d
    return outdata

def combine(parts):
    fmt='>IHHH12h7I'
    headers=[struct.unpack(fmt,b[:62]) for b in parts]
    h=headers[0];assert h[0]==4 and h[3] and all(x[:4]==h[:4] for x in headers)
    offsets=[];body=bytearray()
    for b in parts:
        pos=62;offsets.append(len(body))
        for _ in range(h[3]):
            w,height,n=struct.unpack_from('>HHI',b,pos)
            assert w*height==n
            pos+=12+n
        assert pos<=len(b)
        body+=b[62:pos]
    return struct.pack(fmt,*h[:4],*[x[4] for x in headers],*[x[10] for x in headers],*offsets,len(body))+body

def fix_art(orig,tmp):
    assert sha(orig)=='f146ecd709b46b7dd8b1a6b6c535274bcfaf61ccfa43c919c3b9c5e9a57cffdd'
    path=tmp/'npc.dat';path.write_bytes(orig)
    idx=read_dat2_directory(path);prefix='art\\critters\\';lst=prefix+'critters.lst'
    data=extract_dat2_file(idx[lst])
    names=[x.split(',')[0].lower() for x in data.decode('latin1').splitlines()[162:189]]
    mr=P('E:/Games/FALLOUT_COLLECTION/Games/Fallout_Mutants_Rising/MutantsRising-RU/mods/mr/art/critters')
    extra={}
    for f in mr.glob('*.fr0'):
        stem=f.stem.lower();k=prefix+stem+'.frm'
        if stem[:-2] in names and k not in idx:
            extra[k]=combine([f.with_suffix('.fr'+str(i)).read_bytes() for i in range(6)])
    assert len(extra)==165 and prefix+'nfmiriba.frm' in extra
    for name in names:
        if name=='nfchl2':continue
        for seq,alt in [('ba','bb'),('bb','ba'),('bd','ba'),('bo','ba'),('bp','bb')]:
            k=prefix+name+seq+'.frm'
            if k in idx or k in extra:continue
            ref=prefix+name+alt+'.frm'
            print('fallback',name,seq,alt)
            extra[k]=extra[ref] if ref in extra else extract_dat2_file(idx[ref])
    assert data.count(b'nfchl2,27,1')==1
    extra[lst]=data.replace(b'nfchl2,27,1',b'nfchld,27,1')
    tree,total=struct.unpack('<II',orig[-8:]);assert total==len(orig)
    header=total-8-tree;body=bytearray(orig[:header]);rec={}
    p=header+4
    for i in range(len(idx)):
        n=struct.unpack_from('<I',orig,p)[0];end=p+4+n+13
        key=orig[p+4:p+4+n].decode('ascii').lower()
        rec[key]=orig[p:end];p=end
    assert p==total-8
    for k,b in extra.items():
        name=k.encode();z=zlib.compress(b,6)
        rec[k]=struct.pack('<I',len(name))+name+struct.pack('<BIII',1,len(b),len(z),len(body))
        body+=z
    tree=struct.pack('<I',len(rec))+b''.join(rec[k] for k in sorted(rec))
    body+=tree;body+=struct.pack('<II',len(tree),len(body)+8)
    path.write_bytes(body);check=read_dat2_directory(path)
    assert set(check)==set(idx)|set(extra)
    for k,v in check.items():
        assert extract_dat2_file(v)==(extra[k] if k in extra else extract_dat2_file(idx[k]))
    return bytes(body)

def build(out):
    if out.exists():raise FileExistsError(out)
    old=BASE/'auto_update'
    m=json.loads((old/'manifest.unsigned.json').read_bytes())
    manual=next((BASE/'manual_patch').glob('*.zip'))
    with zipfile.ZipFile(manual) as z,tempfile.TemporaryDirectory() as td:
        combat=build_dat(z.read('payload/'+REL),P(td))
        rootlog=z.read('payload/CHANGELOG_2026.txt').decode('utf-8-sig')
        log=(NOTE+'\n\nИстория предыдущей версии\n'+rootlog).encode('utf-8-sig')
        sums=json.loads(z.read('payload/checksums.json'))
        changed={REL:combat,
            'Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat':fix_med(z.read('payload/Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat'),P(td)),
            'Fallout2_Gameplay/mods/npc_variety.dat':fix_art(z.read('payload/Fallout2_Gameplay/mods/npc_variety.dat'),P(td)),'CHANGELOG_2026.txt':log,'Fallout2_Gameplay/CHANGELOG_2026.txt':log}
        for k,b in changed.items():
            if k in sums:sums[k]=meta(b)
        changed['checksums.json']=js(sums)
        manual_changes={'payload/'+k:b for k,b in changed.items()}
        ver=json.loads(z.read('payload/version.json'))
        now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ver.update(game_version=V,updated_at=now)
        manual_changes['payload/version.json']=js(ver)
        for k in ('apply_patch.ps1','README_RU.txt'):
            manual_changes[k]=z.read(k).replace(b'1.1.4',V.encode())
        manual_changes['README_RU.txt']=(NOTE+'\r\nВерсия игры 1.1.5, версия лаунчера 1.1.4. Только для локальной проверки до приёмки.\r\n'+manual_changes['README_RU.txt'].decode('utf-8-sig')).encode('utf-8-sig')
    a=out/'auto_update';a.mkdir(parents=True)
    hand=out/'manual_patch';hand.mkdir()
    m.update(game_version=V,changelog=NOTE,released_at=now)
    seen=set()
    for item in m['files']:
        f=old/item['path'];assert sha(f.read_bytes())==item['sha256']
        item['path']=item['path'].replace('v1.1.4','v'+V)
        item['url']=item['url'].replace('v1.1.4','v'+V)
        new=a/item['path']
        with zipfile.ZipFile(f) as z:
            edits={k:b for k,b in changed.items() if k in z.namelist()}
            for k in edits:assert updater.allowed(k),k
        if edits:patchzip(f,new,edits)
        else:shutil.copyfile(f,new)
        if item.get('target_path') in edits:item['target_sha256']=sha(edits[item['target_path']])
        seen.update(edits);item.update(meta(new.read_bytes()))
    assert seen==set(changed)
    exe='Fallout2_NextGen_Launcher.exe'
    shutil.copyfile(old/exe,a/exe)
    assert sha((a/exe).read_bytes())==m['launcher_exe']['sha256']
    m['launcher_exe']['url']=m['launcher_exe']['url'].replace('v1.1.4','v'+V)
    updater.validate(m)
    assert not m.get('_update_signature') and updater.parse_semver(V)>updater.parse_semver('1.1.4')
    (a/'manifest.unsigned.json').write_bytes(js(m))
    patchzip(manual,hand/('Patch_UWE_v'+V+'_Manual.zip'),manual_changes)
    (out/'SHA256SUMS.txt').write_text(''.join(sha(f.read_bytes())+'  '+f.relative_to(out).as_posix()+'\n' for f in sorted(out.rglob('*')) if f.is_file()),encoding='ascii')
    print(REL,meta(combat))
    print(out)
if __name__=='__main__':build(BASE.parent/'v1.1.5_AI_RC2')
