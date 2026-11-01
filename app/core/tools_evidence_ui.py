"""Evidence-backed presentation panel; does not claim live IDE integration."""
from pathlib import Path
import streamlit as st

def render_tools_evidence():
    root=Path(__file__).resolve().parents[2]
    st.subheader("Herramientas y evidencias para la exposición")
    st.caption("Uso documentado, enlaces y configuración. Este panel no conecta Bob como agente de ejecución ni certifica disponibilidad de servicios externos.")
    st.markdown("**Flujo:** VMware / Ubuntu → captura → Python y Streamlit → plan IBM vinculado → revisión → SQLite → PDF / ZIP.")
    st.markdown("**Desarrollo y diseño:** IBM Bob (sesiones conservadas), Codex (incremento PQC), Miro (planeación) y Git (historial local).")
    with st.expander("IBM Bob · tres sesiones reales documentadas", expanded=True):
        st.info("Capturas del 22/10/2026: acreditan uso de Bob. Los intentos y pendientes del resumen no equivalen a funcionalidades terminadas. El incremento posterior del flujo PQC se realizó con Codex.")
        for name,label in [
            ("B01_revision_PQC_resumen.png","1. Revisión PQC e inventario"),
            ("B02_continuidad_resumen.png","2. Continuidad del proyecto"),
            ("B03_prototipo_inicial_resumen.png","3. Prototipo inicial")]:
            p=root/"docs/evidencias_bob"/name
            if p.is_file(): st.image(str(p),caption=label)
            else: st.warning("Evidencia no encontrada: "+name)
        st.caption("Las referencias a E corresponden al historial. La copia activa está en D. No se enviaron nuevas tareas a Bob desde este panel.")
    with st.expander("IBM · comprobaciones nuevas del 25 de octubre", expanded=True):
        import json
        path=root/"data/private/comprobaciones_20261025.json"
        if path.is_file():
            st.dataframe(json.loads(path.read_text(encoding="utf-8")),hide_index=True)
        st.caption("Resultados de ejecuciones fechadas. No son monitoreo continuo; no se realizan llamadas al abrir esta pantalla.")
        bob=root/"docs/evidencias_bob/B04_revision_conceptual_20261025.png"
        if bob.is_file():
            st.image(str(bob),caption="Nueva revisión conceptual con IBM Bob. No acredita ejecución de recaptura.")
        st.caption("La corrección tiene cinco pruebas nuevas; 152 pruebas totales aprobaron. La recaptura en Ubuntu permanece pendiente hasta recibir sus archivos.")
    with st.expander("Miro · arquitectura y planeación"):
        st.link_button("Proyecto y arquitectura", "https://miro.com/app/board/uXjVEZulUp0=/")
        st.link_button("Design Thinking e IBM Bob", "https://miro.com/app/board/uXjVEaX7uks=/")
        st.link_button("Reunión y seguimiento", "https://miro.com/app/board/uXjVEZJCyrI=/")
        st.caption("Enlaces verificados el 22/10/2026; su acceso depende de la sesión de Miro. El diseño puede incluir propuestas pendientes.")
    st.caption("Git: repositorio privado https://github.com/hardmastermag24/AstraSec-AI; acceso del evaluador pendiente de coordinar. VMware: comprobar las VM en su ventana; este panel no lee su estado en vivo.")

