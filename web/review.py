"""Session-only capture review. No credentials, network, shell or shared database."""
import hashlib
import io
import json
import re
import zipfile
from datetime import datetime, timezone
from html import escape

LIMIT = 5 * 1024 * 1024
PROFILES = {
    'Ubuntu': ('ASTRA-UBUNTU', 'crypto_capabilities_v1'),
    'Kali Linux': ('ASTRA-KALI', 'crypto_capabilities_v1'),
    'REMnux': ('ASTRA-REMNUX', 'crypto_capabilities_v1'),
    'Windows': ('ASTRA-WINDOWS-ENDPOINT', 'windows_crypto_capabilities_v1'),
    'pfSense': ('ASTRA-PFSENSE', 'pfsense_crypto_capabilities_v1'),
}
LINUX = {'openssl_version.txt','openssl_providers.txt','openssl_kem.txt','openssl_signatures.txt','openssl_ciphers.txt','paquetes_cripto.txt','ssh_kex.txt','ssh_keys.txt','ssh_ciphers.txt','ssh_macs.txt','gnupg_version.txt','python_ssl.txt'}
WINDOWS = {'windows_version.txt','windows_tls_suites.txt','windows_ssh_kex.txt','windows_ssh_keys.txt','windows_ssh_ciphers.txt','windows_ssh_macs.txt'}
PFSENSE = {'pfsense_version.txt','pfsense_openssl_version.txt','pfsense_openssl_ciphers.txt','pfsense_openssl_kem.txt','pfsense_openssl_signatures.txt','pfsense_ssh_kex.txt','pfsense_ssh_keys.txt','pfsense_ssh_ciphers.txt','pfsense_ssh_macs.txt'}
PATTERNS = [(r'\bRSA\b','RSA'),(r'\bECDSA\b','ECDSA'),(r'\bED25519\b','Ed25519'),(r'\bX25519\b|\bcurve25519','X25519'),(r'\bML[-_]?KEM(?:[-_]?\d+)?\b','ML-KEM'),(r'\bML[-_]?DSA(?:[-_]?\d+)?\b','ML-DSA'),(r'\bSLH[-_]?DSA\b','SLH-DSA')]

def names_for(kind):
    return {'crypto_capabilities_v1': LINUX,'windows_crypto_capabilities_v1':WINDOWS,'pfsense_crypto_capabilities_v1':PFSENSE}[kind]

def demo_zip(profile):
    vm,kind=PROFILES[profile]
    bodies={name: b'Example capability output\n' for name in sorted(names_for(kind))}
    special=next(n for n in bodies if 'kex' in n)
    bodies[special]=b'curve25519-sha256\nRSA\nML-KEM-768\n'
    manifest={'schema_version':1,'kind':kind,'vm':vm,'capture_utc':'2026-11-28T00:00:00Z','synthetic':True,'files':[{'name':n,'size':len(b),'sha256':hashlib.sha256(b).hexdigest(),'exit_code':0,'truncated':False} for n,b in bodies.items()]}
    target=io.BytesIO()
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.json',json.dumps(manifest));
        for n,b in bodies.items():z.writestr(n,b)
    return target.getvalue()

