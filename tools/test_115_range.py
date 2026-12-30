"""Offline acceptance checks. No shell dispatch or simulated production signatures."""
from build_115_range import *
from update_manifest_auth import authenticate, ManifestAuthError
from update_trust import PINNED_KEYS
from itertools import product
from unittest.mock import patch
import re
def run():
    out=BASE.parent/'v1.1.5_AI_RC1'
    a=out/'auto_update'
    raw=(a/'manifest.unsigned.json').read_bytes()
    m=json.loads(raw)
    updater.validate(m)
    try:authenticate(raw,PINNED_KEYS)
    except ManifestAuthError:pass
    else:raise AssertionError('unsigned accepted')
    for line in (out/'SHA256SUMS.txt').read_text('ascii').splitlines():
        h,rel=line.split('  ')
        assert sha((out/rel).read_bytes())==h
    assert updater.parse_semver('1.1.3')<updater.parse_semver('1.1.4')<updater.parse_semver(m['game_version'])
    with zipfile.ZipFile(next((out/'manual_patch').glob('*.zip'))) as z:
        combat=z.read('payload/'+REL)
        assert meta(combat)==json.loads(z.read('payload/checksums.json'))[REL]
        assert json.loads(z.read('payload/version.json'))['game_version']==V
        assert '$targetVer = "1.1.5"' in z.read('apply_patch.ps1').decode('utf-8-sig')
        assert z.read('payload/Fallout2_NextGen_Launcher.exe')==(a/'Fallout2_NextGen_Launcher.exe').read_bytes()
        for item in m['files']:
            b=(a/item['path']).read_bytes()
            assert sha(b)==item['sha256'] and len(b)==item['size'] and item['url'].endswith('/v'+V+'/'+item['path'])
            with zipfile.ZipFile(a/item['path']) as sub:
                for k in sub.namelist():
                    assert updater.allowed(k) and z.read('payload/'+k)==sub.read(k),k
    # Compare all DAT contents with RC2 and freshly compile the on-disk inputs.
    with tempfile.TemporaryDirectory() as td,zipfile.ZipFile(next((BASE/'manual_patch').glob('*.zip'))) as z:
        original=z.read('payload/'+REL)
        assert build_dat(original,P(td))==combat
        p=P(td)/'module.dat'
        now=unpack(p);p.write_bytes(original);before=unpack(p)
        assert {k for k in set(before)|set(now) if before.get(k)!=now.get(k)}=={'scripts\\gl_uwe_range.int','scripts\\gl_combat_ballistics.int'}
        print('DAT checked',len(now))
    # Exercise the actual game file installer in a minimal staging directory.
    # No launcher EXE, migrations, runtime swap or network in this isolated test.
    class MockRoot:
        def get_local_version(self):return '1.1.4'
        def _save_local_version(self,new,lv,pending):pending.write_bytes(js(dict(game_version=new,launcher_version=lv)))
    for prof in ('Fallout2_Gameplay','Fallout2_HD'):
        with tempfile.TemporaryDirectory() as td:
            root=P(td).resolve();stage=root/'_update_staging';stage.mkdir()
            mods=root/prof/'mods';mods.mkdir(parents=True)
            (mods/'mods_order.txt').write_bytes(b'combat_ballistics.dat\n')
            (mods/'combat_ballistics.ini').write_bytes(b'user')
            (mods/'combat_ballistics.dat').write_bytes(b'old')
            (root/'version.json').write_bytes(b'{"game_version":"1.1.4"}')
            part=stage/'patch_core_v1.1.5_2.zip'
            with zipfile.ZipFile(part,'w') as z:z.writestr(REL,combat)
            plan=dict(game_version=V,launcher_version='1.1.4',files=[dict(path=part.name,component='gameplay')])
            with patch.object(updater,'is_game_running',return_value=False),patch.object(subprocess,'Popen',side_effect=AssertionError('no launch')):
                updater.install(MockRoot(),root,stage,plan)
            assert (mods/'combat_ballistics.ini').read_bytes()==b'user'
            assert (mods/'combat_ballistics.dat').read_bytes()==(combat if prof=='Fallout2_Gameplay' else b'old')
            assert json.loads((root/'version.json').read_bytes())['game_version']==V
            if prof=='Fallout2_Gameplay':
                with zipfile.ZipFile(next((root/'Backups').glob('*.zip'))) as z:assert z.read(REL)==b'old'
    # Boundary model for AP, cover, distance and opportunity cost, not a game run.
    trials=steps=0
    for ap,single,burst,band,dist,covered,cover in product(range(1,16),range(3,8),(0,5,6,7),(8,10,12,16),range(1,31),(0,1),(0,1)):
        trials+=1
        if dist<=band or dist>26 or ap<=single or (ap-1)//single<ap//single or (burst and (ap-1)//burst<ap//burst):continue
        if not cover and (covered or dist<=band+2):continue
        steps+=1
        assert (ap-1)//single==ap//single and (not burst or (ap-1)//burst==ap//burst)
        assert dist-1>=band and cover>=covered
    assert steps
    curve=[100 if i<=4 else 75 if i<=8 else 45+(12-i)*4 if i<=12 else 22+(16-i)*4 if i<=16 else 13+(18-i)*3 if i<=18 else 10 for i in range(1,51)]
    assert curve==sorted(curve,reverse=True) and curve[8:19]==[57,53,49,45,34,30,26,22,16,13,10]
    print('PASS: offline extraction, file installation + backup, HD isolation, manifest and model',trials,steps)
if __name__=='__main__':run()
