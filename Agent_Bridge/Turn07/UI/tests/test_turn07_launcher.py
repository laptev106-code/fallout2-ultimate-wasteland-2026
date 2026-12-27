"""Offline Turn 07 bridge regression tests: python -B tests/test_turn07_launcher.py.
No real games, user saves, NVAPI calls, desktop, network or updater downloads.
"""
import ctypes
import hashlib
import json
import struct
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch

BASE = Path(__file__).resolve().parents[1]
STAGE = BASE/'launcher_nextgen'
# Can run against a sparse review overlay or a complete master checkout.
MASTER = next((p/'launcher_nextgen' for p in (BASE, *BASE.parents)
               if (p/'launcher_nextgen/update_manifest_auth.py').is_file()), STAGE)
RELEASE = BASE.parent/'Release/launcher_nextgen'
sys.path[:0] = [str(STAGE), str(RELEASE), str(MASTER)]
sys.dont_write_bytecode = True
sys.modules['webview'] = types.ModuleType('webview')
with patch.object(ctypes, 'windll', types.SimpleNamespace(), create=True):
    import main
B = main.LauncherBridge
up = main.updater


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root):
    return {str(p.relative_to(root)):digest(p) for p in root.rglob('*') if p.is_file()}


def populate(root, name, count='0', page='1'):
    d = root/name
    mods = d/'mods'
    mods.mkdir(parents=True)
    (d/'fallout2.exe').write_bytes(b'engine.marker')
    (d/'ddraw.dll').write_bytes(b'sfall.marker')
    (d/'ddraw.ini').write_bytes(('[Main]\r\n[Speed]\r\n[Graphics]\r\nGraphicsWidth=1920\r\nGraphicsHeight=1080\r\n'
        '[System]\r\n[Misc]\r\n; AutoQuickSave=4\r\nExtraSaveSlots=1\r\n'
        'AutoQuickSave = '+count+' ; пользователь\r\nAutoQuickSavePage='+page+'\r\n'
        '[Other]\r\nAutoQuickSave=5\r\n[Debugging]\r\n').encode('cp1251'))
    (d/'f2_res.ini').write_text('[MAIN]\nSCR_WIDTH=960\nSCR_HEIGHT=540\nWINDOWED=0\nWINDOWED_FULLSCREEN=0\nSCALE_2X=0\nREFRESH_RATE=75\n')
    (d/'fallout2.cfg').write_text('[system]\nlanguage=russian\n[screen]\n')
    (mods/'gl_laststand.ini').write_text('[Settings]\nEnabled=0\nEnableSurrender=1\nEnableMapEscape=0\n')
    (mods/'fo2tweaks.ini').write_text('[main]\nauto_reload=1\n[highlighting]\nskip_empty=0\n')
    order = []
    if name == 'Fallout2_Gameplay':
        order = ['rpu_y_ecco.dat', 'qa_ecCo_apcost_fix.dat', 'qa_medicine_nagor_revive.dat']
        for f in order:
            (mods/f).write_bytes(b'package.marker')
        for f in ['survival_rest.ini','companion_revive.ini']:
            (mods/f).write_text('[General]\nEnabled=1\n[Combat]\nRepeatStimApPenalty=2\n')
        (d/'ecco_config').mkdir()
        (d/'ecco_config/misc.ini').write_text('[HEALING_SKILLS]\nskill_use_mod=1\n')
    (mods/'mods_order.txt').write_text('\n'.join(order)+'\n')
    return d


class BridgeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=BASE, prefix='qa_launcher_')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.g = populate(self.root, 'Fallout2_Gameplay')
        self.h = populate(self.root, 'Fallout2_HD')
        self.running = self.enterContext(patch.object(up, 'is_game_running', return_value=False))
        self.enterContext(patch.object(ctypes, 'windll', types.SimpleNamespace(), create=True))
        self.drs = self.enterContext(patch.object(B, '_ensure_nvidia_drs_profile', side_effect=lambda fps:{'status':'verified','fps':fps}))
        self.popen = self.enterContext(patch.object(main.subprocess, 'Popen', side_effect=AssertionError('No external executables')))
        self.b = B(str(self.root))
        self.drs.reset_mock()

    def save(self, **kw):
        cfg = self.b.read_config()
        cfg.update(kw)
        result = self.b.save_config(cfg)
        self.assertEqual(result['status'], 'success', result)
        return result

    def test_legacy_golden_never_arms_unsafe_rotation(self):
        golden=self.root/'templates/golden_configs'
        golden.mkdir(parents=True)
        (golden/'ddraw.ini').write_bytes(b'[Misc]\r\nAutoQuickSave=7\r\nAutoQuickSavePage=1\r\n')
        (self.h/'ddraw.ini').write_bytes(b'[Misc]\r\nAutoQuickSave=2\r\nAutoQuickSavePage=-1\r\n')
        (self.g/'ddraw.ini').write_bytes(b'[Misc]\r\nAutoQuickSave=7\x00\x00')
        for d in (self.g, self.h):
            self.b._validate_and_heal_ini(str(d))
        self.assertEqual(self.b._quick_save_pair(self.g), ('0','1'))
        self.assertEqual(self.b._quick_save_pair(self.h), ('2','-1'))

    def test_quick_presets(self):
        for page in ('7', '8', '9', '0', '99'):
            self.save(autoQuickSave='1', autoQuickSavePage=page, quickSaveChanged=True)
            for d in self.g, self.h:
                self.assertEqual(self.b._quick_save_pair(d), ('1', page))
                raw = (d/'ddraw.ini').read_bytes()
                self.assertIn(b'[Other]\r\nAutoQuickSave=5', raw)
                self.assertIn('; пользователь'.encode('cp1251'), raw)
            self.save(autoQuickSave='0', quickSaveChanged=True)
            self.assertEqual(self.b._quick_save_pair(self.g), ('0', page))
        r = self.b.save_config({'autoQuickSave':'8'})
        self.assertEqual(r['status'], 'success', r)
        self.assertEqual(self.b._quick_save_pair(self.g), ('1','8'))

    def test_custom_quick_per_profile(self):
        for d, n, p in ((self.g, '10', '79'), (self.h, '3', '-1')):
            self.b._safe_write_ini_key(d/'ddraw.ini', {'AutoQuickSave': n, 'AutoQuickSavePage': p},
                 section_hints={'AutoQuickSave':'[Misc]', 'AutoQuickSavePage':'[Misc]'})
        cfg = self.b.read_config()
        self.assertTrue(cfg['quickSaveMixed'])
        self.assertEqual((cfg['autoQuickSave'], cfg['autoQuickSavePage']), ('10','79'))
        self.save(musicVol=42)
        self.save(gameLanguage='english', quickSaveChanged=False)
        self.b._apply_config(dict(cfg, autoQuickSave='7', autoQuickSavePage='1'), persist=False)
        self.assertEqual(self.b._quick_save_pair(self.g), ('10','79'))
        self.assertEqual(self.b._quick_save_pair(self.h), ('3','-1'))

    def test_rejection_before_write(self):
        for bad in ({'autoQuickSave': '11', 'autoQuickSavePage': '1'}, {'autoQuickSave': '1', 'autoQuickSavePage': '100'},
                    {'autoQuickSave': '3', 'autoQuickSavePage': '99'}, {'autoQuickSave': '1', 'autoQuickSavePage': '-1'},
                    {'resolution': '1920x1080', 'scale': '4x'},{'resolution': '2560x1440', 'scale': '4x'},
                    {'resolution': '1600x900', 'scale': '2x'},{'resolution': '1280x720', 'scale': '2x'},
                    {'resolution': '640x479', 'scale': '1x'},{'resolution': '639x480', 'scale': '1x'},
                    {'scale': '3x'},{'mode': 'broken'},{'fpsLock': 75},{'survivalMedicineRevive': False}):
            before = snapshot(self.root)
            result = self.b.save_config(dict(self.b.read_config(), **bad))
            self.assertEqual(result['status'], 'error', (bad,result))
            self.assertEqual(snapshot(self.root),before)
        self.drs.assert_not_called()

    def test_windowed_round_trip(self):
        for mode in ('windowed','borderless','fullscreen'):
            for resolution, scale in [('640x480','1x'),('1920x1080','2x'),('3840x2160','4x'),
                                      ('2560x1920','4x'),('1280x960','2x'),('1366x768','1x')]:
                self.save(resolution=resolution,scale=scale,mode=mode)
                cfg = self.b.read_config()
                self.assertEqual((cfg['resolution'],cfg['scale'],cfg['mode']), (resolution,scale,mode))
                self.save()
                self.assertEqual(self.b.read_config()['scale'], scale)
                gfx = self.b._ini_section(self.g/'ddraw.ini','Graphics')
                self.assertEqual(gfx['graphicswidth'],'0' if mode=='windowed' else resolution.split('x')[0])
        self.save(resolution='3840x2160',scale='4x',mode='windowed')
        self.b._safe_write_ini_key(self.g/'f2_res.ini',{'SCR_WIDTH': 1024, 'SCR_HEIGHT': 768})
        c = self.b.read_config()
        self.assertEqual((c['resolution'], c['scale']), ('1024x768','1x'))

    def test_fps_apply_play_mocked(self):
        for fps in (0,60,120,144):
            result = self.save(fpsLock=str(fps))
            self.assertEqual(result['drs'],{'status':'verified','fps':fps})
            self.drs.assert_called_with(fps)
            for d in (self.g,self.h):
                self.assertEqual(self.b._ini_section(d/'ddraw.ini','Graphics')['limitfps'],'0')
                self.assertEqual(self.b._ini_section(d/'f2_res.ini','MAIN')['refresh_rate'],'0')
                self.assertEqual(self.b._ini_section(d/'ddraw.ini','System')['processoridle'],'1')
            self.drs.reset_mock()
            with patch.object(main.subprocess, 'Popen') as launch, patch('threading.Thread') as thread:
                r=self.b.launch_profile('gameplay')
                self.assertEqual(r['status'],'success',r)
                self.drs.assert_called_once_with(fps)
                launch.assert_called_once()
                thread.return_value.start.assert_called_once()

    def test_surrender_fields_and_skip_empty(self):
        self.save(lastStandSurrender=False,hlSkipEmpty=True,hlEmptyContainers=True,hlEmptyCorpses=True)
        for folder in self.g,self.h:
            self.assertEqual(self.b._ini_section(folder/'mods/gl_laststand.ini','Settings'),
                {'enabled': '0', 'enablesurrender': '0', 'enablemapescape': '0'})
            vals=self.b._ini_section(folder/'mods/gl_highlighting.ini','Highlighting')
            self.assertEqual((vals['skipempty'],vals['emptycontainers'],vals['emptycorpses']), ('1','0','0'))
        self.save(lastStandSurrender=True,hlSkipEmpty=False,hlEmptyCorpses=True)
        self.assertEqual(self.b._ini_section(self.g/'mods/gl_laststand.ini','Settings'),
                         {'enabled': '0', 'enablesurrender': '1', 'enablemapescape': '0'})
        self.assertTrue(self.b.read_config()['hlEmptyCorpses'])

    def test_readonly_medicine(self):
        self.assertEqual(self.b.read_config()['medicineStatus'],{'rest': True, 'revive': True, 'healing': True, 'apCost': True})
        revive=self.g/'mods/companion_revive.ini'
        revive.write_text('[General]\nEnabled=0\n')
        for p in (revive,self.g/'mods/survival_rest.ini',self.g/'ecco_config/misc.ini'):
            before=digest(p)
            self.save()
            self.assertEqual(digest(p),before)
        self.assertEqual(self.b.read_config()['medicineStatus'],{'rest': True, 'revive': False, 'healing': True, 'apCost': True})
        (self.g/'ecco_config/misc.ini').write_text('[HEALING_SKILLS]\nskill_use_mod=0\n')
        self.assertIs(self.b.read_config()['medicineStatus']['healing'],False)
        (self.g/'mods/qa_ecCo_apcost_fix.dat').unlink()
        self.assertIs(self.b.read_config()['medicineStatus']['apCost'],False)

    def test_game_running(self):
        self.running.return_value=True
        before=snapshot(self.root)
        b=B(str(self.root))
        cfg=b.read_config()
        for result in (b.launch_profile('gameplay'),b.save_config(cfg),b.isolate_legacy_conflicts(),
                       b.restore_save_backup('none.zip'),b.backup_saves(),b.open_saves_folder()):
            self.assertEqual(result['status'],'error')
        self.assertFalse(b.save_panel('new',True,True))
        self.assertFalse(b.check_smart_health()['can_launch'])
        self.assertEqual(snapshot(self.root),before)
        self.drs.assert_not_called()
        self.popen.assert_not_called()

    def test_component_filters(self):
        manifest={}
        for d in (self.g,self.h):
            for name in ('ddraw.dll','fallout2.exe'):
                manifest[d.name+'/'+name]={'sha256':digest(d/name)}
        (self.root/'checksums.json').write_text(json.dumps(manifest))
        self.assertEqual(self.b.verify_integrity()['total'],4)
        for removed, keep, label in ((self.g,self.h,'HD'),(self.h,self.g,'Gameplay')):
            tmp=removed.with_name('_absent')
            removed.rename(tmp)
            removed.mkdir()  # empty leftover directory
            try:
                b=B(str(self.root))
                check=b.verify_integrity()
                self.assertEqual((check['total'],check['missing'],check['passed']), (2,0,2))
                report=b.check_smart_health()
                self.assertEqual([(i['id'],i['status']) for i in report['checks'] if i['id'] in ('Gameplay','HD')],[(label,'warning')])
                self.assertEqual(b.save_config(b.read_config())['status'],'success')
                self.assertFalse(any(removed.iterdir()))
                self.assertEqual(b.read_config()['medicineStatus'] is None, label=='HD')
                (keep/'fallout2.exe').rename(keep/'bad.marker')
                self.assertEqual(b.verify_integrity()['missing'],1)
                (keep/'bad.marker').rename(keep/'fallout2.exe')
            finally:
                removed.rmdir()
                tmp.rename(removed)

    def test_recovery_paths_use_global_ctypes(self):
        # Exercise only early warning/return branches, with no GUI or OS action.
        st=self.root/'_update_staging'
        st.mkdir()
        msg = Mock()
        self.running.return_value=True
        with patch.object(main,'__file__',str(self.root/'main.py')), \
             patch.object(ctypes.windll,'user32',types.SimpleNamespace(MessageBoxW=msg),create=True), \
             patch.object(main,'LauncherBridge',side_effect=RuntimeError('test stop before UI')), \
             patch.object(up,'recover') as recover:
            (st/'transaction.json').write_text('{}')
            with patch.object(sys,'argv',['launcher']):
                main.main()
            recover.assert_not_called()
            msg.assert_called_once()
            (st/'transaction.json').unlink()
            with patch.object(sys,'argv',['launcher','--rolled-back']), \
                 self.assertRaisesRegex(RuntimeError,'test stop before UI'):
                main.main()
            self.assertEqual(msg.call_count,2)

    def test_update_guard(self):
        stage=self.root/'_update_staging'
        stage.mkdir()
        (stage/'transaction.json').write_text('{}')
        before=snapshot(self.root)
        with patch.object(sys,'argv',['launcher','--updated']):
            with self.assertRaises((KeyError,RuntimeError,ValueError)):
                B(str(self.root))
            self.assertEqual(snapshot(self.root), before)
            self.assertFalse((stage/'ready').exists())
            backup=self.root/'Backups/pre_update_v1.0.0_to_v1.1.0.zip'
            backup.parent.mkdir()
            with zipfile.ZipFile(backup,'w'):
                pass
            up.write_json(stage/'transaction.json',{'added': [], 'old': {}, 'backup': backup.relative_to(self.root).as_posix()})
            up.write_json(self.root/'launcher_config.json',{'fpsLock': '60', 'autoQuickSave': '7'})
            b=B(str(self.root))
            self.assertEqual(b._quick_save_pair(self.g), ('0','1'))
            self.assertEqual(b.save_config({})['status'],'error')
            self.drs.assert_not_called()
            self.assertFalse((stage/'ready').exists())
            with patch('threading.Thread') as t:
                self.assertTrue(b.confirm_ui_ready())
                self.assertTrue((stage/'ready').exists())
                self.assertEqual(b.save_config({})['status'],'error')
                self.drs.assert_not_called()
                (stage/'transaction.json').unlink()
                with patch.object(up,'cleanup'):
                    t.call_args.kwargs['target']()
                self.drs.assert_called_once_with(60)


