# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura basada en las diapositivas 3.8.3 y 3.8.4 del Tema 3.
Este documento define qué controles de calidad se aplican y por qué.
La configuración ejecutable se mantiene en .github/workflows/,
.pre-commit-config.yaml, pyproject.toml, sonar-project.properties
y los demás archivos de configuración del repositorio.
Cada cambio de este plan se realiza mediante Pull Request.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla inicial |
| 0.1 | 2026-12-01 | Estudiante responsable | Primera versión del plan: alcance, normativa, roles, requisitos de calidad, Definition of Done, estrategia inicial de pruebas, quality gates, seguridad, métricas, riesgos y revisión |

## 1. Propósito, alcance y contexto · Lab 2

### 1.1 Propósito

Este plan establece las actividades, criterios y controles de Aseguramiento de la Calidad del Software (ACS) para `citas-api`, el servicio de gestión de citas médicas de ReservaSalud.

Su objetivo es garantizar que el sistema sea seguro, fiable, mantenible y verificable durante su desarrollo y evolución.

El plan utiliza como referencia el modelo de calidad ISO/IEC 25010:2023 y el enfoque GQM (Goal, Question, Metric), convirtiendo las necesidades de calidad en requisitos medibles y verificables.

### 1.2 Alcance

El plan se aplica al desarrollo, mantenimiento, pruebas y revisión de `citas-api`.

El sistema permite:
- Consultar las especialidades disponibles.
- Reservar citas médicas.
- Cancelar citas.
- Consultar el historial de citas de un paciente.
- Enviar notificaciones relacionadas con las reservas y cancelaciones.

Los principales componentes tecnológicos son:
- Python y FastAPI para la API.
- PostgreSQL para la persistencia de datos.
- SMTP y Mailpit para la gestión y comprobación de notificaciones.
- Docker Compose para el entorno de desarrollo.
- GitHub para el control de versiones y las revisiones.
- pytest, Ruff, SonarQube Cloud, Semgrep y Trivy para las comprobaciones de calidad y seguridad.

Los usuarios principales son los pacientes que utilizan el servicio y los profesionales responsables de atender las citas. El equipo de desarrollo y mantenimiento es responsable de garantizar la calidad del producto.

### 1.3 Características de calidad prioritarias

Las características prioritarias, basadas en ISO/IEC 25010:2023, son:

- **Seguridad:** proteger la confidencialidad de los datos personales y de salud.
- **Fiabilidad:** garantizar que las operaciones de reserva y cancelación se comporten correctamente.
- **Mantenibilidad:** facilitar la comprensión, modificación y evolución del código, incluida la capacidad para ser probado mediante pruebas automatizadas.
- **Interacción:** ofrecer respuestas y notificaciones coherentes con las operaciones realizadas.

### 1.4 Requisitos de calidad (RC-n)

| ID | Característica y subcaracterística | Requisito medible | Cómo se mide y evidencia |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas fuera del plazo establecido en la sección 8. | Semgrep y Trivy en G1; SonarQube Cloud en G2. |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en la rama `main`. | import-linter, ejecutado localmente mediante pre-commit y en el check obligatorio de G1. |
| RC-3 | Mantenibilidad · Capacidad para ser probado | Cubrir los 5/5 caminos independientes de cancelación mediante pruebas unitarias reproducibles, sin depender de una base de datos, red ni reloj real. La línea base era de 2/5 caminos probables sin controlar el reloj. | Pruebas unitarias de `CancelarCita`, utilizando dobles de repositorio, notificador y reloj. Resultado: 5/5 caminos cubiertos mediante `RelojFijo`. |
| RC-4 | Fiabilidad · Disponibilidad | La operación «Reservar cita» deberá alcanzar una disponibilidad mínima del 99,5 % mensual, considerando las solicitudes válidas y excluyendo los errores atribuibles al cliente. | Pendiente: Lab 5. Se medirá mediante un SLI de disponibilidad y se verificará el SLO con métricas de servicio. |
| RC-5 | Mantenibilidad · Analizabilidad | La complejidad ciclomática de cada método nuevo o refactorizado no deberá superar 10. | Por ahora, se comprobará manualmente en cada Pull Request mediante la orden de Ruff utilizada en la C.2, seleccionando la regla C901: `ruff check --select C901`. |
| RC-6 | Mantenibilidad · Modificabilidad | El ratio de deuda técnica del código nuevo debe ser igual o inferior al 5 %, como indicador cuantitativo de mantenibilidad. | SonarQube Cloud, análisis del código nuevo en G2. |

