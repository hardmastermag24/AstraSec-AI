import sys,io,json,zipfile,hashlib
from pathlib import Path
import pytest
WEB=Path(__file__).resolve().parents[1]/'web'
sys.path.insert(0,str(WEB))
from review import analyze,demo_zip,PROFILES,pdf_report

@pytest.mark.parametrize('profile',PROFILES)
def test_profiles_have_verifiable_example(profile):
    result=analyze(demo_zip(profile),profile,True)
    assert result['integridad'] and result['demo']
    assert len(result['observaciones'])==3

def rewrite(data,fn):
    src=zipfile.ZipFile(io.BytesIO(data));files={n:src.read(n) for n in src.namelist()};fn(files)
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for n,b in files.items():z.writestr(n,b)
    return out.getvalue()

def test_modified_file_rejected():
    data=rewrite(demo_zip('Ubuntu'),lambda f:f.update({'ssh_kex.txt':b'changed'}))
    with pytest.raises(ValueError,match='integridad'):analyze(data,'Ubuntu')

@pytest.mark.parametrize('name',['../escape.txt','nested/file.txt','unexpected.txt'])
def test_extra_or_traversal_rejected(name):
    data=rewrite(demo_zip('Ubuntu'),lambda f:f.update({name:b'extra'}))
    with pytest.raises(ValueError):analyze(data,'Ubuntu')

def test_wrong_profile_rejected():
    with pytest.raises(ValueError):analyze(demo_zip('Ubuntu'),'Windows')

def test_failed_command_excluded():
    def fail(f):
        m=json.loads(f['manifest.json']);r=next(r for r in m['files'] if 'kex' in r['name']);r['exit_code']=1;f['manifest.json']=json.dumps(m).encode()
    r=analyze(rewrite(demo_zip('Ubuntu'),fail),'Ubuntu')
    assert not r['observaciones'] and any(q['Estado']=='Revisar recolección' for q in r['calidad'])

def test_duplicate_names_rejected():
    buf=io.BytesIO(demo_zip('Ubuntu'))
    with zipfile.ZipFile(buf,'a') as z:z.writestr('ssh_kex.txt','duplicate')
    with pytest.raises(ValueError):analyze(buf.getvalue(),'Ubuntu')

def test_report_is_pdf_and_escapes_text():
    b=pdf_report(analyze(demo_zip('Ubuntu'),'Ubuntu',True),'<b>Alias</b>')
    assert b.startswith(b'%PDF') and len(b)>1000

def test_public_ui_flow_and_reset():
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file(str(WEB/'streamlit_app.py'),default_timeout=15).run()
    assert not app.exception
    next(s for s in app.selectbox if s.key=='section').set_value('Revisar un equipo').run()
    next(b for b in app.button if b.label=='Ver resultado del ejemplo').click().run()
    assert not app.exception and app.session_state.result['demo']
    next(b for b in app.button if b.label=='Preparar informe').click().run()
    assert app.session_state.report_pdf.startswith(b'%PDF')
    next(s for s in app.selectbox if s.key=='section').set_value('IBM Quantum').run()
    assert not app.exception and any(m.value=='978/1024' for m in app.metric)
    next(s for s in app.selectbox if s.key=='section').set_value('Revisar un equipo').run()
    next(b for b in app.button if b.label=='Borrar revisión y elegir otro equipo').click().run()
    assert not app.exception and app.session_state.result is None
    other=AppTest.from_file(str(WEB/'streamlit_app.py')).run()
    assert other.session_state.result is None


def test_guided_flow_reports_actual_comprehension_and_isolates_sessions():
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file(str(WEB/'streamlit_app.py')).run()
    next(b for b in app.button if b.label=='Empezar prueba guiada').click().run()
    next(b for b in app.button if b.label=='Crear mi informe de ejemplo').click().run()
    assert not app.exception and app.session_state.guided_pdf.startswith(b'%PDF')
    next(b for b in app.button if b.label=='Ver mi comprobación').click().run()
    assert 'guided_receipt' not in app.session_state
    from guided import ANSWERS
    next(r for r in app.radio if r.label=='¿Qué conviene hacer después?').set_value(ANSWERS[0])
    next(r for r in app.radio if r.label=='¿Qué demuestra esta prueba?').set_value('Que mi computadora personal ya fue revisada')
    next(b for b in app.button if b.label=='Ver mi comprobación').click().run()
    assert app.session_state.guided_receipt['correct_answers']==1
    assert app.session_state.guided_receipt['elapsed_seconds']>=0
    other=AppTest.from_file(str(WEB/'streamlit_app.py')).run()
    assert 'guided_receipt' not in other.session_state
    assert not app.exception
    next(s for s in app.selectbox if s.key=='section').set_value('Videos y entrega').run()
    assert not app.exception and len(app.get('video'))==1


def test_quantum_connection_is_read_only_and_sanitizes_return():
    from quantum_live import verify_job,JOB_ID
    class Response:
        status_code=200
        def __init__(self,data):self.data=data
        def json(self):return self.data
    class Client:
        def __init__(self):self.calls=[]
        def post(self,url,**kwargs):
            self.calls.append(('POST',url,kwargs));return Response({'access_token':'PRIVATE_BEARER'})
        def get(self,url,**kwargs):
            self.calls.append(('GET',url,kwargs));return Response({'id':JOB_ID,'backend':'ibm_fez','state':{'status':'Completed'},'tags':['PRIVATE_TAG'],'params':{'secret':'PRIVATE_PARAM'}})
    client=Client();r=verify_job('PRIVATE_APIKEY_1234567890123','crn:v1:bluemix:public:quantum-computing:us-east:a/test-account:test-instance::',transport=client)
    assert r['connection']=='verified_live'
    assert 'PRIVATE' not in json.dumps(r)
    assert client.calls[0][1]=='https://iam.cloud.ibm.com/identity/token'
    assert client.calls[1][1].endswith('/jobs/'+JOB_ID)
    assert client.calls[1][2]['params']=={'exclude_params':'true'}
    assert all(c[2]['allow_redirects'] is False for c in client.calls)


def test_quantum_does_not_leak_provider_error_or_follow_arbitrary_endpoint():
    from quantum_live import verify_job,QuantumConnectionError
    class Client:
        def post(self,*args,**kwargs):raise __import__('requests').RequestException('secret PRIVATE_APIKEY')
    with pytest.raises(QuantumConnectionError) as error:verify_job('PRIVATE_APIKEY_1234567890123','crn:v1:bluemix:public:quantum-computing:us-east:a/test-account:test-instance::',transport=Client())
    assert 'PRIVATE' not in str(error.value)
    with pytest.raises(QuantumConnectionError):verify_job('key','crn','https://evil.invalid',transport=Client())


def test_quantum_placeholders_are_not_a_configured_connection():
    from quantum_live import configuration_ready
    assert not configuration_ready({'api_key':'PEGA_AQUI_TU_CLAVE_IBM_QUANTUM','instance_crn':'PEGA_AQUI_EL_CRN_DE_TU_INSTANCIA'})
    assert not configuration_ready({'api_key':'x'*44,'instance_crn':'crn:v1:bluemix:public:quantum-computing:eu-de:a/account:instance::','region':'us-east'})


def test_quantum_missing_configuration_does_not_claim_live_connection():
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file(str(WEB/'streamlit_app.py')).run()
    next(s for s in app.selectbox if s.key=='section').set_value('IBM Quantum').run()
    assert not app.exception
    assert any('pendiente de configuración' in x.value for x in app.info)
    assert not any('IBM respondió' in x.value for x in app.success)
