from pathlib import Path
import json
import streamlit as st
from vulnerabilities import analyze_report,report_pdf,catalog,DB,safe_display_cell

EXAMPLES=Path(__file__).parent/'examples'
def set_review(data,name,demo=False):
    st.session_state.pop('vuln_result',None)
    st.session_state.pop('vuln_pdf',None)
    st.session_state.vuln_result=analyze_report(data,name,demo=demo)

st.title('Revisa versiones y reportes de vulnerabilidades')
st.write('Carga un inventario o un reporte Trivy. Lo contrastamos con tres avisos oficiales y dejamos claro qué debe confirmar el responsable.')
st.caption('1 Elige la evidencia → 2 Revisa coincidencias y límites → 3 Descarga el informe')
mode=st.segmented_control('Cómo empezar',['Probar ejemplo','Cargar reporte','Escribir componente'],default='Probar ejemplo',key='vuln_mode')
if mode=='Probar ejemplo':
    options={'Inventario con 3 coincidencias':'01_inventario_con_coincidencias.json','Primeras correcciones históricas · 0 coincidencias':'02_inventario_sin_coincidencias.json','CSV editable · 3 coincidencias':'03_inventario_editable.csv','Reporte Trivy · 2 coincidencias y 2 por contrastar':'04_reporte_trivy_ejemplo.json'}
    choice=st.selectbox('Ejemplo ficticio',list(options),key='vuln_example')
    name=options.get(choice)
    if name and st.button('Revisar ejemplo de vulnerabilidades',type='primary'):
        set_review((EXAMPLES/name).read_bytes(),name,demo=True)
    st.download_button('Descargar todos los ejemplos ZIP',(EXAMPLES/'AstraSec_Ejemplos_Vulnerabilidades.zip').read_bytes(),file_name='AstraSec_Ejemplos_Vulnerabilidades.zip',mime='application/zip')
elif mode=='Cargar reporte':
    st.info('JSON de Trivy SchemaVersion 2, inventario AstraSec JSON o CSV con ecosystem,package,version,asset. Máximo 5 MB y 1000 registros. La revisión se procesa en el servidor y queda en tu sesión; no se guarda en la base de referencia ni se envía a IBM. Usa alias y elimina secretos. Para reportes confidenciales, utiliza un entorno privado aprobado.')
    upload=st.file_uploader('Reporte JSON o CSV',type=['json','csv'],key=f"vuln_upload_{st.session_state.get('vuln_nonce',0)}")
    consent=st.checkbox('Tengo autorización para procesar este reporte en el servidor de la aplicación.',key='vuln_consent')
    synthetic=st.checkbox('Este archivo es un ejemplo ficticio.',key='vuln_synthetic')
    if st.button('Revisar reporte cargado',type='primary',disabled=upload is None or not consent):
        try:set_review(upload.getvalue(),upload.name,demo=synthetic)
        except ValueError as error:st.error(str(error))
    st.download_button('Descargar plantilla CSV',(EXAMPLES/'05_plantilla_inventario.csv').read_bytes(),file_name='AstraSec_plantilla_inventario.csv',mime='text/csv')
else:
    choices={'Log4j Core · Maven':('Maven','org.apache.logging.log4j:log4j-core','2.14.1'),'OpenSSL · versión upstream':('upstream','openssl','3.0.5'),'Django · PyPI':('PyPI','django','4.2.4')}
    component=st.selectbox('Componente',list(choices),key='vuln_component')
    eco,package,default=choices.get(component,next(iter(choices.values())))
    with st.form('vuln_manual'):
        version=st.text_input('Versión declarada',value=default,max_chars=100,key='vuln_version_'+eco)
        alias=st.text_input('Alias del activo',value='MI-EJEMPLO-01',max_chars=100)
        fictional=st.checkbox('Estoy probando un ejemplo ficticio.',value=True)
        if st.form_submit_button('Revisar este componente',type='primary'):
            data=json.dumps({'schema':'astrasec-inventory-v1','synthetic':fictional,'packages':[{'ecosystem':eco,'package':package,'version':version,'asset':alias}]},ensure_ascii=False).encode()
            try:set_review(data,'inventario.json',demo=fictional)
            except ValueError as error:st.error(str(error))