Justificación de los umbrales y relación con la línea base:

Los requisitos RC-1 y RC-2 establecen controles de seguridad y modularidad. RC-3 parte de una línea base de 2 de los 5 caminos independientes de cancelación que podían probarse sin controlar el reloj. Tras introducir la inyección del reloj y utilizar dobles de las dependencias, se cubren los 5 caminos mediante pruebas unitarias deterministas y reproducibles. RC-4 establece un objetivo de disponibilidad para la operación de reserva, cuya medición se desarrollará en el Lab 5. RC-5 limita la complejidad ciclomática de los métodos nuevos o refactorizados. RC-6 utiliza el ratio de deuda técnica del código nuevo como indicador cuantitativo relacionado con su modificabilidad.

Los requisitos se apoyan en la línea base obtenida en la Parte C y se revisarán cuando se disponga de nuevas mediciones y evidencias.

## 2. Marco normativo · Lab 2

### 2.1 RGPD

ReservaSalud gestiona datos personales y datos relativos a la salud, que tienen la consideración de categorías especiales de datos personales.

Por ello, se tendrán en cuenta los siguientes principios:

- Limitar el tratamiento de datos a los fines necesarios para prestar el servicio.
- Garantizar la confidencialidad y seguridad de la información.
- Utilizar datos ficticios en las pruebas, capturas, registros y consultas realizadas a herramientas de IA.
- Evitar incluir datos personales o información sanitaria real en repositorios, incidencias o prompts.
- Restringir el acceso a la información según las responsabilidades de cada miembro del equipo.
- Evitar que los registros técnicos expongan información personal innecesaria.

El tratamiento de datos relativos a la salud requiere especial protección conforme al artículo 9 del RGPD. En el contexto de este laboratorio se utilizarán exclusivamente datos ficticios, sin introducir información real de pacientes en pruebas, repositorios o herramientas externas.

### 2.2 CRA / NIS2

Se tendrán en cuenta el Reglamento de Ciberresiliencia (CRA) y la Directiva NIS2 como marcos normativos de referencia en materia de ciberseguridad.

La posible aplicación del CRA deberá evaluarse atendiendo a la naturaleza del producto, sus características, su distribución y las responsabilidades de la organización que lo comercialice o ponga en el mercado.

La posible aplicación de NIS2 deberá evaluarse según el sector de actividad, el tipo de entidad, sus dimensiones y los criterios establecidos en la normativa nacional de transposición.

En ReservaSalud, estos marcos sirven como referencias para orientar la gestión de vulnerabilidades, la seguridad durante el desarrollo, la actualización de dependencias y la respuesta ante incidentes. Su inclusión en este plan no implica que se haya determinado que el producto o la organización estén sujetos jurídicamente a estas normas.

La aplicabilidad concreta deberá verificarse cuando se conozcan las características de distribución del servicio y la naturaleza de la organización responsable.

### 2.3 AI Act

ReservaSalud contempla una funcionalidad de IA destinada a sugerir huecos para citas.

El plan de referencia del Tema 3 clasifica inicialmente esta funcionalidad como de riesgo mínimo. Esta clasificación se revisará en el Lab 3 para comprobar que resulta adecuada.

Se distinguirá entre la IA utilizada como herramienta de desarrollo y la IA que forma parte de las funcionalidades del producto.

En cualquier caso, no se introducirán datos reales de pacientes en asistentes externos sin una base y autorización adecuadas.

La clasificación de riesgo indicada es provisional y no constituye una evaluación jurídica definitiva. Antes de incorporar la funcionalidad al producto, se revisarán su finalidad prevista, el papel que desempeña la IA y las obligaciones aplicables conforme al Reglamento de IA.

## 3. Organización y roles · Lab 2

La responsabilidad de la calidad se distribuye entre el autor del cambio, el revisor asignado y el profesor, que actúa como Tech Lead.

