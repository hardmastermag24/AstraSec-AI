"""Public, session-isolated edition. Intentionally imports no private lab modules."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import streamlit as st
from review import PROFILES,analyze,demo_zip,pdf_report

st.set_page_config(page_title='AstraSec AI',page_icon=':material/shield:',layout='centered')
for key,value in {'result':None,'step':1,'upload_nonce':0}.items():
    if key not in st.session_state:st.session_state[key]=value
with st.sidebar:
    st.title('AstraSec AI')
    section=st.radio('Abrir',['Revisar un equipo','IBM Quantum','Cómo funciona'],key='section')
    st.caption('Edición web · 1.0.0')
    st.link_button('Código del proyecto','https://github.com/hardmastermag24/AstraSec-AI')

if section=='IBM Quantum':
    st.title('IBM Quantum')
    st.write('Explora los resultados que ya obtuvimos en hardware cuántico y compáralos con un control independiente.')
    st.link_button('Abrir IBM Quantum','https://quantum.cloud.ibm.com/',type='primary',icon=':material/open_in_new:')
    st.caption('El portal se abre por separado y puede pedir tu cuenta IBM. Aquí no se envían trabajos nuevos.')
    q=json.loads((Path(__file__).parent/'quantum_summary.json').read_text(encoding='utf-8'))
    st.subheader('Resultados archivados')
    a,b=st.columns(2)
    a.metric('Bell · bits iguales',f"{q['bell_equal']}/{q['shots']}")
    b.metric('Control · bits iguales',f"{q['control_equal']}/{q['shots']}")
    st.write('En el par Bell los dos bits coincidieron con mayor frecuencia que en el control. Son mediciones archivadas de ibm_fez, no una simulación ejecutada al abrir esta página.')
    st.bar_chart([{'Salida':k,'Bell':q['bell_counts'][k],'Control':q['control_counts'][k]} for k in q['bell_counts']],x='Salida',y=['Bell','Control'],alt='Conteos de Bell y control de 1024 mediciones por par')
    st.caption('Estado archivado: '+q['status']+' · Fecha UTC: '+q['observed_utc'])
    st.info('Una medición en una sola base no certifica entrelazamiento ni seguridad poscuántica. Este experimento no demuestra que RSA se haya roto.')
    with st.expander('Procedencia y primera prueba'):
        st.write('Trabajo comparativo: '+q['comparison_job'])
        st.write('Primera prueba Bell: '+q['first_job']+' · 958 coincidencias de 1024 mediciones.')
        st.write('Resumen contrastado con los archivos y hashes locales del proyecto el 28 de noviembre de 2026. Se omiten identificadores de la cuenta y enlaces privados.')
    st.download_button('Descargar resultados JSON',json.dumps(q,ensure_ascii=False,indent=2),file_name='AstraSec_resultados_quantum.json',mime='application/json')
elif section=='Cómo funciona':
    st.title('De la evidencia al siguiente paso')
    for title,text in [('1 · Elige','Prueba un ejemplo ficticio o carga una captura AstraSec de un equipo autorizado.'),('2 · Revisa','Comprobamos los archivos contra su manifiesto y mostramos capacidades con su fuente.'),('3 · Decide y descarga','Registra el responsable y la decisión. Descarga el informe para dar seguimiento.')]:
        with st.container(border=True):st.subheader(title);st.write(text)
    st.subheader('Tus datos')
    st.write('Una captura que cargues se transmite al servidor de alojamiento para procesarse en la sesión. La aplicación no la guarda en una base compartida ni la envía a IBM. Para información confidencial, utiliza la edición local o un despliegue privado aprobado. La infraestructura del proveedor tiene sus propias políticas de operación y registro.')
    st.write('El botón Borrar revisión limpia los datos de esta sesión. Conserva el informe descargado si quieres retomar el trabajo después.')
    st.subheader('Qué hace la IA')
    st.write('La edición web realiza comprobaciones deterministas. El planificador IBM y los expedientes privados siguen en la edición de laboratorio; no se simula una nueva respuesta de IA en esta web.')
else:
    st.title('Revisa tu evidencia criptográfica')
    st.write('Elige un equipo, revisa qué encontramos y descarga un informe con el siguiente paso.')
    st.caption('1 Elegir  →  2 Revisar  →  3 Descargar')
    result=st.session_state.result
    if result is None:
        with st.container(border=True):
            st.subheader('1 · Elige cómo empezar')
            profile=st.selectbox('Equipo',list(PROFILES),key='profile')
            mode=st.segmented_control('Fuente',['Probar ejemplo','Cargar captura'],default='Probar ejemplo',key='source')
            if mode=='Cargar captura':
                st.info('Carga solo un ZIP AstraSec autorizado y sin secretos. Se enviará al servidor de alojamiento para revisarlo; no se guarda en una base compartida ni se envía a IBM.')
                upload=st.file_uploader('Captura ZIP · máximo 5 MB',type=['zip'],key=f'upload_{st.session_state.upload_nonce}')
                consent=st.checkbox('Tengo autorización para procesar esta captura en el servidor de alojamiento.')
                if st.button('Revisar captura',type='primary',disabled=upload is None or not consent):
                    try:st.session_state.result=analyze(upload.getvalue(),profile);st.rerun()
                    except ValueError as e:st.error(str(e))
            else:
                st.write('Un ejemplo ficticio permite recorrer la aplicación sin cargar archivos.')
                if st.button('Ver resultado del ejemplo',type='primary',icon=':material/arrow_forward:'):
                    st.session_state.result=analyze(demo_zip(profile),profile,demo=True);st.rerun()
                st.download_button('Descargar captura de ejemplo',demo_zip(profile),file_name='AstraSec_ejemplo.zip',mime='application/zip')
    else:
        st.subheader('2 · Este es el resultado')
        if result['demo']:st.info('Ejemplo ficticio · no corresponde a un equipo real.')
        st.success('Los archivos coinciden con su manifiesto.')
        a,b,c=st.columns(3)
        a.metric('Equipo',result['equipo']);b.metric('Archivos utilizables',f"{sum(q['Estado']=='Utilizable' for q in result['calidad'])}/{len(result['calidad'])}");c.metric('Observaciones',len(result['observaciones']))
        st.write(result['siguiente_paso'])
        st.caption(result['limite'])
        with st.expander('Ver capacidades y fuentes',expanded=True):
            if result['observaciones']:st.dataframe(result['observaciones'],hide_index=True,alt='Capacidades enumeradas y archivo y línea de origen')
            else:st.info('No se identificaron capacidades en las salidas utilizables. Esto no demuestra ausencia en el equipo.')
        with st.expander('Ver calidad de los archivos'):st.dataframe(result['calidad'],hide_index=True,alt='Archivos utilizables y comprobaciones por revisar')
        st.subheader('3 · Deja un siguiente paso claro')
        with st.form('decision'):
            owner=st.text_input('Responsable o alias',max_chars=120)
            decision=st.selectbox('Decisión',['Pendiente','Solicitar más evidencia','Preparar prueba aislada','Revisado para seguimiento'])
            submitted=st.form_submit_button('Preparar informe',type='primary')
        if submitted:
            st.session_state.report_pdf=pdf_report(result,owner,decision)
            st.session_state.report_json=json.dumps({**result,'responsable':owner,'decision':decision},ensure_ascii=False,indent=2)
        if st.session_state.get('report_pdf'):
            with st.container(horizontal=True):
                st.download_button('Descargar informe PDF',st.session_state.report_pdf,file_name='AstraSec_informe.pdf',mime='application/pdf',type='primary')
                st.download_button('Descargar expediente JSON',st.session_state.report_json,file_name='AstraSec_revision.json',mime='application/json')
        if st.button('Borrar revisión y elegir otro equipo'):
            for k in ('result','report_pdf','report_json'):st.session_state.pop(k,None)
            st.session_state.upload_nonce+=1;st.rerun()
st.divider()
st.caption('AstraSec AI · Evidencia y decisiones de seguimiento. Sin ejecución de comandos ni certificación de seguridad.')
