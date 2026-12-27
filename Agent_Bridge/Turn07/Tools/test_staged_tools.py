"""Turn07 independent checks. All writes are confined to a fresh temporary fixture.
No game launch. Real profile resources are only read as an immutable snapshot.
"""
from pathlib import Path
import contextlib, io, hashlib, sys, tempfile, struct, zlib, os, ast
from unittest.mock import patch

ROOT=Path(__file__).resolve().parent
TOOLS=ROOT/'Verified'/'tools'
sys.path.insert(0,str(TOOLS))
import engine_full_audit as en
import deep_balance_audit as da
import switch_balance_preset as sw
PROFILE=sw.LIVE
PRESETS=ROOT.parents[2]/'balance_presets'
assert PRESETS.is_dir() and TOOLS.is_dir()
# No runtime bypass: all reads of original assets are complete before the write-only fixture stage.
resources=en.build_profile_vfs(PROFILE)
files=set(sw.ALLOW) | {sw.QOL,'mods/fo2tweaks.ini','mods/upu.ini','mods/mods_order.txt',
                      'sfall/drugs.ini','sfall/books.ini'}
source={rel:(PROFILE/rel).read_bytes() for rel in files}
references={(name,rel):(PRESETS/name/rel).read_bytes()
            for name in (sw.BASE,sw.REWORK) for rel in [*sw.ALLOW,sw.QOL]
            if (PRESETS/name/rel).is_file()}

def fail_if_ok(error_type,func,*args,**kwargs):
    try:
        func(*args,**kwargs)
    except error_type:
        return
    raise AssertionError(f'No {error_type} raised: {func!r}')

def fingerprint(root):
    return {f.relative_to(root).as_posix():hashlib.sha256(f.read_bytes()).hexdigest()
            for f in root.rglob('*') if f.is_file()}

def synthetic_dat(payload):
    name=b'test.bin'
    data=zlib.compress(payload)
    tree=struct.pack('<II',1,len(name))+name+struct.pack('<BIII',1,len(payload),len(data),0)
    return data+tree+struct.pack('<II',len(tree),len(data)+len(tree)+8)

