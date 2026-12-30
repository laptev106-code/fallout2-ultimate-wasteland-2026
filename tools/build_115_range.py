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
NOTE='UWE 1.1.5. Стрелки с картечью могут сделать платный шаг к цели с учётом укрытия. Для спутников с приоритетом стрельбы ограничена погоня. Смягчён спад урона картечи на 9–18 гексах. Включены исправления 1.1.4 RC2.'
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
        changed={REL:combat,'CHANGELOG_2026.txt':log,'Fallout2_Gameplay/CHANGELOG_2026.txt':log}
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
if __name__=='__main__':build(BASE.parent/'v1.1.5_AI_RC1')
