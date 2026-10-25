"""One-use evidence receiver restricted to the Host-only Ubuntu address."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import datetime
import hashlib
import io
import json
import threading
import zipfile

ROOT = Path(r'D:\Proyectos-Espejo\AstraSec IA')
COLLECTOR = ROOT / 'tools' / 'collect_ubuntu.py'
ALLOWED = {'sistema.txt', 'disco_raiz.txt', 'red_direcciones.txt', 'red_rutas.txt', 'hora.txt', 'eventos_arranque.txt', 'manifest.json'}
LIMIT = 20 * 1024 * 1024

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.client_address[0] != '192.168.172.10' or self.path != '/collect_ubuntu.py':
            self.send_error(403)
            return
        body = COLLECTOR.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.client_address[0] != '192.168.172.10' or self.path != '/upload':
            self.send_error(403)
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= LIMIT:
                raise ValueError()
            self.connection.settimeout(30)
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError()
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                items = z.infolist()
                if len(items) != len(ALLOWED) or {x.filename for x in items} != ALLOWED:
                    raise ValueError()
                if sum(x.file_size for x in items) > LIMIT or any(x.file_size > 5 * 1024 * 1024 for x in items):
                    raise ValueError()
                files = {x.filename: z.read(x) for x in items}
            manifest = json.loads(files['manifest.json'])
            records = manifest['files']
            if len(records) != 6 or {x['name'] for x in records} != ALLOWED - {'manifest.json'}:
                raise ValueError()
            for item in records:
                body = files[item['name']]
                if hashlib.sha256(body).hexdigest() != item['sha256'] or len(body) != item['size']:
                    raise ValueError()
            folder = ROOT / 'data' / 'evidencias' / ('ASTRA-UBUNTU_' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
            folder.mkdir(parents=True, exist_ok=False)
            for name, body in files.items():
                (folder / name).write_bytes(body)
            (folder / 'paquete_original.zip').write_bytes(raw)
            receipt = {'folder': str(folder), 'archive_sha256': hashlib.sha256(raw).hexdigest(), 'hashes_verified': True, 'external_services_used': False}
            (folder / 'recepcion.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
            (ROOT / 'data' / 'ultima_captura_local.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
        except Exception:
            self.send_error(400, 'Paquete rechazado; revisar formato y hashes')
            return
        message = 'Evidencias recibidas en Windows. SHA-256 verificados. Sin envio a IBM.'
        body = message.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        threading.Thread(target=self.server.shutdown, daemon=True).start()

if __name__ == '__main__':
    with HTTPServer(('192.168.172.1', 8765), Handler) as server:
        timer = threading.Timer(3600, server.shutdown)
        timer.daemon = True
        timer.start()
        server.serve_forever()
        timer.cancel()
