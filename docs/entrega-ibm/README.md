# Entrega de AstraSec AI para el programa IBM

Actualización del **29 de noviembre de 2026**: aplicación **1.3.1**, documento **2.4** de **9 páginas** y paquete completo con videos, ejemplos, catálogo y evidencias.

**[Abrir la aplicación en celular o computadora](https://astrasec-ai.streamlit.app/?embed=true)** · **[Probar vulnerabilidades y reportes](https://astrasec-ai.streamlit.app/?section=Vulnerabilidades)** · **[Ver los tres videos](https://astrasec-ai.streamlit.app/?section=Videos+y+entrega)**

## Descargar

- [Informe profesional PDF](final-2026-11-29/Documentacion/AstraSec_AI_Entrega_Final_IBM.pdf)
- [Word editable](final-2026-11-29/Documentacion/AstraSec_AI_Entrega_Final_IBM.docx)
- [Paquete completo ZIP](https://raw.githubusercontent.com/hardmastermag24/AstraSec-AI/main/docs/entrega-ibm/AstraSec_AI_Entrega_IBM_Final_2026-11-29.zip)
- [Índice de todos los archivos](final-2026-11-29/README.md)

## Hacer una prueba breve

1. En la portada, pulsa **Empezar prueba guiada**.
2. Lee el resultado, elige el siguiente paso y crea tu informe.
3. Descarga el PDF y, si quieres, responde las dos preguntas de comprensión.

Es un ejemplo ficticio y no revisa la computadora del visitante. La prueba con participantes externos sigue pendiente.

## Cargar reportes y probar la base de referencia

Abre **Vulnerabilidades** y elige un caso o carga un reporte. [Descarga cinco ejemplos](../../web/examples/AstraSec_Ejemplos_Vulnerabilidades.zip) y consulta [formatos y mantenimiento](../../web/examples/README.md). Admite inventarios AstraSec JSON/CSV y Trivy JSON SchemaVersion 2. Incluye [tres informes PDF/JSON de muestra](final-2026-11-29/Informes_ejemplo).

La base SQLite contiene tres CVE reales con fuente oficial. El inventario de ejemplo produce tres posibles afectaciones; el caso con primeras correcciones históricas produce cero coincidencias para esos tres avisos; el reporte Trivy muestra dos coincidencias y dos hallazgos por contrastar. No es un catálogo completo ni una prueba de explotación. Las versiones de distribuciones requieren contrastar los parches del proveedor.

## Videos

- [Presentación · 2 min 51 s](final-2026-11-29/Videos/AstraSec_Presentacion_IBM_2026.mp4)
- [Prueba rápida · 57 s](final-2026-11-29/Videos/AstraSec_Prueba_Rapida.mp4)
- [Ejemplos y reportes · 1 min 3 s](final-2026-11-29/Videos/AstraSec_Ejemplos_y_Reportes.mp4)

Todos tienen narración y subtítulos SRT en la entrega y el reproductor de la aplicación. La presentación actualizada usa voz sintética mexicana continua y 116 segundos de solución en pantalla. [Ver el video público en Drive](https://drive.google.com/file/d/1uBj_fUj8G22leYheygeYm9KpFoZvfq6z/view).

## Logo mascotas y diseño adaptable

La aplicación reutiliza el logo original y sus 16 mascotas. **Opciones de vista**, al final de la página, permite ocultarlas o pausar sus movimientos; **Cómo funciona** muestra la colección. [Archivos de identidad](final-2026-11-29/Identidad_visual/README.md) y [registro responsive](final-2026-11-29/Evidencias/Revision_responsive.json). La edición 1.3.1 sustituye la barra lateral por un selector compacto. Conserva la revisión anterior por tamaños e incorpora una captura pública de 390 píxeles. El uso desde Safari en iOS y Chrome en Android es un objetivo de compatibilidad; la validación en dispositivos físicos sigue pendiente.

## IBM Quantum y validación

La consulta de lectura respondió `Completed` para el experimento `dboa3nk4148s73926edg` en `ibm_fez`. [Comprobante](final-2026-11-29/Evidencias/Conexion_IBM_Quantum.json). El botón de conexión usa caché de diez minutos; los conteos son archivados y no ejecuta nuevos trabajos.

- [41 pruebas web aprobadas](final-2026-11-29/Evidencias/Pruebas_web_41.xml)
- [167 pruebas de laboratorio del 28 de noviembre](final-2026-11-29/Evidencias/Pruebas_laboratorio_167_20261128.xml)
- [Manifiesto SHA-256](final-2026-11-29/SHA256.json)

El alojamiento gratuito puede dormir por inactividad. Si aparece ese aviso, pulsa el botón para reactivarlo y espera el arranque. Para información confidencial se requiere un despliegue privado aprobado.

## Antecedente técnico

La documentación integral del **28 de noviembre**, versión **2.0**, queda como antecedente ampliado de 17 páginas: [PDF](AstraSec_AI_Documentacion_Integral_IBM.pdf) y [Word](AstraSec_AI_Documentacion_Integral_IBM.docx). La entrega 2.4 incorpora los reportes, ejemplos, identidad visual, revisión responsive y conexión API actuales.
