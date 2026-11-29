# AstraSec AI entrega final del 29 de noviembre de 2026

Versión documental **2.4** · Aplicación **1.3.1**.

[Probar la aplicación](https://astrasec-ai.streamlit.app/) · [Ver los videos dentro de la aplicación](https://astrasec-ai.streamlit.app/?section=Videos+y+entrega)

Empieza con **Prueba guiada**, crea el informe y descarga el PDF. No necesitas cuenta ni archivos propios para probar el ejemplo ficticio.

- [Documento final PDF de 9 páginas](Documentacion/AstraSec_AI_Entrega_Final_IBM.pdf)
- [Documento Word editable](Documentacion/AstraSec_AI_Entrega_Final_IBM.docx)
- [Presentación narrada de 2 min 51 s](Videos/AstraSec_Presentacion_IBM_2026.mp4)
- [Prueba rápida de 57 s](Videos/AstraSec_Prueba_Rapida.mp4)
- [Guía para participantes](Guia_para_probar.txt)
- [Plantilla para observar pruebas con personas](Observacion_usuarios_plantilla.csv)
- [Comprobante de conexión API con IBM Quantum](Evidencias/Conexion_IBM_Quantum.json)
- [41 pruebas web](Evidencias/Pruebas_web_41.xml)
- [167 pruebas de laboratorio ejecutadas el 28 de noviembre](Evidencias/Pruebas_laboratorio_167_20261128.xml)
- [Integridad de los archivos](SHA256.json)

## Ejemplos y reportes de vulnerabilidades

[Abrir el módulo](https://astrasec-ai.streamlit.app/?section=Vulnerabilidades). Incluye [cinco archivos de prueba y la base SQLite](Ejemplos/README.md), informes PDF y JSON de ejemplo en Informes_ejemplo, carga de inventarios JSON/CSV y reportes Trivy. El catálogo acotado contiene tres CVE reales con fuente oficial; señala posibles afectaciones por versión y conserva los hallazgos que faltan por contrastar. [Video de ejemplos y reportes de 1 min 3 s](Videos/AstraSec_Ejemplos_y_Reportes.mp4).

## Logo mascotas y diseño adaptable

La edición web 1.3.1 conserva el logo y las 16 mascotas del proyecto y ofrece navegación compacta para celular. [Archivos de identidad visual](Identidad_visual/README.md) y [registro de revisión responsive](Evidencias/Revision_responsive.json). Opciones de vista permite ocultar mascotas o pausar su animación; Cómo funciona muestra la colección completa. La web está preparada para Safari en iOS y Chrome en Android; las pruebas en dispositivos reales siguen pendientes. La revisión anterior 1.3.0 cubrió ventanas de 390, 768 y 1366 píxeles; la edición 1.3.1 incluye una captura pública de 390 píxeles y navegación compacta. Las mediciones y sus límites se conservan en el registro responsive.

## IBM Quantum

La conexión de lectura desde la web fue verificada el 29 de noviembre. IBM respondió `Completed` para el trabajo `dboa3nk4148s73926edg` de `ibm_fez`. El comprobante contiene la fecha UTC y excluye credenciales. Los conteos Bell y control son resultados históricos; consultar el estado no ejecuta un nuevo experimento ni certifica seguridad poscuántica.

## Cómo se crearon los videos

La presentación final se actualizó con logos y mascotas originales, reportes, IBM Bob, Orchestrate y Quantum. Dura 170.8 segundos e incluye 116.17 segundos de la solución en pantalla. La narración sintética usa la voz mexicana `es-MX-JorgeNeural`, en una pista continua. El video es un montaje con capturas reales de las ediciones 1.3.0 y 1.3.1; no utiliza apertura generada con Flow. Los dos recorridos breves conservan la narración local Piper `es_MX-claude-high`. Los SRT acompañan cada MP4 y los JSON describen la edición, duración y SHA-256. La decodificación completa de los tres videos fue verificada. [Ver la presentación pública en Drive](https://drive.google.com/file/d/1uBj_fUj8G22leYheygeYm9KpFoZvfq6z/view).

## Qué falta validar

La prueba con personas sin conocimientos técnicos está preparada y aún debe realizarse. Las respuestas que cada persona descarga son autoinformes de su sesión. El escalamiento empresarial descrito es una propuesta por etapas, con condiciones de acceso, aislamiento y operación que deben implementarse y probarse.

El alojamiento gratuito puede dormir por inactividad: pulsa el botón para reactivarlo si aparece esa pantalla. La documentación integral del 28 de noviembre se conserva en la carpeta superior como antecedente técnico; esta entrega actualiza el recorrido y la conexión Quantum.
