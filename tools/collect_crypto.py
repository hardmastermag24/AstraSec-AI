"""Read-only crypto capabilities collector for the two AstraSec Linux guests."""
from pathlib import Path
import argparse, datetime, hashlib, io, json, re, subprocess, sys, tempfile, urllib.request, zipfile

COMMANDS = {
 'openssl_version.txt':['openssl','version','-a'],
 'openssl_providers.txt':['openssl','list','-providers','-verbose'],
 'openssl_kem.txt':['openssl','list','-kem-algorithms'],
 'openssl_signatures.txt':['openssl','list','-signature-algorithms'],
 'openssl_ciphers.txt':['openssl','ciphers','-v','ALL:eNULL'],
 'paquetes_cripto.txt':[sys.executable,str(Path(__file__).resolve()),'--installed-packages'],
 'ssh_kex.txt':['ssh','-Q','kex'],
 'ssh_keys.txt':['ssh','-Q','key'],
 'ssh_ciphers.txt':['ssh','-Q','cipher'],
 'ssh_macs.txt':['ssh','-Q','mac'],
 'gnupg_version.txt':['gpg','--version'],
 'python_ssl.txt':[sys.executable,'-c','import ssl; print(ssl.OPENSSL_VERSION); print("HAS_TLSv1_3:", ssl.HAS_TLSv1_3)'],
}
ALLOWED=set(COMMANDS)|{'manifest.json'}
MAX_OUTPUT=1024*1024


def capture_command(args):
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            result=subprocess.run(args,stdout=out,stderr=err,timeout=20,stdin=subprocess.DEVNULL,env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C','HOME':str(Path.home())})
            status=result.returncode
        except subprocess.TimeoutExpired:status=-2
        except OSError:status=-1
        out.seek(0);body=out.read(MAX_OUTPUT+1)
        err.seek(0);diagnostic=err.read(4096)
    truncated=len(body)>MAX_OUTPUT
    body=body[:MAX_OUTPUT]
    if diagnostic:body+=b'\n--- diagnostics (not evidence of capability) ---\n'+diagnostic
    if status<0:body+=f'\nCapture unavailable; status={status}\n'.encode()
    return body,status,truncated


def installed_package_rows(text):
    """Filter a successful complete dpkg inventory; not a search for absent packages."""
    pattern=r'^(openssl|libssl[^\t]*|gnupg|liboqs[^\t]*|openssh-client|openssh-server)\t'
    return [line for line in text.splitlines() if re.match(pattern,line) and line.endswith('\tinstalled')]


def installed_packages():
    body,status,truncated=capture_command(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Status}\n'])
    if status!=0 or truncated:
        sys.stdout.buffer.write(body)
        return 1
    rows=installed_package_rows(body.decode('utf-8',errors='replace'))
    sys.stdout.write('\n'.join(rows)+'\n')
    return 0


def collect(vm,base=None):
    if vm not in ('ASTRA-UBUNTU','ASTRA-KALI'):raise ValueError('VM no admitida')
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    folder=(base or Path.home()/'evidencias-astrasec')/('cripto_'+stamp)
    folder.mkdir(parents=True,exist_ok=False,mode=0o700)
    manifest={'schema_version':1,'kind':'crypto_capabilities_v1','vm':vm,'capture_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limitations':['Capabilities and installed packages only; no proof of configured or negotiated use.','Failed or unsupported commands do not demonstrate absence of PQC.','No private keys, personal keyrings, network scans, installation or configuration changes.'],'files':[]}
    for name,args in COMMANDS.items():
        body,status,truncated=capture_command(args)
        target=folder/name;target.write_bytes(body);target.chmod(0o600)
        manifest['files'].append({'name':name,'command':args,'exit_code':status,'truncated':truncated,'size':len(body),'sha256':hashlib.sha256(body).hexdigest()})
    target=folder/'manifest.json';target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');target.chmod(0o600)
    return folder


def transfer(folder):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        for name in sorted(ALLOWED):z.write(folder/name,name)
    payload=stream.getvalue()
    if len(payload)>20*1024*1024:raise ValueError('Paquete demasiado grande')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect)
    request=urllib.request.Request('http://192.168.172.1:8766/upload',data=payload,headers={'Content-Type':'application/zip'})
    with opener.open(request,timeout=60) as reply:print(reply.read(4096).decode('utf-8'))


def main():
    if sys.argv[1:]==['--installed-packages']:
        raise SystemExit(installed_packages())
    parser=argparse.ArgumentParser(description='Inventario de capacidades criptográficas local, sin sudo ni instalaciones.')
    parser.add_argument('--vm',required=True,choices=['ASTRA-UBUNTU','ASTRA-KALI'])
    args=parser.parse_args()
    folder=collect(args.vm)
    print('Captura guardada:',folder)
    print('Revisa los 12 TXT y manifest.json. Son capacidades, no evidencia de uso efectivo.')
    print('Destino opcional: anfitrión 192.168.172.1:8766 por HTTP Host-only, sin IBM. Enter conserva todo solo en la VM.')
    if input('Escribe ENVIAR para transferir después de revisar: ').strip()=='ENVIAR':
        try:transfer(folder)
        except Exception as exc:print('Transferencia no completada:',type(exc).__name__,'Los originales siguen en la VM.')

if __name__=='__main__':main()