| Actividad | Autor del cambio | Revisor asignado | Profesor (Tech Lead) |
|---|---|---|---|
| Elaborar y modificar el plan de ACS | R | C | A |
| Implementar cambios en el código | R | C | A |
| Ejecutar y revisar las pruebas | R | C | A |
| Revisar y aprobar Pull Requests | I | R | A |
| Resolver comentarios de revisión | R | C | I |
| Aprobar decisiones arquitectónicas relevantes | R | C | A |
| Supervisar el cumplimiento del plan | R | C | A |

**Leyenda:** R = Responsable de ejecutar; A = Responsable último de aprobar; C = Consultado; I = Informado.

El revisor asignado debe participar en los Pull Requests y no se aprobarán los cambios evaluados mediante una autoaprobación del autor.

La asignación de responsabilidades sobre los archivos se complementará con `CODEOWNERS` y las reglas de protección del repositorio.


## 4. Objetivos de calidad (SLI, SLO y presupuesto de error) · Lab 5

Esta sección se completará en el Lab 5.

Se definirán los indicadores de nivel de servicio (SLI), los objetivos de nivel de servicio (SLO) y el presupuesto de error de las operaciones principales.

Se prestará especial atención a la operación de reservar una cita, midiendo su disponibilidad y tiempo de respuesta.

## 5. Estándares y Definition of Done · Lab 2

### 5.1 Estándares de desarrollo

Se aplicarán los siguientes estándares:

- Utilizar Python como lenguaje de programación principal.
- Mantener un estilo de código uniforme mediante Ruff.
- Mantener la complejidad ciclomática de los métodos nuevos o refactorizados en un máximo de 10. Mientras la regla C901 no esté activada en la configuración de Ruff, se comprobará manualmente en cada Pull Request mediante `ruff check --select C901`.
- Utilizar mensajes de commit siguiendo Conventional Commits.
- Realizar los cambios mediante ramas y Pull Requests.
- Mantener actualizada la documentación técnica.
- Evitar introducir secretos, credenciales o datos personales en el repositorio.
- Mantener las responsabilidades del código separadas para facilitar su mantenimiento y prueba.

### 5.2 Definition of Done

Un cambio se considerará terminado cuando cumpla las siguientes condiciones:

1. El cambio está implementado y revisado por su autor.
2. Existe un Issue relacionado con el trabajo cuando corresponda.
3. El commit utiliza el formato Conventional Commits.
4. El Pull Request incluye una descripción clara y la plantilla correspondiente.
5. Los controles automáticos aplicables se ejecutan correctamente.
6. Las pruebas de caracterización y las demás pruebas aplicables están en verde.
7. No se introducen vulnerabilidades o incumplimientos de calidad que superen los umbrales establecidos.
8. Los comentarios del revisor han sido respondidos y resueltos.
9. La documentación se actualiza cuando el cambio afecta al diseño, comportamiento o funcionamiento del sistema.
10. Los cambios se integran mediante Pull Request aprobado.
11. Se ha comprobado que los métodos nuevos o refactorizados no superan una complejidad ciclomática de 10, mediante la comprobación manual de C901 en el Pull Request.

La verificación del resultado será independiente de la herramienta utilizada para producir el cambio.

## 6. Estrategia de pruebas · Lab 2 (inicio) y Lab 3

La estrategia seguirá una pirámide de pruebas, dando prioridad a las pruebas rápidas y aisladas y manteniendo un conjunto más reducido de pruebas de extremo a extremo.

### 6.1 Pirámide de pruebas prevista

| Nivel | Tipo de prueba | Objetivo |
|---|---|---|
| Base | Pruebas unitarias | Comprobar de forma aislada las reglas del dominio y los casos de uso, utilizando dobles para sustituir las dependencias externas. |
| Intermedio | Pruebas de integración | Verificar la interacción entre los componentes, la persistencia y los adaptadores. |
| Superior | Pruebas de extremo a extremo | Comprobar los flujos principales de la API desde el punto de vista del usuario. |

### 6.2 Pruebas de caracterización

Antes de realizar cambios estructurales importantes se fijará el comportamiento actual del sistema mediante pruebas de caracterización.

Estas pruebas comprobarán tanto las respuestas HTTP como los efectos secundarios relevantes, por ejemplo, el envío de notificaciones.

Se utilizarán pytest y datos ficticios, evitando que una prueba dependa de los datos o del resultado de otra.

