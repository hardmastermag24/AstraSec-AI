"""Public, session-isolated edition. Intentionally imports no private lab modules."""
from pathlib import Path
import sys,json,time,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import streamlit as st
from review import PROFILES,analyze,demo_zip,pdf_report
from guided import ANSWERS,comprehension_receipt
from quantum_live import verify_job,configuration_ready,QuantumConnectionError
from branding import ROOT as BRAND,render_header,render_gallery

st.set_page_config(page_title='AstraSec AI',page_icon=':material/shield:',layout='centered',initial_sidebar_state='collapsed')
for key,value in {'result':None,'step':1,'upload_nonce':0}.items():
    if key not in st.session_state:st.session_state[key]=value
brand_header=st.container()
section=st.selectbox('¿Qué quieres hacer?',['Prueba guiada','Vulnerabilidades','Revisar un equipo','IBM Quantum','Videos y entrega','Cómo funciona'],key='section',bind='query-params')
show_mascots=st.session_state.get('show_mascots',True)
animate_mascots=st.session_state.get('animate_mascots',True)
with brand_header:
    render_header(section,show_mascots,animate_mascots)

if section=='Prueba guiada':
    st.title('Comprueba qué revisar en tus equipos')
    st.write('Prueba AstraSec sin conocimientos técnicos, sin cuenta y sin subir archivos. En unos minutos obtendrás un informe de ejemplo.')
    st.caption('1 Prueba un caso  →  2 Elige el siguiente paso  →  3 Descarga tu informe')
    with st.container(border=True):
        st.subheader('Tu caso: una pequeña empresa')
        st.write('La empresa quiere preparar sus sistemas para el futuro. Tú debes averiguar qué hay instalado y pedir al responsable técnico que confirme qué se usa. No necesitas cambiar nada en los equipos.')
        if st.button('Empezar prueba guiada',type='primary',icon=':material/play_arrow:'):
            for key in ('guided_pdf','guided_receipt'):
                st.session_state.pop(key,None)
            st.session_state.guided_started=time.monotonic()
            st.session_state.guided_result=analyze(demo_zip('Ubuntu'),'Ubuntu',True)
    if st.session_state.get('guided_result'):
        result=st.session_state.guided_result
        st.subheader('Encontramos tres capacidades en el ejemplo')
        st.info('Son nombres de tecnologías que el equipo dice admitir. Todavía no sabemos si se usan en un servicio real. Este caso es ficticio.')
        with st.container(border=True):
            st.write('**Qué comprobamos:** los 12 archivos del ejemplo coinciden con su lista de control.')
            st.write('**Qué harías ahora:** pedir al responsable que confirme su uso y preparar una prueba aislada antes de cambiar un servicio.')
            st.caption('Esto no es un análisis de virus ni un certificado de que el equipo es seguro.')
        with st.expander('Quiero ver el detalle técnico'):
            st.dataframe(result['observaciones'],hide_index=True,alt='Tres capacidades del ejemplo y sus archivos de origen')
        st.subheader('Deja una tarea para el equipo')
        with st.form('guided_decision'):
            owner=st.text_input('Responsable o alias opcional',max_chars=120,help='Puedes dejarlo vacío; no incluyas datos confidenciales.')
            decision=st.selectbox('Siguiente paso',['Solicitar más evidencia','Preparar prueba aislada','Pendiente'])
            if st.form_submit_button('Crear mi informe de ejemplo',type='primary'):
                st.session_state.guided_pdf=pdf_report(result,owner,decision)
        if st.session_state.get('guided_pdf'):
            st.success('Informe de ejemplo preparado. Descárgalo para compartir la tarea.')
            st.download_button('Descargar mi informe PDF',st.session_state.guided_pdf,file_name='AstraSec_prueba_guiada.pdf',mime='application/pdf',type='primary')
            st.subheader('Comprueba lo que entendiste')
            st.caption('Opcional. Dos preguntas y una valoración; el resultado solo se conserva en tu sesión. La duración incluye pausas y lectura.')
            with st.form('guided_check'):
                action=st.radio('¿Qué conviene hacer después?',['Cambiar la seguridad de todos los equipos inmediatamente',ANSWERS[0],'Dar por terminado el trabajo porque no hay riesgos'],index=None)
                meaning=st.radio('¿Qué demuestra esta prueba?',['Que mi computadora personal ya fue revisada',ANSWERS[1],'Que IBM Quantum ha roto el cifrado de la empresa'],index=None)
                ease=st.select_slider('¿Qué tan fácil fue completar la prueba?',options=[1,2,3,4,5],value=3,help='1: difícil · 5: muy fácil')
                checked=st.form_submit_button('Ver mi comprobación')
            if checked:
                if action is None or meaning is None:st.warning('Responde las dos preguntas para comprobar tu comprensión.')
                else:st.session_state.guided_receipt=comprehension_receipt(action,meaning,time.monotonic()-st.session_state.guided_started,ease)
            if st.session_state.get('guided_receipt'):
                receipt=st.session_state.guided_receipt
                st.write(f"Comprensión: {receipt['correct_answers']} de 2 respuestas correctas.")
                st.write('El siguiente paso es confirmar el uso con el responsable. El resultado corresponde a un ejemplo ficticio.')
                st.download_button('Descargar comprobación de la prueba',json.dumps(receipt,ensure_ascii=False,indent=2),file_name='AstraSec_comprobacion_personal.json',mime='application/json')
    st.link_button('Ver los experimentos de IBM Quantum','https://astrasec-ai.streamlit.app/?section=IBM+Quantum')
    st.link_button('Documentación para evaluar el proyecto','https://github.com/hardmastermag24/AstraSec-AI/tree/main/docs/entrega-ibm')
