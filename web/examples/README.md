# Ejemplos y carga de reportes de vulnerabilidades

[Abrir este módulo](https://astrasec-ai.streamlit.app/?section=Vulnerabilidades)

La base de referencia contiene tres CVE reales contrastados con avisos oficiales. Los archivos de ejemplo son ficticios: no proceden de un escaneo de sistemas del autor ni de un cliente.

## Probar los archivos

Descarga [todos los ejemplos](AstraSec_Ejemplos_Vulnerabilidades.zip). En la aplicación elige **Vulnerabilidades → Cargar reporte**, selecciona el JSON o CSV y confirma la autorización de procesamiento. Marca que es un ejemplo ficticio.

| Archivo | Resultado esperado |
|---|---|
| 01_inventario_con_coincidencias.json | 3 posibles afectaciones por versión |
| 02_inventario_sin_coincidencias.json | 0 coincidencias para los tres CVE del catálogo |
| 03_inventario_editable.csv | 3 posibles afectaciones; editable para crear casos |
| 04_reporte_trivy_ejemplo.json | 2 coincidencias y 2 hallazgos por contrastar |
| 05_plantilla_inventario.csv | Plantilla vacía para agregar componentes propios |

Después pulsa **Preparar informe de vulnerabilidades** y descarga el PDF o el JSON. También puedes escribir la versión de un componente directamente en **Escribir componente**. La base SQLite es descargable desde la sección de cobertura.

## Cargar evidencia de un entorno propio

Admite inventario AstraSec JSON, el CSV de la plantilla y reportes de vulnerabilidades Trivy JSON con `SchemaVersion: 2`. El módulo importa reportes; no ejecuta Trivy ni escanea la computadora del visitante. El límite es de 5 MB y 1000 registros. No interpreta PDF, Nessus, Nmap ni reportes de texto libre como hallazgos estructurados.

Para obtener un reporte real, ejecuta una herramienta autorizada sobre un proyecto propio. Por ejemplo, con [Trivy instalado desde su distribución oficial](https://trivy.dev/docs/latest/guide/configuration/reporting/), en PowerShell:

```powershell
trivy fs --scanners vuln --format json --output reporte_trivy.json "C:\ruta\proyecto-autorizado"
```

Antes de cargarlo, revisa su contenido y elimina secretos, nombres privados y rutas confidenciales. Las cargas pasan al servidor de alojamiento y quedan en la memoria de la sesión; no se escriben en la base de referencia ni se envían a IBM. Usa un despliegue privado aprobado si necesitas manejar información confidencial. Guarda el archivo original junto con el informe: el resultado incluye su SHA-256.

## Qué comprueba la base

- [CVE-2021-44228 en Log4j Core](https://logging.apache.org/security.html): aplica los tres intervalos de versión publicados por Apache. No confunde `log4j-api` con `log4j-core`.
- [CVE-2022-3602 en OpenSSL](https://openssl-library.org/news/secadv/20221101.txt): cubre upstream 3.0.0 hasta antes de 3.0.7.
- [CVE-2023-41164 en Django](https://www.djangoproject.com/weblog/2023/sep/04/security-releases/): cubre los intervalos de las ramas 3.2, 4.1 y 4.2 descritos en el aviso.

Son reglas históricas específicas. Las primeras versiones corregidas para esos CVE pueden estar hoy sin soporte o tener otras vulnerabilidades. Confirma la versión mantenida recomendada por el proveedor antes de cambiar un servicio. Una coincidencia indica posible afectación; aún faltan instalación, configuración, exposición y parches. Una ausencia de coincidencias no demuestra seguridad.

Los paquetes del sistema operativo y las versiones con sufijos de distribución quedan por contrastar, porque el proveedor puede haber aplicado parches sin cambiar la versión upstream. Los CVE declarados por un reporte que no están en este catálogo se conservan como hallazgos sin validación independiente. La prioridad mostrada para los avisos conocidos procede del fabricante; puede diferir de la del escáner.

## Ampliar el catálogo como administrador

Edita `web/data/catalog_seed.json` con identificador, ecosistema, paquete exacto, intervalos, aviso oficial y condiciones. Revisa la fuente y agrega pruebas de los límites de versión antes de reconstruir:

```powershell
python tools/build_vulnerability_catalog.py
python -m pytest tests/test_vulnerability_reports.py
```

La aplicación abre `web/data/vulnerability_catalog.sqlite3` en modo lectura. Los visitantes no pueden modificar los avisos ni consultar reportes de otras sesiones. El catálogo tiene fecha y versión propias; no se presenta como una copia completa o una sincronización en vivo de NVD u OSV.
