import hashlib,io,json, tempfile,zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from tools import collect_crypto as collector, receive_crypto as receiver


def package(vm='ASTRA-UBUNTU',tamper=False,extra=None):
    content={name:b'capability sample\n' for name in receiver.ALLOWED-{'manifest.json'}}
    records=[{'name':n,'size':len(b),'sha256':hashlib.sha256(b).hexdigest()} for n,b in content.items()]
    if tamper:records[0]['sha256']='0'*64
    content['manifest.json']=json.dumps({'schema_version':1,'kind':'crypto_capabilities_v1','vm':vm,'files':records}).encode()
    if extra:content[extra]=b'bad'
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for n,b in content.items():z.writestr(n,b)
    return out.getvalue()


def call(raw,ip):
    statuses=[]
    handler=SimpleNamespace(client_address=(ip,1234),path='/upload',headers={'Content-Length':str(len(raw))},connection=SimpleNamespace(settimeout=lambda x:None),rfile=io.BytesIO(raw),wfile=io.BytesIO(),server=SimpleNamespace(shutdown=lambda:None),send_error=lambda c,*a:statuses.append(c),send_response=lambda c:statuses.append(c),send_header=lambda *a:None,end_headers=lambda:None)
    receiver.Handler.do_POST(handler)
    return statuses

@pytest.mark.parametrize('vm,ip',[('ASTRA-UBUNTU','192.168.172.10'),('ASTRA-KALI','192.168.172.20')])
def test_crypto_receive_both_vms_preserves_original(vm,ip):
    with tempfile.TemporaryDirectory() as tmp,patch.object(receiver,'ROOT',Path(tmp)):
        raw=package(vm)
        assert call(raw,ip)==[200]
        receipt=json.loads((Path(tmp)/'data/ultima_captura_cripto.json').read_text())
        assert receipt['hashes_verified']
        folder=Path(receipt['folder'])
        assert len(list(folder.glob('*.txt')))==12
        assert (folder/'paquete_original.zip').read_bytes()==raw
        assert not (Path(tmp)/'data/ultima_captura_local.json').exists()

@pytest.mark.parametrize('vm,ip,tamper,extra,status',[
    ('ASTRA-KALI','192.168.172.10',False,None,400),
    ('ASTRA-UBUNTU','192.168.172.10',True,None,400),
    ('ASTRA-UBUNTU','192.168.172.10',False,'../escape.txt',400),
    ('ASTRA-UBUNTU','192.168.172.99',False,None,403)])
def test_crypto_rejects_tamper_wrong_vm_and_paths(vm,ip,tamper,extra,status):
    with tempfile.TemporaryDirectory() as tmp,patch.object(receiver,'ROOT',Path(tmp)):
        assert call(package(vm,tamper,extra),ip)==[status]
        assert not (Path(tmp)/'data').exists()


def test_collect_manifest_records_failed_commands_without_network():
    with tempfile.TemporaryDirectory() as tmp,patch.object(collector,'capture_command',return_value=(b'unsupported option',1,False)):
        folder=collector.collect('ASTRA-UBUNTU',Path(tmp))
        manifest=json.loads((folder/'manifest.json').read_text())
        assert len(manifest['files'])==12
        assert all(x['exit_code']==1 for x in manifest['files'])
        assert set(x['name'] for x in manifest['files'])==receiver.ALLOWED-{'manifest.json'}
        assert manifest['kind']=='crypto_capabilities_v1'


def test_commands_never_read_keys_or_scan_network():
    for args in collector.COMMANDS.values():
        assert args[0] not in {'sudo','sh','bash','curl','wget','nmap'}
        assert not any('ssh_host_' in arg or '--list-keys' in arg or 'PRIVATE KEY' in arg for arg in args)
    with pytest.raises(ValueError):collector.collect('untrusted-vm')
