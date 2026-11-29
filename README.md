# AstraSec AI

## Entrega actual del 29 de noviembre de 2026

**[Abrir la aplicación en celular o computadora](https://astrasec-ai.streamlit.app/?embed=true)** · **[Probar reportes y vulnerabilidades](https://astrasec-ai.streamlit.app/?section=Vulnerabilidades)** · **[Ver los tres videos](https://astrasec-ai.streamlit.app/?section=Videos+y+entrega)**

Aplicación **1.3.1** · documentación **2.4** · **41 pruebas web aprobadas**.

- [Documento profesional PDF de 9 páginas](docs/entrega-ibm/final-2026-11-29/Documentacion/AstraSec_AI_Entrega_Final_IBM.pdf)
- [Word editable](docs/entrega-ibm/final-2026-11-29/Documentacion/AstraSec_AI_Entrega_Final_IBM.docx)
- [Paquete completo ZIP](https://raw.githubusercontent.com/hardmastermag24/AstraSec-AI/main/docs/entrega-ibm/AstraSec_AI_Entrega_IBM_Final_2026-11-29.zip)
- [Índice de materiales y evidencias](docs/entrega-ibm/README.md)

La web conserva el logo y las **16 mascotas** del proyecto. La edición 1.3.1 reemplaza la barra lateral por un selector compacto y reduce títulos y espacios para celular. Las tablas mantienen desplazamiento interno. El objetivo es su uso desde Safari en iOS y Chrome en Android; la validación en dispositivos físicos sigue pendiente.

**[Video final actualizado · 2 min 51 s](https://drive.google.com/file/d/1uBj_fUj8G22leYheygeYm9KpFoZvfq6z/view)**. Narración sintética mexicana continua, logos y mascotas originales, reportes, IBM Bob, Orchestrate y Quantum. Incluye 116 segundos de la solución en pantalla.

**Prueba para cualquier persona:** ejemplo ficticio sin cuenta ni archivos propios, tarea de seguimiento, PDF y comprobación de comprensión opcional.

**Vulnerabilidades:** base SQLite de referencia con tres CVE reales y avisos oficiales de Log4j, OpenSSL y Django; cinco archivos de ejemplo, carga de inventarios JSON/CSV y reportes Trivy, edición de un componente y descarga PDF/JSON. Señala posible afectación por versión; no escanea equipos ni confirma explotación. Los hallazgos fuera del catálogo se conservan para contrastar. [Guía y formatos](web/examples/README.md).

**IBM Quantum:** consulta autenticada de lectura verificada desde la aplicación para el experimento existente en ibm_fez. El comprobante es descargable. Los conteos son históricos y no se envían nuevos trabajos a la QPU.

La evaluación con participantes externos sigue pendiente. El escalamiento empresarial se documenta por etapas y requiere validar controles de acceso, aislamiento y operación.

## Documentación ampliada del 28 de noviembre

**[Probar la aplicación pública](https://astrasec-ai.streamlit.app/)** · **[Documentación final y descargas](docs/entrega-ibm/README.md)**

- [Informe profesional PDF de 17 páginas](docs/entrega-ibm/AstraSec_AI_Documentacion_Integral_IBM.pdf)
- [Word editable](docs/entrega-ibm/AstraSec_AI_Documentacion_Integral_IBM.docx)
- [Paquete completo de entrega](docs/entrega-ibm/AstraSec_AI_Entrega_IBM_Integral_2026-11-28.zip)

Para probar: deja Ubuntu, pulsa **Ver resultado del ejemplo**, revisa las fuentes y pulsa **Preparar informe**. El ejemplo es ficticio y no requiere credenciales IBM.

La edición web ofrece revisión de capturas en tres pasos y resultados Quantum archivados. El agente IBM y los expedientes privados permanecen en la edición de laboratorio. Documentación final versión 2.0 del 28 de noviembre de 2026; evidencias de 167 pruebas del laboratorio y 14 pruebas web, como suites separadas.

## Laboratorio local y antecedentes
Piloto local para revisar capacidades criptográficas de laboratorios autorizados y preparar un expediente con fuentes, límites y revisión del responsable. Estado consolidado del 25 de octubre de 2026.

## Flujo PQC vigente

En Agente > Criptografía poscuántica: verificar captura, vincular un plan IBM válido, registrar revisión, guardar y descargar el expediente. En Reportes se recupera el mismo caso después de reiniciar.

- La captura se valida contra su manifiesto. Los archivos fallidos no producen hallazgos.
- El plan IBM debe coincidir por hash y por sus fuentes exactas. El plan archivado se reutiliza sin nueva llamada.
- Los ensayos técnicos mantienen revisión humana pendiente. Un plan distinto invalida la decisión previa.
- SQLite privado conserva revisiones y control de conflictos; el ZIP incluye PDF, Markdown, JSON, traza, recibo y manifiesto SHA-256.
- El agente no ejecuta comandos, cambios de VM ni remediaciones. Capacidad declarada no demuestra uso ni certifica seguridad PQC.

Consulta [la guía del flujo](docs/FLUJO_PQC_IMPLEMENTADO.txt). Otros documentos con aviso de antecedentes conservan el diseño histórico.

## Ejecutar localmente

Validado en Windows con Python 3.14. Usar un entorno virtual y las dependencias de requirements.txt. No se validó una instalación limpia en otro equipo.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8502
```

El archivo .env.example es una plantilla. La copia de entrega no contiene .env, SQLite privado ni capturas reales brutas. En modo demo no se realizan llamadas reales. Orchestrate requiere configuración autorizada y una captura/plan propios para reproducir el flujo real; no se incluyen credenciales.

## Verificación y alcance del programa

152 pruebas aprobadas en el proyecto activo y en la copia de código. Ejecutar python -m pytest -q. La evidencia de interfaz incluye guardado, reinicio, recuperación y descargas verificadas.

IBM Bob es obligatorio en el desarrollo del programa; watsonx es opcional según su guía. bob_sessions conserva tres capturas históricas. Este incremento se implementó con Codex; no se atribuye a Bob. Usar solo servicios habilitados, sin nuevas instancias ni ampliación IAM.

Pendientes: revisión humana real, evaluación con usuarios, métricas de utilidad y constancias. Repositorio público: https://github.com/hardmastermag24/AstraSec-AI. La edición web y la documentación final están enlazadas al inicio; el acceso a datos privados del laboratorio debe coordinarse por separado.

## Demo y validación

La navegación Demo de un caso recorre seis pantallas documentadas con entrada, acción, resultado y guion. No ejecuta el caso de nuevo. Configuración conserva evidencias reales de Bob y enlaces Miro.

Instrumentos de prueba, revisión técnica y textos de entrega: docs/cierre_2026-10-25. Las hojas vacías no son resultados de usuarios. La revisión real permanece pendiente.

## Reproducir sin servicios externos

Copiar .env.example a .env y establecer AI_PROVIDER=demo; nunca copiar credenciales de otra persona. Ejecutar pytest antes de iniciar Streamlit. Las capturas brutas y bases de casos no están incluidas; el recorrido guiado sí dispone de capturas conservadas. No se ha comprobado instalación limpia en otro equipo.

## Autoría y distribución

Código consolidado con asistencia de Codex; uso histórico de IBM Bob documentado por separado. Repositorio público, sin licencia de código abierto asignada. El material oficial del programa no se incluye como fuente redistribuible.

## Recorrido para la entrega a IBM

Ejecuta la aplicación con `AI_PROVIDER=demo`. En **Agente → Captura real Ubuntu / Kali**, puedes verificar los archivos de una captura local autorizada y revisar sus fuentes. El informe de esa captura se genera por separado de la observación SSH histórica. En una instalación sin capturas locales, **Demo de un caso** y **Agente → Prueba real IBM · datos ficticios** permiten recorrer la demostración y consultar el resultado archivado de IBM sin hacer una nueva consulta.

## Corrección de consulta del 25/10/2026

El recolector consulta el inventario completo de dpkg y filtra registros instalados tras validar salida y truncado. Cinco pruebas nuevas cubren la corrección. La recaptura real sigue pendiente de ejecución manual en Ubuntu; no se sobrescribe la evidencia anterior. Nueva revisión conceptual Bob conservada como B04 en la copia Git.

## Agentes animados

La interfaz muestra estados de trabajo durante la carga de archivos, búsqueda, análisis y generación de reportes. En Configuración se pueden probar las animaciones; la barra lateral permite ocultarlas o detener el movimiento. Consulta docs/AGENTES_ANIMADOS_20261101.txt.

## Prueba real IBM integrada

En Agente > Prueba real IBM · datos ficticios puedes recuperar la respuesta real archivada para los dos archivos de DEMO-AGENTES-ANIMADOS, revisar sus fuentes y descargar el JSON. Abrir la pantalla no consulta IBM. Una consulta nueva requiere autorización explícita y conserva su resultado por versión. Consulta docs/PRUEBA_IBM_INTEGRADA_20261101.txt.
