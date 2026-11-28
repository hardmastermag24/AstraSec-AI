# AstraSec AI web

Aplicación pública de revisión de capturas en tres pasos. Ejecutar:

```powershell
python -m streamlit run web/streamlit_app.py
```

Despliegue: Streamlit Community Cloud, repositorio hardmastermag24/AstraSec-AI,
rama main, entrada web/streamlit_app.py y Python 3.12. La dirección gratuita
se confirma durante el despliegue. No se necesita ninguna clave de IBM.

La edición web no importa los módulos privados de laboratorio, no utiliza
SQLite, no llama a servicios externos ni ejecuta comandos. Las cargas pasan
al servidor del proveedor y se procesan en memoria de la sesión; por ello no
se debe usar este despliegue público para material confidencial.

Los ZIP requieren manifest.json y los nombres del perfil AstraSec. Se limita
el tamaño comprimido y descomprimido a 5 MB, se rechazan rutas, duplicados,
enlaces, cifrado, archivos extra, perfiles incompatibles y hashes distintos.
El resultado identifica capacidades enumeradas, no uso efectivo ni vulnerabilidad.

El resumen IBM Quantum contiene conteos históricos verificados; se excluyen
identificadores de cuenta, capturas del portal, credenciales y archivos privados.
No se envían trabajos al abrir la pantalla.

Este es un despliegue de demostración pública, no una plataforma multiusuario
con historial persistente, autenticación empresarial o SLA. Para producción
con expedientes confidenciales se requiere hosting privado, OIDC, base de datos
gestionada, gestión de secretos, respaldos y validación del entorno.
