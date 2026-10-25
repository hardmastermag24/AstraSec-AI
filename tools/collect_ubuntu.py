"""Capture a small Ubuntu baseline and transfer it only to the Windows host."""
from pathlib import Path
import datetime
import hashlib
import io
import json
import subprocess
import urllib.request
import zipfile

commands = {
    'sistema.txt': ['hostnamectl'],
    'disco_raiz.txt': ['findmnt', '-no', 'SOURCE,FSTYPE', '/'],
    'red_direcciones.txt': ['ip', '-br', 'address'],
    'red_rutas.txt': ['ip', 'route'],
    'hora.txt': ['timedatectl'],
    'eventos_arranque.txt': ['journalctl', '-b', '-n', '1000', '--no-pager', '-o', 'short-iso'],
}
folder = Path.home() / 'evidencias-astrasec' / datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
folder.mkdir(parents=True, exist_ok=False, mode=0o700)
manifest = {'schema_version': 1, 'vm': 'ASTRA-UBUNTU', 'capture_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'kind': 'real_lab_baseline', 'scope': 'system identity, network and last 1000 events of current boot', 'files': []}
for name, args in commands.items():
    try:
        result = subprocess.run(args, capture_output=True, timeout=30)
        content = result.stdout[:4 * 1024 * 1024]
        error = result.stderr[:4096]
        if error:
            content += b'\n--- command diagnostics ---\n' + error
        status = result.returncode
    except (OSError, subprocess.TimeoutExpired) as exc:
        content = ('Capture unavailable: ' + type(exc).__name__).encode()
        status = -1
    (folder / name).write_bytes(content)
    manifest['files'].append({'name': name, 'command': args, 'exit_code': status, 'size': len(content), 'sha256': hashlib.sha256(content).hexdigest()})
(folder / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print('Archivos guardados en:', folder)
print('Revisa los TXT antes de transferirlos. Destino: Windows anfitrion 192.168.172.1, sin IBM ni otros servicios.')
if input('Escribe ENVIAR para copiar este paquete al anfitrion; Enter cancela: ').strip() != 'ENVIAR':
    raise SystemExit('Transferencia cancelada. Los archivos quedan en Ubuntu.')
archive = io.BytesIO()
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as bundle:
    for name in [*commands, 'manifest.json']:
        bundle.write(folder / name, name)
payload = archive.getvalue()
if len(payload) > 20 * 1024 * 1024:
    raise SystemExit('Paquete demasiado grande; no transferido.')
request = urllib.request.Request('http://192.168.172.1:8765/upload', data=payload, headers={'Content-Type': 'application/zip'}, method='POST')
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

try:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
    with opener.open(request, timeout=60) as reply:
        print(reply.read(4096).decode('utf-8'))
except Exception as exc:
    print('No se completo la transferencia:', type(exc).__name__)
    print('Los originales siguen en', folder)
