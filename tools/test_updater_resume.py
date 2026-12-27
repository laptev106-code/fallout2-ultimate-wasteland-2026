"""Offline regression tests for resumable Fallout 2 updates."""
import hashlib
import importlib.util
import io
from pathlib import Path
import tempfile
import sys
import threading
import unittest
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / "launcher_nextgen" / "updater.py"
sys.path.insert(0, str(source.parent))
spec = importlib.util.spec_from_file_location("fallout_updater_test_target", source)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

content=b"abcdefgh"
digest=hashlib.sha256(content).hexdigest()
class Response(io.BytesIO):
    def __init__(self,status,body,**h):
        super().__init__(body)
        self.status=status
        self.headers=h
class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.up=object.__new__(mod.GameUpdater)
        self.up.staging_dir=str(self.folder)
        self.up._pause_event=threading.Event()
        self.up._head_probe=lambda url: ('"v1"',8,True)
        self.up._set_state=lambda **kw: None
        self.requests=[]
    def partial(self,data=b"abc",tag='"v1"'):
        (self.folder/"asset.dat.part").write_bytes(data)
        (self.folder/"asset.dat.etag").write_text(tag,encoding="utf-8")
    def download(self,*responses):
        queue=iter(responses)
        def request(req,timeout):
            self.requests.append(dict(req.header_items()))
            return next(queue)
        with patch.object(mod.urllib.request,"urlopen",request):
            return self.up._download_with_resume("https://example.invalid/asset.dat","asset.dat",8,digest,0,8)
    def test_strong_range(self):
        self.partial()
        path=self.download(Response(206,b"defgh",**{"Content-Range":"bytes 3-7/8","ETag":'"v1"'}))
        self.assertEqual(Path(path).read_bytes(),content)
        self.assertEqual(self.requests[0]["If-range"],'"v1"')
    def test_server_returns_full(self):
        self.partial()
        self.assertEqual(Path(self.download(Response(200,content))).read_bytes(),content)
    def test_range_mismatch_restarts(self):
        self.partial()
        path=self.download(Response(206,b"xxxxx",**{"Content-Range":"bytes 2-6/8"}), Response(200,content))
        self.assertEqual(Path(path).read_bytes(),content)
        self.assertNotIn("Range",self.requests[1])
    def test_etag_changed_restarts(self):
        self.partial(tag='"v0"')
        self.assertEqual(Path(self.download(Response(200,content))).read_bytes(),content)
        self.assertNotIn("Range",self.requests[0])
    def test_complete_corrupt_partial_restarts(self):
        self.partial(b"xxxxxxxx")
        self.assertEqual(Path(self.download(Response(200,content))).read_bytes(),content)
        self.assertNotIn("Range",self.requests[0])
    def test_complete_valid_partial_needs_no_get(self):
        self.partial(content)
        self.assertEqual(Path(self.download()).read_bytes(),content)
    def test_interrupted_response_kept_as_partial(self):
        with self.assertRaises(OSError):
            self.download(Response(200,b"abc"))
        self.assertEqual((self.folder/"asset.dat.part").read_bytes(),b"abc")
        self.assertFalse((self.folder/"asset.dat").exists())
    def test_bound_size(self):
        with self.assertRaises(ValueError):
            self.download(Response(200,b"abcdefghij"))
        self.assertLessEqual((self.folder/"asset.dat.part").stat().st_size,8)

if __name__ == "__main__":
    unittest.main(verbosity=2)