Las pruebas cubrirán, como mínimo, las operaciones principales de reserva, cancelación e historial, incluyendo los casos de error y los límites de las reglas de negocio.

### 6.3 Pruebas temporales y dependencias externas

Las reglas que dependen de la fecha y hora actuales deberán poder probarse sin depender del reloj real del sistema.

El caso de uso `CancelarCita` se comprobará mediante pruebas unitarias que cubran los escenarios relevantes: cancelación permitida con más de 24 horas de antelación, cancelación exactamente en el límite de 24 horas, cancelación no permitida por proximidad de la cita, cita inexistente, cita pasada y cita ya cancelada.

Se utilizarán dobles de prueba para sustituir dependencias externas como PostgreSQL, SMTP y el reloj del sistema, permitiendo ejecutar pruebas unitarias aisladas y reproducibles.

### 6.4 Pruebas adicionales

Se incorporarán progresivamente:

- Partición de equivalencia.
- Análisis de valores límite.
- Pruebas de regresión.
- Pruebas de integración con servicios de prueba o contenedores cuando corresponda.
- Medición de cobertura.
- Pruebas de mutación.

La estrategia detallada, los umbrales de cobertura y las pruebas adicionales se completarán en el Lab 3.

## 7. Quality Gates · Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

Un Quality Gate es un punto de control que establece un criterio, un umbral, una acción, un responsable y una evidencia.

Durante el Lab 2 se implantaron los gates G0–G3. Los controles de arquitectura mediante import-linter están configurados tanto en pre-commit como en el workflow de G1. Los gates G4–G6 quedan planificados para los laboratorios posteriores.

