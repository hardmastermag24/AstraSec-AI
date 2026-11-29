"""Bounded report import and upstream version matching, without network scanning."""
from pathlib import Path
from datetime import datetime,timezone
from html import escape
import io,json,csv,sqlite3,re,hashlib
from packaging.version import Version,InvalidVersion

DATA=Path(__file__).parent/'data';DB=DATA/'vulnerability_catalog.sqlite3'
LIMIT=5*1024*1024;MAX_RECORDS=1000

def safe_display_cell(value):
    # Streamlit's table toolbar can export CSV; preserve literal spreadsheet text.
    return "'"+value if isinstance(value,str) and value.lstrip().startswith(('=','+','-','@')) else value

def catalog():
    with sqlite3.connect(DB.resolve().as_uri()+'?mode=ro',uri=True) as db:
        db.row_factory=sqlite3.Row
        meta=dict(db.execute('SELECT key,value FROM metadata'))
        rows=[dict(r) for r in db.execute('SELECT * FROM advisories ORDER BY cve')]
    for row in rows:row['ranges']=json.loads(row.pop('ranges_json'))
    return meta,rows

def text(value,field,limit=200,optional=False):
    if optional and value is None:return ''
    if not isinstance(value,str) or (not optional and not value.strip()) or len(value)>limit or any(ord(c)<32 for c in value):
        raise ValueError(f'Campo {field} inválido o demasiado largo.')
    return value.strip()

def parse(data,filename):
    if not isinstance(data,bytes) or not data or len(data)>LIMIT:raise ValueError('Carga un JSON o CSV de hasta 5 MB.')
    try:
        raw=data.decode('utf-8-sig');records=[]
        if filename.lower().endswith('.csv'):
            reader=csv.DictReader(io.StringIO(raw))
            if reader.fieldnames!=['ecosystem','package','version','asset']:raise ValueError('El CSV debe usar: ecosystem,package,version,asset.')
            for i,row in enumerate(reader,1):
                if i>MAX_RECORDS:raise ValueError('Máximo 1000 componentes por informe.')
                records.append({**row,'source':f'CSV fila {i+1}','claimed_cve':None})
            kind='Inventario CSV';synthetic=False
        else:
            root=json.loads(raw)
            if not isinstance(root,dict):raise ValueError('El JSON debe ser un objeto de inventario o reporte Trivy.')
            synthetic=root.get('synthetic') is True
            if root.get('schema')=='astrasec-inventory-v1':
                packages=root.get('packages')
                if not isinstance(packages,list) or len(packages)>MAX_RECORDS:raise ValueError('El inventario debe tener hasta 1000 componentes.')
                for i,row in enumerate(packages):
                    if not isinstance(row,dict):raise ValueError('Componente de inventario inválido.')
                    records.append({**row,'source':f'packages[{i}]','claimed_cve':None})
                kind='Inventario AstraSec'
            elif root.get('SchemaVersion')==2 and isinstance(root.get('Results'),list):
                if len(root['Results'])>MAX_RECORDS:raise ValueError('Demasiados grupos de resultados.')
                for i,group in enumerate(root['Results']):
                    if not isinstance(group,dict):raise ValueError('Grupo Trivy inválido.')
                    findings=group.get('Vulnerabilities') or []
                    if not isinstance(findings,list):raise ValueError('Lista Trivy inválida.')
                    for j,row in enumerate(findings):
                        if not isinstance(row,dict):raise ValueError('Hallazgo Trivy inválido.')
                        eco={'jar':'Maven','python-pkg':'PyPI'}.get(group.get('Type'),'Sin determinar') if group.get('Class')=='lang-pkgs' else 'Distribución SO'
                        records.append({'ecosystem':eco,'package':row.get('PkgName'),'version':row.get('InstalledVersion'),'asset':group.get('Target','sin-alias'),'claimed_cve':row.get('VulnerabilityID'),'source':f'Results[{i}].Vulnerabilities[{j}]'})
                        if len(records)>MAX_RECORDS:raise ValueError('Máximo 1000 hallazgos por informe.')
                kind='Trivy JSON'
            else:raise ValueError('Formato no compatible. Usa inventario AstraSec, CSV de la plantilla o Trivy JSON SchemaVersion 2.')
        if not records and kind!='Trivy JSON':raise ValueError('El inventario está vacío.')
        clean=[]
        for r in records:
            c={k:text(r.get(k),k) for k in ['ecosystem','package','version','asset']}
            c['source']=r['source'];claim=r.get('claimed_cve')
            if claim is not None and (not isinstance(claim,str) or not re.fullmatch(r'CVE-\d{4}-\d{4,12}',claim)):raise ValueError('El reporte contiene un identificador CVE no compatible.')
            c['claimed_cve']=claim;clean.append(c)
        return clean,kind,synthetic
    except (UnicodeError,json.JSONDecodeError,RecursionError,csv.Error):
        raise ValueError('No se pudo leer el archivo como JSON o CSV compatible.') from None

