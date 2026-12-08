# ADR-0003: Eliminar python-multipart por ausencia de uso y vulnerabilidades

- **Estado:** aceptada
- **Fecha:** 2026-12-04
- **Decisores:** E013

## Contexto

La dependencia `python-multipart` estaba fijada inicialmente en la versión `0.0.17` en `requirements.in` y `requirements.txt`.

Dependabot abrió la PR #19 para actualizarla a la versión `0.0.31`. Esa actualización se fusionó antes de tomar la decisión documentada en esta ADR. Por tanto, la opción de actualizar la dependencia (opción 1) ya se había materializado, pero no resolvía la cuestión de fondo: la dependencia no se utilizaba en el código actual.

Se incorporó inicialmente para permitir la subida de justificantes médicos, pero esa funcionalidad está aplazada y actualmente no se utiliza.

La decisión se apoya en las siguientes comprobaciones:

- La búsqueda `grep -rn "multipart\|Form(\|UploadFile" src/` no encontró referencias.
- El historial de Git identifica el commit `af6ec61 wip justificantes` como parte de su incorporación.
- `pip show python-multipart` mostraba `Required-by:` vacío.
- La evidencia E13a (`docs/evidencias/lab2/E13a_20261204T213456Z.txt`) demuestra que Trivy detectó cuatro vulnerabilidades HIGH en la dependencia, incluida CVE-2024-53981.
- Tras eliminarla, `make arrancar` terminó correctamente y las 42 pruebas pasaron (`42 passed`).

## Opciones consideradas

1. **Actualizar python-multipart:** utilizar una versión corregida, manteniendo una dependencia que actualmente no aporta funcionalidad. Dependabot propuso esta alternativa mediante la PR #19, que se fusionó antes de tomar esta decisión.
2. **Eliminar python-multipart:** retirar la dependencia mientras la funcionalidad de subida de justificantes médicos siga aplazada.
3. **No hacer nada:** mantener la dependencia y aceptar el bloqueo del control de seguridad G1.

## Decisión

Elegimos la opción 2: eliminar `python-multipart` de `requirements.in` y regenerar `requirements.txt` mediante `pip-compile --strip-extras`.

La dependencia no tiene uso en el código actual y mantenerla incrementa innecesariamente la superficie de ataque del proyecto.

La eliminación se ha comprobado desinstalando el paquete del entorno virtual, reinstalando las dependencias, reconstruyendo los contenedores y ejecutando la batería completa de pruebas.

## Consecuencias

- **Positivas:**
  - Se elimina una dependencia sin uso.
  - Se retiran cuatro vulnerabilidades HIGH detectadas por Trivy.
  - Se reduce la superficie de ataque y el mantenimiento de dependencias.
  - Las 42 pruebas siguen pasando y la aplicación arranca correctamente.

- **Negativas (lo que aceptamos pagar):**
  - La funcionalidad futura de subida de justificantes médicos seguirá sin estar disponible hasta que se implemente.
  - Si se desarrolla esa funcionalidad, habrá que incorporar de nuevo una dependencia multipart en una versión segura y justificada.

- **Cómo sabremos si nos equivocamos (indicador y umbral):**
  - Si se implementa una funcionalidad que necesita procesar formularios multipart o subir archivos, habrá que revisar esta decisión y evaluar la incorporación de una dependencia adecuada.
  - El pipeline de G1 debe finalizar sin vulnerabilidades HIGH ni CRITICAL en las dependencias.
  - La batería completa de pruebas debe mantenerse en verde: 42 pruebas superadas.
