"""Loopback only. No production key, release, EXE, profile or update server."""
import sys, tempfile, hashlib, io, json, zipfile, threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).parent))
from test_update_signatures import app, trust, signing, auth, Ed25519PrivateKey, put

def run():
    data={}
    calls=[]
    class Server(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_HEAD(self): self.respond(False)
        def do_GET(self): self.respond(True)
        def respond(self,body):
            calls.append((self.command,self.path))
            if self.path not in data:
                self.send_error(404)
                return
            buf=data[self.path]
            self.send_response(200)
            self.send_header('Content-Length',str(len(buf)))
            self.end_headers()
            if body:self.wfile.write(buf)
    key=Ed25519PrivateKey.generate()
    pub=key.public_key().public_bytes_raw()
    pins={auth.key_id(pub):pub}
    with ThreadingHTTPServer(('127.0.0.1',0),Server) as srv,tempfile.TemporaryDirectory(prefix='UWE проверка ') as folder:
        addr=f'http://127.0.0.1:{srv.server_port}'
        root=Path(folder)
        profile='Fallout2_Gameplay/'
        rel=profile+'mods/qa_update.msg'
        put(root,profile+'fallout2.exe')
        save=root/profile/'data/savegame/slot01/save.dat'
        save.parent.mkdir(parents=True)
        save.write_bytes(b'preserve')
        (root/'version.json').write_text('{"game_version":"1.1.1","launcher_version":"1.1.1"}')
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:z.writestr(rel,b'updated')
        payload=buf.getvalue()
        spec=dict(game_version='1.1.3',launcher_version='1.1.3',changelog='QA',files=[dict(component='gameplay',path='fixture.zip',url=addr+'/fixture.zip',size=len(payload),sha256=hashlib.sha256(payload).hexdigest())])
        t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
        try:
            with patch.object(trust,'PINNED_KEYS',pins),patch.object(app,'MANIFEST_URLS',[addr+'/manifest.json']),patch.object(app,'is_game_running',return_value=False):
                client=app.GameUpdater(str(root))
                st=client.check_for_updates()
                assert st.get('no_release'),st
                data['/manifest.json']=signing.sign_manifest(json.dumps(spec).encode(),key,pins=pins)
                data['/fixture.zip']=payload
                st=client.check_for_updates()
                assert st['phase']=='available',st
                client._run_update_worker()
                assert client.state['phase']=='done',client.state
                assert (root/rel).read_bytes()==b'updated' and save.read_bytes()==b'preserve'
                assert client.get_local_version()=='1.1.3'
                assert client.check_for_updates()['phase']=='up_to_date'
                print('PASS 404 -> signed HTTP update 1.1.1 to 1.1.3 -> installed -> save preserved -> current',calls)
        finally:srv.shutdown();t.join()
if __name__=='__main__':run()
