# AstraSec AI web

Aplicación pública: https://astrasec-ai.streamlit.app/

Versión 1.3.0. La portada abre una prueba guiada para personas sin conocimientos
técnicos: ejemplo ficticio, tarea de seguimiento, informe PDF y comprobación
opcional de dos preguntas. Cada persona puede descargar su autoinforme de
comprensión, tiempo de sesión y facilidad; no se publica ni se agrega a una base.
No equivale a una validación con participantes externos.

La identidad visual reutiliza el logo del proyecto y sus 16 mascotas. Hay un
acompañante por sección, controles de visibilidad y animación y una galería en
Cómo funciona. Se revisó el diseño en 390 × 844, 768 × 1024 y 1366 × 900 píxeles,
sin desbordamiento horizontal de la página. Las tablas se desplazan internamente.

Ejecutar:

```powershell
python -m streamlit run web/streamlit_app.py
```

Despliegue: Streamlit Community Cloud, repositorio hardmastermag24/AstraSec-AI,
rama main, entrada web/streamlit_app.py; entorno desplegado con Python 3.14.
La prueba guiada y los resultados archivados funcionan sin claves de IBM.

La edición web no importa los módulos privados de laboratorio. El nuevo módulo
Vulnerabilidades abre un catálogo SQLite de referencia en modo lectura; los reportes
de visitantes quedan en su sesión. No ejecuta comandos. La revisión de capturas no llama a servicios externos. Las cargas pasan
al servidor del proveedor y se procesan en memoria de la sesión; por ello no
se debe usar este despliegue público para material confidencial.

Los ZIP requieren manifest.json y los nombres del perfil AstraSec. Se limita
el tamaño comprimido y descomprimido a 5 MB, se rechazan rutas, duplicados,
enlaces, cifrado, archivos extra, perfiles incompatibles y hashes distintos.
El resultado identifica capacidades enumeradas, no uso efectivo ni vulnerabilidad.

### Reportes de vulnerabilidades y ejemplos

[Abrir el módulo](https://astrasec-ai.streamlit.app/?section=Vulnerabilidades).
Admite inventarios AstraSec JSON/CSV y reportes Trivy JSON SchemaVersion 2.
Incluye cinco archivos de ejemplo, captura manual de versiones y exportación PDF/JSON.
El catálogo tiene tres avisos oficiales reales y reglas de versiones upstream.
No escanea equipos, no prueba explotación y no declara seguros los registros sin coincidencias.
Los paquetes de distribuciones y CVE fuera del catálogo quedan por contrastar.
Ver [formatos, ejemplos y mantenimiento del catálogo](examples/README.md).

El resumen IBM Quantum contiene conteos históricos verificados; se excluyen
identificadores de cuenta, capturas del portal, credenciales y archivos privados.
No se envían trabajos al abrir la pantalla.

### Conexión de lectura con IBM Quantum

El conector `quantum_live.py` autentica contra IBM IAM y consulta únicamente
el estado del experimento existente `dboa3nk4148s73926edg`, con
`exclude_params=true`. No tiene operaciones para enviar, cancelar o borrar
trabajos. La UI consulta al pulsar un botón y comparte una caché de diez minutos
en el proceso del servidor. No actualiza los conteos archivados.

El administrador debe configurar en **Streamlit Settings > Secrets**, nunca
en GitHub, una clave IBM con el permiso mínimo `quantum-computing.job.read`:

```toml
[ibm_quantum]
api_key = "CLAVE_PRIVADA_DEL_ADMINISTRADOR"
instance_crn = "CRN_PRIVADO_DE_LA_INSTANCIA"
region = "us-east"
```

No introducir claves en formularios públicos. Sin configuración la aplicación
indica explícitamente que el acceso API está pendiente. Un enlace al portal
no demuestra conexión. Los errores y comprobantes excluyen claves, CRN,
parámetros, etiquetas y datos de otros trabajos. Solo se admiten los endpoints
oficiales de us-east y eu-de, con TLS, tiempos límite y sin redirecciones.

Documentación de IBM: [autenticación REST](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/cloud-setup-rest-api)
y [consulta de trabajos](https://quantum.cloud.ibm.com/docs/en/api/qiskit-runtime-rest/tags/jobs).

Este es un despliegue de demostración pública, no una plataforma multiusuario
con historial persistente, autenticación empresarial o SLA. Para producción
con expedientes confidenciales se requiere hosting privado, OIDC, base de datos
gestionada, gestión de secretos, respaldos y validación del entorno.