| Gate | Criterio | Umbral | Acción | Responsable | Evidencia |
|---|---|---|---|---|---|
| G0 · Antes del commit · Implantado | Estilo, formato, integridad de archivos, detección de secretos y contratos de arquitectura. | Ruff check y format, controles de pre-commit, Gitleaks e import-linter sin errores. | Hard: bloquear el commit si falla un hook. | Autor del cambio. | `.pre-commit-config.yaml`; E12a (Gitleaks) y E12b (import-linter), integradas en el repositorio mediante PR #24. |
| G1 · Pull Request · Implantado | Build, estilo, arquitectura, pruebas, SAST y análisis de dependencias. | Build, Ruff, import-linter y pytest correctos; Semgrep sin hallazgos (`--error`); Trivy sin vulnerabilidades HIGH o CRITICAL con corrección disponible (`ignore-unfixed: true`). | Hard: bloquear la integración si falla cualquiera de los checks obligatorios. | Autor y revisor. | Checks `G1 · Build, estilo, arquitectura y pruebas`, `G1 · SAST (Semgrep)` y `G1 · SCA (Trivy)`; E13a, E13b y E14a, integradas en el repositorio mediante PR #24. |
| G2 · Calidad del código · Implantado | Calidad del código nuevo mediante Clean as You Code. | Quality Gate Sonar way: sin issues nuevos; Security Hotspots nuevos revisados; cobertura del código nuevo ≥ 80 % y duplicación ≤ 3 %. | Hard: no integrar si no se supera el Quality Gate. | Autor y responsable de calidad. | Check `G2 · SonarQube Cloud (Sonar way)`, configurado para esperar el veredicto del Quality Gate hasta 300 segundos. |
| G3 · Revisión de código · Implantado | Aprobación de un propietario del código. | Al menos una aprobación válida de un Code Owner distinto del autor. | Hard: impedir la integración sin aprobación. | Revisor asignado y propietario del código. | `.github/CODEOWNERS` y ruleset de GitHub con aprobación obligatoria; E14b y E14c (PR #23). |
| G4 · Planificado (Lab 4) | Control de despliegue y gestión de cambios. | Se definirán los criterios de aceptación y verificación del despliegue en el Lab 4. | Pendiente de definición en el Lab 4. | Equipo de desarrollo y responsable de despliegue. | Evidencias del proceso de despliegue. |
| G5 · Planificado (Lab 3) | Verificación de la calidad de las pruebas. | Se definirán los umbrales de pruebas y cobertura en el Lab 3. | Pendiente de definición en el Lab 3. | Autor del cambio y responsable de pruebas. | Resultados de pruebas y métricas de calidad. |
| G6 · Planificado (Lab 5) | Objetivos de nivel de servicio y fiabilidad. | Se definirán los SLI y SLO en el Lab 5. | Pendiente de definición en el Lab 5. | Equipo de desarrollo y responsable de calidad. | Métricas de servicio e informes de observabilidad. |

Los gates G0–G3 quedaron implantados durante el Lab 2 y sus controles están configurados en el repositorio. Las evidencias de las pruebas de fuego E12a, E12b y E14a están integradas en el repositorio mediante PR #24. Los umbrales y acciones de G4–G6 siguen siendo provisionales y deberán concretarse en sus respectivos laboratorios antes de considerarse implantados.


## 8. Seguridad y cadena de suministro · Lab 2 y Lab 4

La seguridad se comprobará durante el desarrollo y la integración de los cambios, aplicando controles preventivos y análisis automatizados para reducir el riesgo de introducir vulnerabilidades.

### 8.1 Controles previstos

Se utilizarán los siguientes controles:

- **Gitleaks (G0):** detección de secretos y credenciales antes de confirmar cambios mediante pre-commit.
- **Semgrep (G1):** análisis estático de seguridad (SAST) para detectar patrones vulnerables en el código. Se incluirán reglas propias para evitar la construcción insegura de consultas SQL.
- **Trivy (G1):** análisis de vulnerabilidades en dependencias y componentes (SCA), prestando especial atención a las vulnerabilidades altas y críticas con corrección disponible.
- **Dependabot:** seguimiento de vulnerabilidades conocidas en dependencias y propuesta de actualizaciones de seguridad.
- **SonarQube Cloud (G2):** análisis de calidad y seguridad del código nuevo mediante el quality gate Sonar way.
- **Revisión de Pull Requests (G3):** comprobación de los cambios por un revisor y aprobación de un propietario del código.
- **Protección de datos:** utilización exclusiva de datos ficticios en pruebas, capturas y consultas a asistentes de IA. No se introducirán datos reales de pacientes en herramientas externas.

Se prestará especial atención a las consultas SQL, la validación de entradas, la gestión de secretos y la protección de los datos de los pacientes. La corrección de la inyección SQL identificada en la operación de historial se mantendrá protegida mediante pruebas de regresión y una regla propia de Semgrep.

### 8.2 Plazos de corrección

Los plazos de corrección establecidos en el plan de referencia son:

| Severidad | Plazo máximo de corrección |
|---|---|
| Crítica | 48 horas |
| Alta | 7 días |

Los plazos para otras severidades deberán concretarse en una revisión posterior del plan.

Las vulnerabilidades no deben permanecer abiertas más allá de los plazos establecidos. Los hallazgos deberán documentarse, asignarse a un responsable y corregirse mediante cambios revisados.

Cuando una vulnerabilidad no pueda corregirse dentro del plazo, deberá documentarse la justificación, el riesgo aceptado y las medidas compensatorias hasta su resolución.

## 9. Despliegue y gestión de cambios · Lab 4

Esta sección se completará en el Lab 4.

Se documentará el proceso de despliegue, la gestión de versiones, la aprobación de cambios y los mecanismos de recuperación ante errores.

## 10. Observabilidad e incidentes · Lab 5

Esta sección se completará en el Lab 5.

Se definirán los mecanismos de observabilidad, registro de eventos, seguimiento de incidencias y respuesta ante problemas de funcionamiento.

## 11. Fiabilidad y resiliencia · Lab 5

Esta sección se completará en el Lab 5.

Se establecerán los mecanismos necesarios para mejorar la disponibilidad, tolerancia a fallos y recuperación del servicio.

## 12. Métricas e informes · Lab 2 (línea base) y Lab 5

### 12.1 Línea base inicial

Los siguientes valores corresponden al diagnóstico realizado en la Parte C.

| Métrica | Línea base (Lab 2) | Objetivo o referencia | v1.0.0 |
|---|---:|---|---|
| Lines of Code | 431 líneas | Métrica de tamaño, sin umbral de aceptación propio. | 408 NCLOC. |
| Maintainability Rating | A | Mantener la calificación A. | A. |
| Maintainability Issues | 10 | Evitar introducir nuevas incidencias de mantenibilidad. | 1 Code Smell. |
| Technical Debt | 89 minutos (1 h 29 min) | Reducir la deuda técnica. | 5 minutos. |
| Technical Debt Ratio | 0,7 % | ≤ 5 % en código nuevo. | 0,0 %. |
| Security Issues (dashboard inicial C.1) | 0 | Contrastar con los resultados del análisis detallado de seguridad. | |
| Vulnerabilidades detectadas (análisis detallado E4) | 7, incluida una vulnerabilidad Blocker por inyección SQL. | 0 vulnerabilidades altas o críticas abiertas fuera del plazo establecido en la sección 8. | 0 (SonarQube Cloud). |
| Security Review Rating | A | Mantener la revisión de seguridad. | A. |
| Security Rating | — | Mejorar la calificación de seguridad. | A. |
| Security Hotspots | Sin recuento visible en el dashboard. | Revisar los hotspots detectados. | 0. |
| Duplications | Sin datos disponibles. | ≤ 3 % en código nuevo según Sonar way. | 0,0 %. |
| Complejidad ciclomática de `reservar` (implementación de la línea base) | 13 | ≤ 10 para métodos nuevos o refactorizados. | No comparable: método sustituido durante la refactorización. |
| Complejidad ciclomática de `cancelar` (implementación de la línea base) | 5 | Mantener métodos comprensibles y verificables. | No comparable: caso de uso sustituido por `CancelarCita` durante la refactorización. |
| Complejidad ciclomática máxima (V(G)) | — | ≤ 10 para métodos nuevos o refactorizados. | 8 (`validar_solicitud`; 9 funciones analizadas por Ruff). |
| Pruebas automatizadas recopiladas | — | Mantener las pruebas de caracterización y unitarias. | 42 (31 de caracterización y 11 unitarias; `pytest --collect-only -q`). |
| Hotspot de mantenimiento (complejidad × cambios) | `servicio_citas.py`: indicador 240. | Reducir su complejidad y frecuencia de cambios mediante refactorización. | Archivo eliminado en la refactorización. |
| Concentración de cambios | Marta Ruiz: 80 %; Óscar Lema: 20 %. | Reducir la dependencia del conocimiento de una sola persona. | No recalculado para la versión actual. |

El dashboard inicial de SonarQube consultado en la Parte C.1 mostraba 0 Security Issues. Sin embargo, el análisis detallado posterior de la Parte E4 identificó 7 vulnerabilidades, incluida una vulnerabilidad Blocker por inyección SQL en la operación de historial. Se conservan ambos resultados porque corresponden a evidencias de análisis diferentes; el valor inicial no debe interpretarse como ausencia de vulnerabilidades en el diagnóstico completo.

La calificación de mantenibilidad A y el ratio de deuda técnica del 0,7 % no representan por sí solos todos los riesgos del sistema. La complejidad de algunos métodos, las dependencias externas y la concentración de conocimiento requieren controles adicionales.

### 12.2 Informes

Los resultados de las herramientas de análisis, las pruebas y las revisiones se conservarán como evidencias en el repositorio.

El análisis de SonarQube Cloud ejecutado sobre `main` después de integrar la PR #25 superó el Quality Gate Sonar way (ejecución de GitHub Actions `48117369543`, del 8 de diciembre de 2026). En la regla `secrets:S6698`, las tres incidencias revisadas en `compose.yaml`, `src/citas_api/api/app.py` y `src/citas_api/servicio_citas.py` figuran como `Fixed` en SonarCloud.

El análisis de SonarQube Cloud ejecutado sobre `main` después de integrar la PR #26 corresponde al commit `4cb243b8f26d181aa7f612eadc4af07654c07e45` (8 de diciembre de 2026, 22:41:33 UTC). El Quality Gate Sonar way finalizó con resultado `OK`. Las métricas registradas fueron: 408 líneas de código (NCLOC), calificación de mantenibilidad A, 1 Code Smell, 5 minutos de deuda técnica (ratio 0,0 %), 0 bugs, 0 vulnerabilidades, Security Rating A, Security Review Rating A, 0 Security Hotspots, duplicación 0,0 % y cobertura 98,6 %. Estos valores corresponden al análisis de ese commit y pueden consultarse en [el panel de ReservaSalud en SonarQube Cloud](https://sonarcloud.io/dashboard?id=matteoconcio_reservasalud).


La credencial PostgreSQL se rotó en el entorno local mediante actualización de la contraseña del rol y se verificó una conexión autenticada con la nueva credencial. Se actualizó `.env` (excluido de Git) y `compose.yaml` pasó a exigir `POSTGRES_PASSWORD` y `DATABASE_URL` mediante variables de entorno, sin valores literales. La API se recreó y respondió correctamente en `/docs`. La suite local pasó con 42 pruebas y los 10 hooks de pre-commit finalizaron correctamente. La validación posterior en CI quedó registrada en E14d: el workflow `Calidad` (ejecución [48136171520](https://github.com/matteoconcio/reservasalud/actions/runs/48136171520)) finalizó con resultado `success` en el commit `5efe354`, con los cuatro jobs de G1 y G2 superados.

En el Lab 5 se ampliará esta sección con las métricas de servicio y los informes de observabilidad.

## 13. Riesgos · Lab 2

| ID | Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|---|
| R-1 | Concentración histórica del conocimiento y de los cambios en una sola persona. | Alta | Alto | Mantener documentación técnica, revisiones cruzadas y distribución del conocimiento mediante Pull Requests. |
| R-2 | Regresiones durante la evolución de las operaciones de reserva y cancelación. | Alta | Alto | Mantener pruebas de caracterización y unitarias, limitar la complejidad de los métodos nuevos o refactorizados a un máximo de 10 y refactorizar progresivamente cuando sea necesario. |
| R-3 | Vulnerabilidades de seguridad en el código y en la gestión de secretos. | Alta | Alto | La retirada del secreto del código se integró mediante la PR #25 y las tres incidencias `secrets:S6698` revisadas en SonarCloud figuran como `Fixed` en `main`. La contraseña PostgreSQL se rotó y verificó en el entorno local; `.env` permanece excluido de Git y `compose.yaml` exige las credenciales mediante variables de entorno. Se eliminaron las credenciales predeterminadas del fixture y se configuró `DATABASE_URL` en el job de pruebas de CI. La suite local pasó (42 pruebas) y los 10 hooks de pre-commit finalizaron correctamente. El workflow de CI quedó validado en E14d (ejecución `48136171520`): los cuatro jobs de G1 y G2 finalizaron correctamente en el commit `5efe354`. Mantener Semgrep, Trivy, Gitleaks y la revisión de código; respetar los plazos de corrección de la sección 8. |
| R-4 | Cambios que alteren accidentalmente el comportamiento de las reservas o cancelaciones. | Media | Alto | Mantener las pruebas de caracterización y las pruebas unitarias de `CancelarCita` (42 pruebas automatizadas recopiladas) y ejecutarlas antes de integrar los cambios. |
| R-5 | Fallos en la interacción entre los adaptadores externos y los casos de uso. | Media | Medio | Mantener la separación entre dominio, aplicación y adaptadores, los puertos y los dobles de prueba; verificar los contratos mediante import-linter. |

La concentración de cambios registrada en la Parte C constituye una referencia histórica para evaluar la distribución del conocimiento. El archivo `servicio_citas.py` fue eliminado durante la refactorización y sus responsabilidades se reorganizaron en los módulos actuales. Se mantendrá la documentación técnica y la revisión cruzada para reducir la dependencia del conocimiento individual.

## 14. Mejora continua y revisión · Lab 2

El plan de ACS se revisará cuando se produzcan cambios relevantes en la arquitectura, los requisitos, las herramientas de calidad o las necesidades de seguridad.

Como mínimo, se realizará una revisión al finalizar cada laboratorio y antes de publicar una nueva versión importante del producto.

La revisión seguirá este procedimiento:

1. El autor propone los cambios al plan y justifica su necesidad.
2. El revisor asignado analiza el contenido y formula observaciones.
3. El profesor, como Tech Lead, supervisa las decisiones relevantes.
4. Los cambios se integran mediante un Pull Request que debe superar los Quality Gates aplicables y contar con las aprobaciones obligatorias.
5. La nueva versión queda registrada en la tabla de versiones.

El historial de cambios se conservará en Git, dentro del propio repositorio, mediante commits y Pull Requests.

Este documento es un plan vivo: sus secciones se ampliarán progresivamente durante los Labs 3, 4 y 5. Los criterios que todavía estén pendientes se concretarán en el laboratorio correspondiente antes de considerarse implantados.