def analyze_report(data,filename,demo=False):
    records,kind,declared_synthetic=parse(data,filename);meta,advisories=catalog();out=[]
    rank={'Crítica':0,'Alta':1,'Moderada':2,'Sin contrastar':3}
    for row in records:
        eco={'pypi':'PyPI','maven':'Maven','upstream':'upstream'}.get(row['ecosystem'].lower(),row['ecosystem'])
        package=row['package'].lower() if eco=='PyPI' else row['package']
        choices=[a for a in advisories if a['ecosystem']==eco and a['package']==package and (row['claimed_cve'] is None or row['claimed_cve']==a['cve'])]
        hit=False
        for a in choices:
            # Distribution suffixes, epochs and custom builds require vendor semantics.
            supported=bool(re.fullmatch(r'\d+(?:\.\d+)*(?:(?:a|b|rc|beta)\d+)?',row['version']))
            try:v=Version(row['version']) if supported else None
            except InvalidVersion:v=None
            matches=v is not None and any(Version(lo)<=v<Version(hi) for lo,hi in a['ranges'])
            if not matches and row['claimed_cve'] is None and v is not None:continue
            status='Posible afectación por versión' if matches else ('Versión requiere revisión del proveedor' if v is None else 'Discrepancia con el rango del catálogo')
            out.append({**row,'ecosystem':eco,'cve':a['cve'],'severity':a['severity'],'status':status,'candidate':matches,'vendor_source':a['source'],'conditions':a['conditions'],'next_step':a['action'],'first_fixed_versions':', '.join(hi for lo,hi in a['ranges'])});hit=True
        if not hit:
            out.append({**row,'ecosystem':eco,'cve':row['claimed_cve'] or 'No contrastado','severity':'Sin contrastar','status':'Declarada por el reporte; fuera de cobertura' if row['claimed_cve'] else 'Sin coincidencia en este catálogo acotado','candidate':False,'vendor_source':'','conditions':'No equivale a ausencia de vulnerabilidades. Revisar fabricante, versión, parches y cobertura del escáner.','next_step':'Contrastar con un catálogo actualizado y con el responsable técnico.','first_fixed_versions':''})
    out.sort(key=lambda r:(not r['candidate'],rank[r['severity']],r['cve']))
    return {'format':kind,'demo':bool(demo),'synthetic_declared':declared_synthetic,'reviewed_utc':datetime.now(timezone.utc).isoformat(),'catalog':meta,'catalog_sha256':hashlib.sha256(DB.read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(data).hexdigest(),'components_or_claims':len(records),'possible_findings':sum(r['candidate'] for r in out),'rows':out,'limit':'Cruce de versiones declaradas con tres avisos oficiales. No comprueba instalación, explotación ni configuración. No escanea equipos y no certifica ausencia de vulnerabilidades.'}

def report_pdf(result):
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,KeepTogether
    from reportlab.lib.styles import getSampleStyleSheet
    buf=io.BytesIO();styles=getSampleStyleSheet();story=[]
    def add(style,s):story.extend([Paragraph(escape(str(s)),styles[style]),Spacer(1,8)])
    add('Title','AstraSec AI');add('Heading2','Revisión de vulnerabilidades declaradas')
    add('BodyText','Ejemplo ficticio basado en avisos CVE reales.' if result['demo'] or result['synthetic_declared'] else 'Informe cargado por el operador. Procedencia no autenticada.')
    for label,key in [('Fecha UTC','reviewed_utc'),('Formato de entrada','format'),('Registros revisados','components_or_claims'),('Posibles afectaciones por versión','possible_findings')]:add('BodyText',f'{label}: {result[key]}')
    add('BodyText',result['limit'])
    for row in result['rows']:
        first=len(story)
        add('Heading3',f"{row['cve']} · {row['asset']} · {row['package']} {row['version']}")
        for label,key in [('Estado','status'),('Prioridad del aviso','severity'),('Fuente del archivo','source'),('Condiciones por confirmar','conditions'),('Siguiente paso','next_step'),('Aviso oficial','vendor_source'),('Primeras correcciones históricas','first_fixed_versions')]:
            if row[key]:add('BodyText',label+': '+row[key])
        group=story[first:];del story[first:];story.append(KeepTogether(group))
    add('BodyText','Catálogo: '+result['catalog']['version']);add('BodyText','SHA-256 catálogo: '+result['catalog_sha256']);add('BodyText','SHA-256 entrada: '+result['input_sha256'])
    def footer(canvas,doc):
        canvas.saveState();canvas.setFont('Helvetica',9);canvas.drawRightString(doc.pagesize[0]-72,36,f'AstraSec AI | Página {doc.page}');canvas.restoreState()
    SimpleDocTemplate(buf,title='AstraSec AI - revisión de vulnerabilidades').build(story,onFirstPage=footer,onLaterPages=footer)
    return buf.getvalue()