class DrsTests(unittest.TestCase):
    def simulate(self, bad=None):
        calls=[]
        data={}
        apps=set()
        existing=False
        loads=0
        def init():
            calls.append('init')
            return 0
        def create_sess(out):
            calls.append('session')
            out._obj.value=14
            return 0
        def destroy(h):
            calls.append('destroy')
            self.assertEqual(h.value,14)
            return -1 if bad=='destroy' else 0
        def load(h):
            nonlocal loads
            calls.append('load')
            loads+=1
            return -1 if bad=='load' else 0
        def find_prof(h,name,ptr):
            if bad=='profile':
                return -1
            if not existing:
                return -163
            ptr._obj.value=42
            return 0
        def create_prof(h,p,ptr):
            nonlocal existing
            ptr._obj.value=42
            existing=True
            return 0
        def find_app(h,exe,ptr,buf):
            if bad=='foreign':
                ptr._obj.value=999
                return 0
            if exe not in apps:
                return -166
            ptr._obj.value=42
            return 0
        def create_app(h,prof,buf):
            apps.add(bytes(buf._obj)[8:4104].decode('utf-16le').split('\0')[0])
            return 0
        def get_setting(h,prof,sid,buf):
            if sid not in data:
                return -160
            value=data[sid]
            if loads>1 and bad=='verify':
                value+=1
            struct.pack_into('<I',buf._obj,8220,value)
            return 0
        def set_setting(h,prof,buf):
            calls.append('set')
            sid=struct.unpack_from('<I',buf._obj,4100)[0]
            data[sid]=struct.unpack_from('<I',buf._obj,8220)[0]
            return -1 if bad=='set' else 0
        def save(h):
            calls.append('save')
            return -1 if bad=='save' else 0
        funcs={0x0150E828:init,0x0694D52E:create_sess,0xDAD9CFF8:destroy,0x375DBD6B:load,
               0xFCBC7E14:save,0x7E4A9A0B:find_prof,0xCC176068:create_prof,0x4347A9DE:create_app,
               0xEEE566B2:find_app,0x73BF8338:get_setting,0x577DD202:set_setting}
        driver=types.SimpleNamespace(nvapi_QueryInterface=Mock(side_effect=funcs.get))
        with patch.object(ctypes,'WinDLL',return_value=driver,create=True), \
             patch.object(ctypes,'CFUNCTYPE',side_effect=lambda *a: (lambda f:f)), patch('builtins.print'):
            result=B.__new__(B)._ensure_nvidia_drs_profile(120)
        self.assertEqual(calls.count('destroy'),1,calls)
        self.assertEqual(calls[-1],'destroy')
        if bad:
            self.assertEqual(result['status'],'warning',(bad,result))
            if bad in ('foreign','profile','load','set'):
                self.assertNotIn('save',calls)
        else:
            self.assertEqual(result,{'status': 'verified', 'fps': 120})
            self.assertEqual(len(apps),3)
            self.assertEqual(data[0x10835002],120)
            self.assertEqual(loads,2)
            self.assertEqual(calls.count('save'),1)
    def test_driver_model(self):
        for fault in (None,'load','profile','foreign','set','save','verify','destroy'):
            with self.subTest(fault=fault):
                self.simulate(fault)


if __name__ == '__main__':
    unittest.main(verbosity=2)
