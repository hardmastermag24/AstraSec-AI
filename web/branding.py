"""Existing AstraSec vector assets, rendered with native responsive Streamlit media."""
from pathlib import Path
import json
import streamlit as st

ROOT=Path(__file__).parent/'brand'
MASCOTS=json.loads((ROOT/'mascots.json').read_text(encoding='utf-8'))
SECTIONS={'Prueba guiada':'reception','Vulnerabilidades':'analyst','Revisar un equipo':'scanner','IBM Quantum':'quantum','Videos y entrega':'chat','Cómo funciona':'advisor'}

def mascot_image(kind,animate=False):
    svg=(ROOT/(kind+'.svg')).read_text(encoding='utf-8')
    if animate:
        svg=svg.replace('<svg ','<svg class="astra-mascots am-animated" ',1)
        svg=svg.replace('>','><style>'+(ROOT/'animation.css').read_text(encoding='utf-8')+'</style>',1)
    return svg

def render_header(section,show=True,animate=False):
    with st.container(horizontal=True,vertical_alignment='center',horizontal_alignment='distribute'):
        st.image(str(ROOT/'astrasec-logo.svg'),width=220,alt='AstraSec AI · Evidencia, análisis y decisión')
        if show:
            kind=SECTIONS.get(section,'chat')
            st.image(mascot_image(kind,animate),width=64,alt='Mascota ilustrativa del proyecto: '+MASCOTS[kind])

def render_gallery(animate=False):
    with st.expander('Conoce las 16 mascotas del proyecto',on_change='rerun') as gallery:
        if gallery.open:
            st.caption('Los robots son ilustrativos. Sus movimientos no indican un análisis en curso, un resultado de seguridad ni una conexión activa.')
            items=list(MASCOTS.items())
            for start in range(0,len(items),4):
                for column,(kind,label) in zip(st.columns(4),items[start:start+4]):
                    with column:
                        st.image(mascot_image(kind,animate),width=96,alt='Mascota '+label)
                        st.caption(label)
