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
    app=AppTest.from_file(str(WEB/'streamlit_app.py')).run(timeout=15)
    assert not app.exception
    next(b for b in app.button if b.label=='Ver resultado del ejemplo').click().run()
    assert not app.exception and app.session_state.result['demo']
    next(b for b in app.button if b.label=='Preparar informe').click().run()
    assert app.session_state.report_pdf.startswith(b'%PDF')
    app.sidebar.radio[0].set_value('IBM Quantum').run()
    assert not app.exception and any(m.value=='978/1024' for m in app.metric)
    app.sidebar.radio[0].set_value('Revisar un equipo').run()
    next(b for b in app.button if b.label=='Borrar revisión y elegir otro equipo').click().run()
    assert not app.exception and app.session_state.result is None
    other=AppTest.from_file(str(WEB/'streamlit_app.py')).run()
    assert other.session_state.result is None