result=st.session_state.get('vuln_result')
if result:
    st.subheader('Última revisión completada')
    if result['demo'] or result['synthetic_declared']:st.info('Ejemplo ficticio con identificadores y reglas de vulnerabilidades reales.')
    st.metric('Posibles afectaciones por versión',result['possible_findings'])
    st.write(f"{result['components_or_claims']} componentes o hallazgos declarados · {result['format']}")
    st.warning(result['limit'])
    if result['rows']:
        view=[{'Activo':r['asset'],'Componente':r['package'],'Versión':r['version'],'CVE':r['cve'],'Prioridad del aviso':r['severity'],'Resultado':r['status']} for r in result['rows']]
        view=[{k:safe_display_cell(v) for k,v in row.items()} for row in view]
        st.dataframe(view,hide_index=True,alt='Coincidencias de versión y hallazgos que requieren contrastar con el proveedor')
        selected=st.selectbox('Revisar detalle',range(len(result['rows'])),format_func=lambda i:f"{result['rows'][i]['asset']} · {result['rows'][i]['cve']}",key='vuln_detail_'+result['input_sha256'])
        if isinstance(selected,int) and 0<=selected<len(result['rows']):
            row=result['rows'][selected]
            with st.container(border=True):
                st.write('**Qué falta confirmar:** '+row['conditions'])
                st.write('**Siguiente paso:** '+row['next_step'])
                st.caption('Fuente dentro del archivo: '+row['source'])
                if row['vendor_source']:st.link_button('Consultar aviso oficial',row['vendor_source'])
    else:st.info('El reporte no contiene hallazgos de vulnerabilidades. Esto no permite evaluar la cobertura del escaneo ni declarar seguro el activo.')
    # Generate only on demand, after the user has seen scope and provenance.
    if st.button('Preparar informe de vulnerabilidades',type='primary'):
        st.session_state.vuln_pdf={'input_sha256':result['input_sha256'],'bytes':report_pdf(result)}
    if st.session_state.get('vuln_pdf',{}).get('input_sha256')==result['input_sha256']:
        st.download_button('Descargar informe de vulnerabilidades PDF',st.session_state.vuln_pdf['bytes'],file_name='AstraSec_vulnerabilidades.pdf',mime='application/pdf')
    st.download_button('Descargar revisión de vulnerabilidades JSON',json.dumps(result,ensure_ascii=False,indent=2),file_name='AstraSec_vulnerabilidades.json',mime='application/json')
    if st.button('Borrar reporte de esta sesión'):
        st.session_state.pop('vuln_result',None);st.session_state.pop('vuln_pdf',None);st.session_state.vuln_nonce=st.session_state.get('vuln_nonce',0)+1;st.rerun()

with st.expander('Ver la base de referencia y su cobertura'):
    meta,rows=catalog()
    st.write(meta['scope']);st.caption('Versión '+meta['version']+' · Fuentes revisadas '+meta['verified_on'])
    st.dataframe([{'CVE':r['cve'],'Ecosistema':r['ecosystem'],'Componente':r['package'],'Prioridad del fabricante':r['severity'],'Aviso oficial':r['source']} for r in rows],hide_index=True,alt='Tres vulnerabilidades reales documentadas por sus fabricantes')
    st.download_button('Descargar base SQLite de referencia',DB.read_bytes(),file_name='AstraSec_catalogo_referencia.sqlite3',mime='application/vnd.sqlite3')
    st.caption('Los reportes de los visitantes no se escriben en esta base. Una versión corregida para un CVE histórico puede seguir sin soporte o tener otras vulnerabilidades.')