def analyze(data,profile,demo=False):
    if profile not in PROFILES or len(data)>LIMIT:raise ValueError('Selecciona un equipo válido y un ZIP de hasta 5 MB.')
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            items=z.infolist();names=[x.filename for x in items]
            if len(items)>14 or len(set(names))!=len(names) or sum(x.file_size for x in items)>LIMIT:raise ValueError('Paquete duplicado o demasiado grande al descomprimir.')
            if any('/' in n or '\\' in n or n in ('.','..') for n in names):raise ValueError('El ZIP debe contener archivos directamente, sin carpetas.')
            if any(x.flag_bits&1 or x.is_dir() or (x.external_attr>>16)&0o170000==0o120000 for x in items):raise ValueError('No se admiten archivos cifrados, carpetas ni enlaces.')
            if 'manifest.json' not in names or z.getinfo('manifest.json').file_size>100000:raise ValueError('Falta un manifest.json válido.')
            m=json.loads(z.read('manifest.json'))
            vm,kind=PROFILES[profile];expected=names_for(kind)
            if not isinstance(m,dict) or m.get('schema_version')!=1 or m.get('vm')!=vm or m.get('kind')!=kind:raise ValueError('La captura no corresponde al equipo seleccionado o al formato AstraSec.')
            records=m.get('files')
            if not isinstance(records,list) or any(not isinstance(r,dict) for r in records) or len(records)!=len(expected) or {r.get('name') for r in records}!=expected or set(names)!=expected|{'manifest.json'}:raise ValueError('La lista de archivos no coincide con el perfil de captura.')
            quality=[];findings=[]
            for r in records:
                b=z.read(r['name'])
                if len(b)!=r.get('size') or hashlib.sha256(b).hexdigest()!=r.get('sha256'):raise ValueError('La integridad del paquete no coincide con su manifiesto.')
                usable=type(r.get('exit_code')) is int and r['exit_code']==0 and r.get('truncated') is False
                quality.append({'Archivo':r['name'],'Estado':'Utilizable' if usable else 'Revisar recolección'})
                if not usable:continue
                for i,line in enumerate(b.decode('utf-8',errors='replace').splitlines(),1):
                    algorithms=[label for pattern,label in PATTERNS if re.search(pattern,line.replace('_','-'),re.I)]
                    if algorithms and len(findings)<1000:findings.append({'Fuente':f"{r['name']}:{i}",'Capacidades':', '.join(algorithms)})
            return {'equipo':profile,'demo':bool(demo),'synthetic_declared':m.get('synthetic') is True,'fecha_revision':datetime.now(timezone.utc).isoformat(),'integridad':True,'manifest_sha256':hashlib.sha256(z.read('manifest.json')).hexdigest(),'calidad':quality,'observaciones':findings,'siguiente_paso':'Confirmar con el responsable qué servicios usan estas capacidades; documentar dependencias y preparar una prueba aislada.','limite':'Capacidad enumerada no demuestra uso activo, vulnerabilidad ni seguridad poscuántica. Los hashes prueban consistencia con el manifiesto, no autenticidad.'}
    except (zipfile.BadZipFile,KeyError,TypeError,UnicodeError,json.JSONDecodeError,RuntimeError,NotImplementedError,OverflowError) as e:
        raise ValueError('No se pudo leer la captura. Utiliza un ZIP AstraSec compatible y sin cifrar.') from e

def pdf_report(result,owner='',decision='Pendiente'):
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.pagesizes import A4
    stream=io.BytesIO();styles=getSampleStyleSheet();story=[]
    lines=[('Title','AstraSec AI'),('Heading2','Informe de revisión criptográfica'),('BodyText','Ejemplo ficticio de demostración.' if result['demo'] else 'Revisión de una captura cargada por el operador.'),('BodyText',f"Equipo: {result['equipo']}"),('BodyText',f"Fecha UTC: {result['fecha_revision']}"),('BodyText',f"Archivos utilizables: {sum(q['Estado']=='Utilizable' for q in result['calidad'])}/{len(result['calidad'])}"),('BodyText',f"Observaciones de capacidades: {len(result['observaciones'])}"),('Heading2','Próximo paso'),('BodyText',result['siguiente_paso']),('BodyText',f'Responsable declarado: {owner or "Por asignar"}'),('BodyText',f'Decisión declarada: {decision}'),('Heading2','Fuentes')]
    lines += [('BodyText',f"{f['Fuente']} - {f['Capacidades']}") for f in result['observaciones']]
    lines += [('Heading2','Límites'),('BodyText',result['limite']),('BodyText','Análisis determinista. Esta revisión no realiza consultas a IBM ni ejecuta comandos. No constituye una firma o aprobación certificada.'),('BodyText','SHA-256 del manifiesto: '+result['manifest_sha256'])]
    for sty,text in lines:story.append(Paragraph(escape(text),styles[sty]));story.append(Spacer(1,7))
    SimpleDocTemplate(stream,pagesize=A4,title='AstraSec AI - Informe').build(story)
    return stream.getvalue()