elif section=='Vulnerabilidades':
    from runpy import run_path
    run_path(str(Path(__file__).parent/'vulnerabilities_ui.py'))
elif section=='IBM Quantum':
    st.title('IBM Quantum')
    st.write('Explora los resultados que ya obtuvimos en hardware cuántico y compáralos con un control independiente.')
    st.link_button('Abrir IBM Quantum','https://quantum.cloud.ibm.com/',type='primary',icon=':material/open_in_new:')
    st.caption('El portal se abre por separado y puede pedir tu cuenta IBM. Aquí no se envían trabajos nuevos.')
    st.subheader('Comprobar conexión actual')
    try:cfg=dict(st.secrets.get('ibm_quantum',{}))
    except FileNotFoundError:cfg={}
    configured=configuration_ready(cfg)
    if configured:
        st.caption('Consulta de lectura al experimento existente, con caché de diez minutos. Los conteos de abajo siguen siendo históricos.')
        @st.cache_data(ttl=600,max_entries=1,show_spinner=False)
        def live_check(config_revision):
            try:return {'evidence':verify_job(cfg['api_key'],cfg['instance_crn'],cfg.get('region','us-east'))}
            except QuantumConnectionError as error:return {'error':str(error)}
        if st.button('Comprobar conexión con IBM Quantum',type='primary'):
            revision=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
            with st.spinner('Consultando IBM Quantum…'):st.session_state.quantum_check=live_check(revision)
        if st.session_state.get('quantum_check'):
            check=st.session_state.quantum_check
            if check.get('error'):st.warning(check['error'])
            else:
                evidence=check['evidence']
                st.success('IBM respondió a la consulta del experimento: '+evidence['status'])
                st.caption('Comprobado UTC: '+evidence['checked_utc'])
                st.download_button('Descargar comprobante de conexión',json.dumps(evidence,indent=2),file_name='AstraSec_conexion_IBM.json',mime='application/json')
    else:
        st.info('Acceso API pendiente de configuración por el administrador. Los resultados archivados de abajo sí están disponibles. Abrir el portal no equivale a una conexión API activa.')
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
elif section=='Videos y entrega':
    st.title('Conoce el proyecto y pruébalo')
    st.write('Elige una explicación breve o la presentación completa. Después abre Prueba guiada para hacer el recorrido tú mismo.')
    videos={'Presentación · menos de 3 min':'AstraSec_Presentacion_IBM_2026','Prueba rápida · 57 s':'AstraSec_Prueba_Rapida','Ejemplos y reportes · 1 min 3 s':'AstraSec_Ejemplos_y_Reportes'}
    selection=st.segmented_control('Video',list(videos),default='Presentación · menos de 3 min',wrap=True)
    name=videos.get(selection,'AstraSec_Prueba_Rapida')
    media=Path(__file__).parent/'media'
    st.video(media/(name+'.mp4'),subtitles=media/(name+'.srt'),alt='Recorrido narrado en español por AstraSec y su conexión de lectura con IBM Quantum')
    st.caption('Montajes narrados con capturas reales de ejecución. Los videos usan voces sintéticas; sus archivos de entrega describen la edición y narración.')
    base='https://raw.githubusercontent.com/hardmastermag24/AstraSec-AI/main/docs/entrega-ibm/final-2026-11-29/'
    st.link_button('Descargar documentación final PDF',base+'Documentacion/AstraSec_AI_Entrega_Final_IBM.pdf',type='primary')
    st.link_button('Ver todos los materiales','https://github.com/hardmastermag24/AstraSec-AI/tree/main/docs/entrega-ibm')
elif section=='Cómo funciona':
    st.title('De la evidencia al siguiente paso')
    for title,text in [('1 · Elige','Prueba un ejemplo ficticio o carga una captura AstraSec de un equipo autorizado.'),('2 · Revisa','Comprobamos los archivos contra su manifiesto y mostramos capacidades con su fuente.'),('3 · Decide y descarga','Registra el responsable y la decisión. Descarga el informe para dar seguimiento.')]:
        with st.container(border=True):st.subheader(title);st.write(text)
    st.subheader('Tus datos')
    st.write('Una captura que cargues se transmite al servidor de alojamiento para procesarse en la sesión. La aplicación no la guarda en una base compartida ni la envía a IBM. Para información confidencial, utiliza la edición local o un despliegue privado aprobado. La infraestructura del proveedor tiene sus propias políticas de operación y registro.')
    st.write('El botón Borrar revisión limpia los datos de esta sesión. Conserva el informe descargado si quieres retomar el trabajo después.')
    st.subheader('Qué hace la IA')
    st.write('La edición web realiza comprobaciones deterministas. El planificador IBM y los expedientes privados siguen en la edición de laboratorio; no se simula una nueva respuesta de IA en esta web.')
    if show_mascots:render_gallery(animate_mascots)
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
        with st.expander('Ver capacidades y fuentes',expanded=False):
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
with st.popover('Opciones de vista',icon=':material/tune:'):
    st.toggle('Mostrar mascotas',value=True,key='show_mascots')
    st.toggle('Animar mascotas',value=True,key='animate_mascots',disabled=not st.session_state.get('show_mascots',True))
    st.caption('Edición web · 1.3.1')
st.link_button('Código y documentación','https://github.com/hardmastermag24/AstraSec-AI',icon=':material/code:')
st.caption('AstraSec AI · Evidencia y decisiones de seguimiento. Sin ejecución de comandos ni certificación de seguridad.')
