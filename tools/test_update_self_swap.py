"""Synthetic self-update transaction/rollback. Never launches any executable."""
import hashlib, io, json, sys, tempfile, threading, unittest, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from test_update_signatures import app, trust, signing, auth, Ed25519PrivateKey, put

class Handoff(BaseException):
    pass

class SelfSwap(unittest.TestCase):
    def run_case(self, ready):
        data = {}
        class HTTP(BaseHTTPRequestHandler):
            def log_message(self, *_): pass
            def do_HEAD(self): self.respond(False)
            def do_GET(self): self.respond(True)
            def respond(self, body):
                b = data.get(self.path)
                if b is None:
                    self.send_error(404); return
                self.send_response(200)
                self.send_header('Content-Length', str(len(b)))
                self.end_headers()
                if body: self.wfile.write(b)
        class Child:
            def poll(self): return None if ready else 1
        key = Ed25519PrivateKey.generate()
        pub = key.public_key().public_bytes_raw()
        pins = {auth.key_id(pub):pub}
        with ThreadingHTTPServer(('127.0.0.1',0),HTTP) as srv, tempfile.TemporaryDirectory(prefix='UWE selfswap ') as folder:
            t=threading.Thread(target=srv.serve_forever,daemon=True); t.start()
            try:
                root=Path(folder).resolve(); stage=root/'_update_staging'; exe=root/app.EXE
                old=b'not an executable: old'; new=b'not an executable: new'
                exe.write_bytes(old)
                put(root,'Fallout2_Gameplay/fallout2.exe')
                rel='Fallout2_Gameplay/mods/qa_update.msg'
                put(root,rel); original=(root/rel).read_bytes()
                save=root/'Fallout2_Gameplay/data/savegame/slot01/save.dat'; save.parent.mkdir(parents=True); save.write_bytes(b'preserve')
                version=root/'version.json'; version.write_text('{"game_version":"1.1.1","launcher_version":"1.1.1"}')
                before=version.read_bytes()
                addr=f'http://127.0.0.1:{srv.server_port}'
                buf=io.BytesIO()
                with zipfile.ZipFile(buf,'w') as z: z.writestr(rel,b'updated')
                data['/patch.zip']=buf.getvalue(); data['/new.exe']=new
                def meta(url): return dict(url=addr+url,size=len(data[url]),sha256=hashlib.sha256(data[url]).hexdigest())
                spec=dict(game_version='1.1.3',launcher_version='1.1.3',changelog='QA',files=[dict(meta('/patch.zip'),path='patch.zip',component='gameplay')],launcher_exe=meta('/new.exe'))
                data['/manifest.json']=signing.sign_manifest(json.dumps(spec).encode(),key,pins=pins)
                launches=[]
                def fake_popen(args,**kw):
                    launches.append([str(x) for x in args])
                    if '--updated' in args and ready: (stage/'ready').touch()
                    return Child()
                with patch.object(trust,'PINNED_KEYS',pins),patch.object(app,'MANIFEST_URLS',[addr+'/manifest.json']),patch.object(app,'is_game_running',return_value=False),patch.object(app.subprocess,'Popen',side_effect=fake_popen),patch.object(app.os,'_exit',side_effect=Handoff):
                    client=app.GameUpdater(str(root)); self.assertEqual(client.check_for_updates()['phase'],'available')
                    with patch.object(sys,'frozen',True,create=True),patch.object(sys,'executable',str(exe)):
                        try:
                            client._run_update_worker()
                        except Handoff:
                            pass
                        else:
                            self.fail(str(client.state))
                    self.assertTrue((stage/'transaction.json').is_file()); self.assertEqual((stage/app.NEW).read_bytes(),new)
                    self.assertEqual(exe.read_bytes(),old); self.assertEqual((root/rel).read_bytes(),b'updated')
                    with patch.object(sys,'executable',str(stage/'finish.exe')),patch.object(sys,'argv',['finish.exe']): app.finish()
                    self.assertFalse((stage/'transaction.json').exists())
                    self.assertEqual(save.read_bytes(),b'preserve')
                    if ready:
                        self.assertEqual(exe.read_bytes(),new); self.assertEqual(json.loads(version.read_bytes())['game_version'],'1.1.3'); self.assertEqual((root/rel).read_bytes(),b'updated')
                        self.assertEqual(app.GameUpdater(str(root)).check_for_updates()['phase'],'up_to_date')
                    else:
                        self.assertEqual(exe.read_bytes(),old); self.assertEqual(version.read_bytes(),before); self.assertEqual((root/rel).read_bytes(),original)
                        self.assertTrue(any('--rolled-back' in args for args in launches))
            finally: srv.shutdown(); t.join()
    def test_self_swap_ready(self): self.run_case(True)
    def test_self_swap_rollback(self): self.run_case(False)

if __name__=='__main__': unittest.main(verbosity=2)