def run_fixture(tmp):
    # A unique, direct child of Tools only. No links, no external process or mod deployment.
    assert tmp.parent==ROOT and tmp.resolve()==tmp and tmp.name.startswith('fixture-')
    profile=tmp/'Fallout2_Gameplay'
    refs=tmp/'balance_presets'
    for rel,data in source.items():
        dest=profile/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        suffix=b'\r\n[ZTEST]\r\nunknown=9876;opt \x90\r\n' if rel in sw.ALLOW else b''
        if rel=='ddraw.ini':
            assert b'WorldMapEncounterRate=28' in data
            data=data.replace(b'WorldMapEncounterRate=28',b'WorldMapEncounterRate  =  28 ; kept')
        dest.write_bytes(data+suffix)
    for (name,rel),data in references.items():
        dest=refs/name/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    # Sentinel, not a copied game/archive. Actual INTs are checked via the read-only indexed winners.
    (profile/'mods/ecco_top_compat.dat').write_bytes(b'NO ARCHIVED DAT REPLACEMENT')
    (profile/'current_balance_preset.txt').write_bytes(b'baseline_verified')
    before=fingerprint(profile)
    assert sw.detect(profile,refs)==sw.REWORK
    assert sw.run(profile,refs,sw.BASE,False)
    assert fingerprint(profile)==before and not (tmp/'_balance_backups').exists()
    assert not list(tmp.rglob('*.lock'))
    fail_if_ok(ValueError,sw.run,tmp/'Fallout2_HD',refs,sw.BASE,False)
    print('PASS dry-run no changes, stale marker ignored, wrong target rejected',file=sys.stderr)
    # Only the disposable fixture is writable. Guard test first exercises explicit refusal.
    def fixture_only():
        assert profile.resolve().parent==tmp and refs.resolve().parent==tmp
    def read_only_vfs(path,**kwargs):
        assert Path(path)==profile and not kwargs.get('overlay')
        return resources
    replace=sw._replace
    def fixture_replace(path,data):
        assert path.resolve().is_relative_to(tmp)
        return replace(path,data)
    def operation(command):
        assert profile!=PROFILE and profile.is_relative_to(tmp)
        return sw.run(profile,refs,command,apply=True)
    with patch.object(sw,'_require_stopped',side_effect=RuntimeError('test: game active')):
        fail_if_ok(RuntimeError,operation,sw.BASE)
        assert before==fingerprint(profile)
    print('PASS active process refusal before any write',file=sys.stderr)
    with patch.object(sw,'_require_stopped',fixture_only),patch.object(da,'build_profile_vfs',read_only_vfs),patch.object(sw,'_replace',fixture_replace):
        assert operation(sw.BASE)
        assert sw.detect(profile,refs)==sw.BASE
        assert not da.audit_profile_balance('Gameplay',profile,preset=sw.BASE,presets_dir=refs)
        assert da.audit_profile_balance('Gameplay',profile,preset=sw.REWORK,presets_dir=refs)
        changed={key for key,v in fingerprint(profile).items() if v!=before[key]}
        assert changed==set(sw.ALLOW)
        for rel in sw.ALLOW:
            assert b'unknown=9876;opt \x90' in (profile/rel).read_bytes()
        original=(profile/'ddraw.ini').read_bytes().replace(b'WorldMapEncounterRate  =  14 ; kept',b'WorldMapEncounterRate  =  28 ; kept')
        assert hashlib.sha256(original).hexdigest()==before['ddraw.ini']
        backup,=list((tmp/'_balance_backups').iterdir())
        assert fingerprint(backup)=={k:before[k] for k in changed}
        assert operation(sw.REWORK)
        assert sw.detect(profile,refs)==sw.REWORK and fingerprint(profile)==before
        print('PASS baseline/rework 207 keys, 10 exact backups, typed references, unknown bytes and full round-trip',file=sys.stderr)
        n=0
        def fail_third(path,data):
            nonlocal n
            if path.is_relative_to(profile):
                n+=1
                if n==3:
                    raise OSError('synthetic disk fault')
            fixture_replace(path,data)
        with patch.object(sw,'_replace',fail_third):
            fail_if_ok(OSError,operation,sw.BASE)
            assert n==5
        assert fingerprint(profile)==before
        drugs=profile/'sfall/drugs.ini'
        drugs.write_bytes(source['sfall/drugs.ini'].replace(b'NumEffects=1',b'NumEffects=2'))
        negative=fingerprint(profile)
        try:
            operation(sw.BASE)
        except ValueError as exc:
            assert '612' in str(exc) and '110' in str(exc) and 'Balance audit failed' in str(exc)
        else:
            raise AssertionError('Changed queue limits were accepted')
        assert fingerprint(profile)==negative
        drugs.write_bytes(source['sfall/drugs.ini'])
        assert fingerprint(profile)==before
        print('PASS rollback: 3rd replacement and post-write audit PID 612/110; no partial state',file=sys.stderr)
        q=profile/sw.QOL
        q.write_bytes(q.read_bytes()+b'\r\n; sentinel\r\n')
        assert operation('save_rework')
        assert (refs/sw.REWORK/sw.QOL).read_bytes()==q.read_bytes()
        assert operation(sw.BASE) and operation(sw.REWORK)
        assert q.read_bytes().endswith(b'; sentinel\r\n')
        assert (refs/sw.REWORK/'ddraw.ini').read_bytes()==references[sw.REWORK,'ddraw.ini']
        print('PASS save_rework QoL snapshot; no replay of interface, no replacement of ddraw.ini',file=sys.stderr)
        data=(refs/sw.BASE/'sfall/stats.ini').read_bytes()
        (refs/sw.BASE/'sfall/stats.ini').write_bytes(data.replace(b'shift2=-2',b'shift2=-4'))
        state=fingerprint(profile)
        fail_if_ok(ValueError,operation,sw.BASE)
        assert fingerprint(profile)==state
        print('PASS tampered reference blocked',file=sys.stderr)
        raw=b'\xef\xbb\xbf[Misc]\r\r\nWorldMapEncounterRate  =  28 ;x\r\r\nCustom=42\r\r\n'
        out=sw.render(raw,'ddraw.ini',{('Misc','WorldMapEncounterRate'):b'14'})
        assert out==raw.replace(b'28',b'14')
        fail_if_ok(ValueError,sw.project,raw+b'WorldMapEncounterRate=99\r\n','ddraw.ini')
        assert not list(tmp.rglob('*.lock')) and not list(tmp.rglob('*.tmp'))
        print('PASS CRCRLF/BOM/spacing/inline comment and duplicate key refusal',file=sys.stderr)
    p=tmp/'synthetic.dat'
    encoded=synthetic_dat(b'verified')
    p.write_bytes(encoded)
    assert en.extract_dat2_file(en.read_dat2_directory(p)['test.bin'])==b'verified'
    p.write_bytes(encoded[:-4]+struct.pack('<I',len(encoded)-1))
    fail_if_ok(ValueError,en.read_dat2_directory,p)
    p.write_bytes(encoded[:-8]+struct.pack('<II',12,len(encoded)))
    fail_if_ok(ValueError,en.read_dat2_directory,p)
    p.write_bytes(bytes([encoded[0]^0xff])+encoded[1:])
    fail_if_ok(ValueError,en.extract_dat2_file,en.read_dat2_directory(p)['test.bin'])
    p.write_bytes(encoded[:-12]+struct.pack('<I',99999)+encoded[-8:])
    fail_if_ok(ValueError,en.read_dat2_directory,p)
    print('PASS DAT2 valid, wrong total, bad tree, zlib, bounds',file=sys.stderr)
    cfg=tmp/'prefs.cfg'
    for cycle,expect in [('1.55','pass'),('1','warn'),('0','fail'),('1.55bad','fail'),('100000000000','fail')]:
        cfg.write_bytes(('[system]\ncycle_speed_factor='+cycle+'\nlanguage=russian\n[preferences]\nplayer_speedup=1\n').encode())
        a=en.EngineAuditor(tmp/'Fallout2_HD')
        a._check_preferences(cfg)
        assert ('fail' if a.failures else 'warn' if a.warnings else 'pass')==expect
    print('PASS bounded palette setting / CE integer normalization',file=sys.stderr)
    for name in ('pack_dat','deploy_kcyellow_fix','build_run3_balance'):
        code=ast.parse((TOOLS/(name+'.py')).read_text('utf8'))
        gate,=[node for node in code.body if isinstance(node,ast.If) and '__name__' in ast.unparse(node.test)]
        assert isinstance(gate.body[0],ast.Raise)
        assert not any(isinstance(node,(ast.For,ast.While,ast.With)) for node in code.body)
    print('PASS legacy stand-alone guards via AST only (no execution of legacy scripts)',file=sys.stderr)

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='fixture-',dir=ROOT) as folder:
        tmp=Path(folder)
        with contextlib.redirect_stdout(io.StringIO()):
            run_fixture(tmp)
    assert not tmp.exists()
    assert all((PROFILE/rel).read_bytes()==data for rel,data in source.items())
    print('PASS no fixture remains; live source INIs/order identical')
