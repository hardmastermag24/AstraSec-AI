import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from tools import receive_local as receiver


def package(corrupt=False, traversal=False):
    contents = {name: b'local baseline\n' for name in receiver.ALLOWED - {'manifest.json'}}
    records = [{'name': name, 'size': len(body), 'sha256': hashlib.sha256(body).hexdigest()} for name, body in contents.items()]
    if corrupt:
        records[0]['sha256'] = '0' * 64
    contents['manifest.json'] = json.dumps({'files': records}).encode()
    if traversal:
        contents['../escape.txt'] = b'bad'
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, body in contents.items():
            z.writestr(name, body)
    return out.getvalue()


class ReceiverTests(unittest.TestCase):
    def call(self, raw, address='192.168.172.10'):
        statuses = []
        handler = SimpleNamespace(client_address=(address, 1234), path='/upload', headers={'Content-Length': str(len(raw))}, connection=SimpleNamespace(settimeout=lambda value: None), rfile=io.BytesIO(raw), wfile=io.BytesIO(), server=SimpleNamespace(shutdown=lambda: None), send_error=lambda code, *args: statuses.append(code), send_response=lambda code: statuses.append(code), send_header=lambda *args: None, end_headers=lambda: None)
        receiver.Handler.do_POST(handler)
        return statuses

    def test_valid_capture_preserved(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(receiver, 'ROOT', Path(tmp)):
            self.assertEqual(self.call(package()), [200])
            receipt = json.loads((Path(tmp) / 'data/ultima_captura_local.json').read_text())
            self.assertTrue(receipt['hashes_verified'])
            self.assertEqual(len(list(Path(receipt['folder']).glob('*.txt'))), 6)

    def test_tampered_hash_rejected(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(receiver, 'ROOT', Path(tmp)):
            self.assertEqual(self.call(package(corrupt=True)), [400])
            self.assertFalse((Path(tmp) / 'data').exists())

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(receiver, 'ROOT', Path(tmp)):
            self.assertEqual(self.call(package(traversal=True)), [400])
            self.assertFalse((Path(tmp) / 'data').exists())

    def test_other_client_rejected(self):
        self.assertEqual(self.call(package(), address='192.168.172.20'), [403])


if __name__ == '__main__':
    unittest.main()
