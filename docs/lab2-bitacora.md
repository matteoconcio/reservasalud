# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### Parte 0 · Versiones del equipo

```text
Python 3.12.3
Docker version 29.10.1, build c48360f
Docker Compose version v5.8.1
GNU Make 4.3

CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

**Versión de Compose y por qué la guía pide la 2.x o posterior:**

Tengo instalada la versión Docker Compose v5.8.1, por lo que cumplo el requisito de utilizar una versión 2.x o posterior. La guía establece ese mínimo porque Compose V2 utiliza el comando `docker compose`, integrado en Docker CLI. Además, permite gestionar aplicaciones formadas por varios contenedores mediante archivos YAML.

En este laboratorio también es importante porque el Makefile utiliza el comando `docker compose` y la opción `--wait` para esperar a que los servicios estén preparados. Estas características no están disponibles de la misma manera en Docker Compose V1.

**Por qué no aparece `oralab-26ai`:**

El contenedor `oralab-26ai` no aparece porque no tengo configurado el entorno correspondiente a la asignatura de Administración de Datos en este equipo. He comprobado la lista de contenedores y no aparece ningún contenedor con ese nombre, tampoco entre los contenedores detenidos. Por tanto, no se trata simplemente de que esté parado, sino de que ese entorno no está presente en mi instalación.

### A.7 · Política de uso de IA

**Diferencia en la nota entre copiar código de una IA declarándolo bien y dejar que un agente haga los commits, y por qué la política distingue los dos casos:**

La diferencia está en quién realiza y controla el trabajo. Si utilizo código generado por una IA y cumplo las cuatro condiciones establecidas —ejecutarlo, explicarlo, declarar su uso y adjuntar el código y el prompt—, no se aplica ningún descuento y la actividad puntúa con normalidad.

En cambio, si dejo que un agente de IA realice los commits (D2), se resta el 35 % de la nota o 3 puntos, lo que sea mayor. Esta penalización se aplica una sola vez por trabajo.

En ambos casos, la nota obtenida se multiplica posteriormente por el resultado del control de autoría. La política distingue entre utilizar la IA como herramienta de apoyo, manteniendo la responsabilidad sobre el código, y delegar en un agente la realización de los commits.


### B.3 · Reglas de negocio de reservar y cancelar

| Operación | Qué se comprueba | HTTP | Respuesta |
|---|---|---:|---|
| Reservar | Reserva válida de dermatología | 201 | Devuelve JSON con ID, profesional, especialidad e intervalo de la cita |
| Reservar | Especialidad desconocida (`traumatologia`) | 422 | `Especialidad desconocida` |
| Reservar | Nombre del paciente vacío | 422 | `Faltan datos del paciente` |
| Reservar | Teléfono con guiones | 422 | `Teléfono no válido` |
| Reservar | Teléfono de 8 cifras | 422 | `Teléfono no válido` |
| Reservar | Fecha ilegible | 422 | `Fecha no válida` |
| Reservar | Fecha en el pasado | 422 | `No se puede reservar en el pasado` |
| Reservar | Reserva en sábado | 422 | `La consulta no abre en fin de semana` |
| Reservar | Antes de la apertura (07:45) | 422 | `Fuera del horario de consulta` |
| Reservar | Inicio en minuto 10 | 422 | `Las citas empiezan cada 15 minutos` |
| Reservar | Después del horario de cierre (19:45) | 422 | `Fuera del horario de consulta` |
| Reservar | Tercer paciente para la misma especialidad y hora, sin profesionales libres | 409 | `No hay profesionales libres` |
| Reservar | Falta el campo `inicio` | 422 | Error de validación de FastAPI/Pydantic: `Field required` |
| Cancelar | Cancelación de una cita existente con más de 24 horas de antelación | 204 | Sin contenido |
| Cancelar | Cancelar una cita que ya estaba cancelada | 409 | `La cita ya estaba cancelada` |
| Cancelar | Cancelar una cita inexistente | 404 | `La cita no existe` |
| Cancelar | Cancelar una cita con menos de 24 horas de antelación | 409 | `Solo se puede cancelar con 24 horas de antelación` |

**Observaciones:**

- Las reservas válidas devuelven HTTP 201 y un JSON con el identificador de la cita, el profesional asignado, la especialidad y el intervalo horario.
- He comprobado que un mismo paciente, utilizando el mismo teléfono, puede realizar dos reservas de dermatología a la misma hora.
- Las dos reservas se asignaron a profesionales diferentes: primero al Dr. Pablo Santos y después a la Dra. Elena Vidal.
- La tercera reserva para esa misma especialidad y hora devuelve HTTP 409 porque ya no quedan profesionales libres.
- Las validaciones de los datos del paciente, teléfono, fecha, horario y disponibilidad funcionan correctamente.
- Cuando falta el campo `inicio`, FastAPI/Pydantic devuelve un error de validación con el mensaje `Field required`.
- La cancelación devuelve HTTP 204 cuando se realiza correctamente.
- Mailpit recibe las notificaciones de las reservas y también el mensaje de cancelación.
- El historial del paciente permite consultar las citas creadas y su estado.
- He comprobado que no se puede cancelar una cita con menos de 24 horas de antelación. Para ello, reservé una cita para el 2 de diciembre de 2026 a las 10:00 (ID 5) e intenté cancelarla. La API devolvió HTTP 409 con el mensaje `Solo se puede cancelar con 24 horas de antelación`.

**Regla que no he podido comprobar directamente y por qué:**

- **La cita ya ha pasado:** no se puede provocar mediante el flujo normal de la API, porque primero habría que crear una cita en el pasado y la operación `reservar` rechaza esas fechas. Según el código de `servicio_citas.py` (líneas 153–154), al intentar cancelar una cita cuyo inicio ya ha pasado, la respuesta es HTTP 409. Este caso se ha identificado revisando el código, no mediante una prueba ejecutada.

La comprobación de las reglas relacionadas con las fechas depende de `datetime.now()`, por lo que el resultado depende de la fecha y hora reales en las que se ejecuta la operación. Por ejemplo, un viernes a las 20:00 puede no haber ninguna hora de consulta disponible durante las 24 horas siguientes.

### B.4 · Mapa de componentes

```mermaid
flowchart TD
    A[Navegador o curl] --> B[main.py]
    B --> C["ServicioCitas"]
    C --> D[(PostgreSQL)]
    C --> E["Servidor SMTP (Mailpit)"]
    C --> F["Reloj del sistema"]

    linkStyle 2 stroke:red,stroke-width:3px
    linkStyle 3 stroke:red,stroke-width:3px
    linkStyle 4 stroke:red,stroke-width:3px
```

**Cuántas flechas rojas y qué significa para probar `reservar` sin Docker:**

Hay **3 flechas rojas**, que representan las dependencias externas que utiliza `ServicioCitas`:

- **PostgreSQL:** `ServicioCitas` crea el motor de conexión a la base de datos en su constructor (`__init__`).
- **Servidor SMTP (Mailpit):** utiliza `smtplib.SMTP` para enviar las notificaciones.
- **Reloj del sistema:** utiliza `datetime.now()` para comprobar las fechas y horas de las citas.

Para probar la operación `reservar` sin Docker sería necesario poder sustituir estas dependencias por versiones simuladas (*mocks*). Sin embargo, actualmente `ServicioCitas` crea directamente algunas de ellas, lo que dificulta aislar la lógica de negocio y realizar pruebas independientes.

La dependencia del reloj también afecta a las reglas de cancelación: tanto la comprobación de si una cita ya ha pasado como la restricción de las 24 horas dependen de `datetime.now()`. Por eso, para probar esos casos de forma controlada, sería conveniente poder sustituir el reloj real por uno simulado.

En mi ejecución he utilizado Docker Compose para levantar los tres servicios:

- `citas-api`: API de ReservaSalud, accesible mediante el puerto 18000.
- `postgres`: base de datos PostgreSQL, accesible mediante el puerto 15432.
- `mailpit`: recibe los correos mediante el puerto SMTP 11025 y permite visualizar los mensajes desde su interfaz web en el puerto 18025.

Los tres contenedores aparecen activos y PostgreSQL y Mailpit figuran como `healthy`.

### C.1 · Línea base de SonarQube Cloud

| Medida | Valor | Qué me dice |
|---|---|---|
| Lines of Code | 431 líneas | Es el tamaño del código analizado por SonarQube Cloud. |
| Maintainability rating y número de issues | Rating A y 10 issues de mantenibilidad | La calificación A indica una buena mantenibilidad, aunque se han detectado 10 incidencias relacionadas con ella. |
| Technical Debt | No aparece el valor en el dashboard | No puedo determinar el esfuerzo estimado necesario para corregir los problemas de mantenibilidad con los datos visibles. |
| Technical Debt Ratio | No aparece el valor en el dashboard | No se muestra el porcentaje que representa la deuda técnica respecto al esfuerzo total de desarrollo. |
| Security issues y Security Hotspots | 0 Security issues; Security Hotspots sin datos visibles. Security review rating A | No aparecen vulnerabilidades de seguridad detectadas. La revisión de seguridad tiene una calificación A, pero no se muestra un recuento de hotspots. |
| Duplications | Sin datos disponibles | SonarQube Cloud todavía no muestra información sobre el porcentaje o número de líneas duplicadas. |

### C.2 · Complejidad ciclomática

**Complejidad ciclomática del método `cancelar`:**

El método contiene 4 decisiones (`if`):

1. Comprobar si la cita existe (`fila is None`).
2. Comprobar si la cita ya está cancelada (`fila.estado != "activa"`).
3. Comprobar si la fecha de la cita ya ha pasado (`fila.inicio < datetime.now()`).
4. Comprobar si faltan menos de 24 horas para la cita.

No se cuentan las instrucciones `with` ni los `raise`, ya que estos últimos son consecuencias de las condiciones `if`.

Por tanto, P = 4.

Aplicando la fórmula V(G) = P + 1:

**V(G) = 4 + 1 = 5**

La complejidad ciclomática del método `cancelar` es **5**, por lo que tiene cinco caminos independientes de ejecución.

**1. Número mínimo de pruebas para `cancelar`:**

Como V(G) = 5, se necesitan como mínimo **5 pruebas** para cubrir los cinco caminos independientes del método.

**2. Pruebas que se pueden escribir sin controlar el reloj:**

De los cinco caminos, hay **2 pruebas que no dependen del reloj del sistema**:

- **Cita inexistente:** se utiliza un identificador que no exista en la base de datos. La API devuelve HTTP 404.
- **Cita ya cancelada:** se utiliza una cita cuyo estado sea `cancelada`. La API devuelve HTTP 409.

Los otros tres caminos dependen de `datetime.now()`:

- **Cita ya pasada:** hay que comprobar que la fecha de inicio sea anterior al momento actual.
- **Menos de 24 horas:** hay que comprobar que falten menos de 24 horas para el inicio de la cita.
- **Cancelación correcta:** la cita debe estar activa y faltar al menos 24 horas para su inicio.

Por tanto, sin controlar o simular el reloj, puedo escribir directamente **2 de las 5 pruebas** sin depender de condiciones temporales. Para probar de forma determinista los otros tres caminos sería conveniente controlar el reloj mediante una simulación.

**3. Complejidad ciclomática de `reservar` según Ruff:**

El valor indicado por Ruff para el método `reservar` es **13**, por encima del valor por defecto de 10.

**4. Umbral de complejidad propuesto para el código nuevo:**

Propongo mantener la complejidad ciclomática de cada método nuevo en un máximo de **10**, siguiendo el umbral por defecto de Ruff.

El método `reservar` tiene un valor de 13, por lo que supera ese límite. Esto indica que concentra demasiadas decisiones y caminos de ejecución en un único método. Para mejorar su mantenibilidad, sería conveniente dividir parte de su lógica en métodos auxiliares más pequeños, facilitando las pruebas, la comprensión y las modificaciones futuras.

### C.3 · Hotspots y bus factor

**Tabla de hotspots:**

| Archivo | Número de cambios | Suma de V(G) | Cambios × V(G) |
|---|---:|---:|---:|
| `src/citas_api/servicio_citas.py` | 10 | 24 | 240 |
| `src/citas_api/main.py` | 3 | 5 | 15 |

La suma de complejidad ciclomática de `servicio_citas.py` es 24, teniendo en cuenta sus métodos: `__init__` (1), `crear_tablas` (3), `reservar` (13), `cancelar` (5) e `historial` (2).

En `main.py`, la suma es 5: `salud` (1), `especialidades` (1), `reservar` (1), `cancelar` (1) e `historial` (1).

**Archivo hotspot:**

El archivo `servicio_citas.py` es el principal hotspot, con un indicador de 240 frente a los 15 de `main.py`. La diferencia es de 225 puntos y su indicador es **16 veces superior**.

Esto se debe a que `servicio_citas.py` combina una complejidad ciclomática elevada con una frecuencia de modificación alta. Por ello, requiere especial atención durante la refactorización.

**Bus factor y concentración de cambios:**

Según `git shortlog`, de los 10 commits que han modificado `servicio_citas.py`:

- Marta Ruiz: 8 commits (80 %).
- Óscar Lema: 2 commits (20 %).

El 80 % de los cambios corresponde a Marta Ruiz y el 20 % a Óscar Lema. Esto indica una concentración importante del conocimiento del archivo en una sola persona. El enunciado señala que la única persona que entiende el servicio está a punto de marcharse a otra empresa. No se especifica quién es, pero si esa persona es Marta Ruiz, como sugiere que haya realizado el 80 % de los cambios, su marcha supondría un riesgo elevado para el proyecto: el equipo podría perder gran parte del conocimiento necesario para mantener y modificar el componente más complejo del sistema.

**Uso de Conventional Commits:**

En el historial de 15 mensajes mostrado por `git log --oneline lab2-inicio`, he identificado 4 mensajes que siguen el formato Conventional Commits:

- `chore: punto de partida del Lab 2`
- `feat(dominio): módulo agenda para la refactorización`
- `docs: README`
- `fix: cardiología dura 45 minutos`

Por tanto, **4 de los 15 mensajes (26,7 %)** siguen este formato. Los otros 11 no siguen claramente la convención.

### C.4 · Ratio de deuda técnica

**1. Pregunta**

¿Qué proporción del coste de escribir `citas-api` habría que invertir para eliminar su deuda técnica y qué calificación le corresponde?

**2. Datos**

Los datos obtenidos de la evidencia E4 de SonarQube Cloud son:

- L = 431 líneas de código (`ncloc`).
- D = 89 minutos de deuda técnica (`sqale_index`).
- c = 30 minutos por línea de código.

La deuda técnica de 89 minutos equivale a 1 hora y 29 minutos.

**3. Fórmula**

La fórmula para calcular el ratio de deuda técnica es:

Ratio = D / (c × L)

El resultado no tiene unidades, porque se dividen minutos de deuda técnica entre minutos estimados de desarrollo.

**4. Sustitución**

Sustituyendo los valores obtenidos:

Ratio = 89 min / (30 min/línea × 431 líneas)

Ratio = 89 / 12 930

Ratio = 0,006883

Expresado en porcentaje:

**Ratio = 0,6883 % ≈ 0,7 %**

**5. Comprobación de sentido**

Si la deuda técnica fuese cero, el ratio sería del 0 %. Si la deuda técnica igualase el coste estimado de escribir todo el código, el ratio sería del 100 %.

En este caso, el resultado es aproximadamente 0,7 %, que coincide, redondeado, con el valor `sqale_debt_ratio` de SonarQube Cloud mostrado en la evidencia E4.

**6. Interpretación y decisión**

Según la escala de la guía, un ratio inferior o igual al 5 % corresponde a una calificación **A**. Por tanto, ReservaSalud 0.9 obtiene una A en mantenibilidad según este indicador.

Sin embargo, esta calificación no refleja completamente el miedo del equipo a modificar el código. El ratio de deuda técnica de SonarQube se basa en el tiempo estimado para corregir problemas de mantenibilidad (*code smells*), pero no mide todos los riesgos del diseño ni del mantenimiento.

En la C.2 hemos visto que `reservar` tiene una complejidad ciclomática de 13, superior al umbral de 10 de Ruff. En la C.3 hemos identificado `servicio_citas.py` como principal hotspot, con un indicador de 240, y hemos observado que Marta Ruiz concentra el 80 % de sus cambios.

Además, el servicio depende directamente de tres elementos externos: PostgreSQL, SMTP y el reloj del sistema. Estas dependencias dificultan las pruebas aisladas y aumentan el riesgo de modificar el código.

Por tanto, aunque SonarQube asigna una A y estima una deuda técnica reducida de 89 minutos, esa calificación no significa que el código sea fácil ni seguro de modificar. El ratio no refleja por sí solo la complejidad ciclomática, las dependencias externas ni la concentración del conocimiento en una persona.

**Conclusión:** la calificación A no representa completamente la situación real del proyecto. El equipo tiene motivos para ser prudente al modificar el servicio, aunque la deuda técnica estimada por SonarQube sea baja.


### C.5 · Análisis de la vulnerabilidad SQL Injection

**1. Pruebas realizadas y resultados**

He probado el endpoint `GET /pacientes/{telefono}/citas` utilizando un teléfono normal y después un valor manipulado que cierra la comilla de la consulta y añade una condición siempre verdadera.

Con el teléfono normal, la API devolvió **2 citas**. Al utilizar el valor manipulado, devolvió **5 citas correspondientes a 3 teléfonos distintos**, incluida una cita cancelada.

Esto confirma que la consulta no limita los resultados al teléfono solicitado y que es posible acceder a información de otros pacientes mediante una inyección SQL.

**2. Detección mediante SonarQube Cloud**

SonarQube detectó la vulnerabilidad en `ServicioCitas.historial()` con el issue `SQL Injection via HTTP request in ServicioCitas.historial()`.

La regla que identifica el problema es **`pythonsecurity:S3649`**. SonarQube la clasifica en la categoría **Security**, con severidad **Blocker**.

El análisis identifica que el parámetro `telefono`, recibido mediante la petición HTTP, llega hasta la consulta SQL del método `historial()` sin estar parametrizado. De esta manera, detecta el recorrido del dato desde su entrada en la aplicación hasta su utilización vulnerable.

**3. Severidad y justificación**

He elegido una severidad **High (alta)** para esta vulnerabilidad. La puntuación obtenida en la calculadora CVSS es **7,5**, utilizando las siguientes métricas:

- **AV:N (Network):** se puede explotar mediante una petición HTTP a la API.
- **AC:L (Low):** no requiere condiciones especiales para realizar el ataque.
- **PR:N (None):** no es necesario autenticarse ni disponer de permisos previos.
- **UI:N (None):** no necesita la intervención de otro usuario.
- **S:U (Unchanged):** el impacto se mantiene dentro del mismo ámbito de seguridad.
- **C:H (High):** el impacto sobre la confidencialidad es alto, porque se puede acceder a las citas de distintos pacientes.
- **I:N (None) y A:N (None):** no se ha demostrado que el ataque permita modificar datos o interrumpir el servicio.

Considero adecuada la severidad alta porque permite acceder sin autenticación a información médica de todos los pacientes. Según el plan de ReservaSalud, el plazo máximo de corrección para una vulnerabilidad alta es de **7 días**.

**4. Relación con la deuda técnica de C.4**

En la C.4, SonarQube asignó al proyecto una calificación A en mantenibilidad y un ratio de deuda técnica del 0,7 %. Sin embargo, esta valoración no garantiza que el código sea seguro.

La deuda técnica mide principalmente el esfuerzo estimado para corregir problemas de mantenibilidad, mientras que las vulnerabilidades de seguridad evalúan riesgos diferentes. Este caso demuestra que un proyecto puede tener una buena calificación de mantenibilidad y, al mismo tiempo, presentar una vulnerabilidad grave que expone información médica de sus pacientes.

**5. Otro hallazgo de seguridad**

SonarQube también detectó en la línea base que las credenciales de PostgreSQL (`reservasalud:reservasalud`) estaban escritas directamente en la URL de conexión por defecto, en `servicio_citas.py`. Este hallazgo se resolvió posteriormente: se retiraron los valores literales de la configuración, se rotó la contraseña del rol PostgreSQL en el entorno local y se verificó la autenticación con la nueva credencial. La resolución y su validación final se documentan en el cierre de seguridad de este laboratorio y en la evidencia E15.

### E14a · Dos defensas frente a la inyección SQL

La evidencia E14a documenta una prueba de fuego en G1 sobre la construcción de consultas SQL mediante cadenas. El mismo problema queda detectado por dos controles independientes:

- **Análisis estático (Semgrep):** la regla `semgrep.sql-construida-con-cadenas` detecta el patrón de SQL construido mediante cadenas y hace fallar el check SAST.
- **Prueba dinámica (pytest):** `test_historial_no_es_vulnerable_a_inyeccion_sql` envía un identificador manipulado (`x' OR '1'='1`) al endpoint del historial. La prueba esperaba una lista vacía, pero recibió una cita, por lo que falla y evidencia el comportamiento vulnerable.

En esa ejecución, 41 pruebas pasaron y esta prueba de seguridad falló. Trivy terminó correctamente y SonarQube se omitió al fallar G1. Por tanto, Semgrep y la prueba dinámica detectaron el mismo problema desde perspectivas diferentes: análisis estático del código y comprobación del comportamiento observable.

Evidencia: `docs/evidencias/lab2/E14a_20261208T120427Z.txt`. Commit probado: `bd00d02`; ejecución de GitHub Actions: `48054531764`.

## Sesión 2 (Partes D a F)

### E.2 · Incidencia identificada: solapamiento de citas de cardiología

Se ha identificado que la API permite reservar dos citas de cardiología para el mismo profesional a las 10:00 y a las 10:15. Como la duración de una cita de cardiología es de 45 minutos, ambos intervalos se solapan.

La prueba de caracterización `test_cardiologia_10_00_y_10_15`, en `tests/caracterizacion/test_reservar.py`, reproduce el comportamiento: las dos reservas se aceptan y se asignan a la misma profesional.

La incidencia se ha registrado en GitHub como [Issue #9](https://github.com/matteoconcio/reservasalud/issues/9). La corrección queda pendiente para una tarea posterior; no se modifica la implementación durante este laboratorio.

### E.3 · Particiones de equivalencia y valores límite

**1. Clases de equivalencia**

| Clase de equivalencia de la hora de inicio | ¿Válida o no válida? | Representante elegido |
|---|---|---|
| Antes de la apertura | No válida | 07:45 |
| Dentro del horario, en múltiplos de 15 minutos | Válida | 10:00 |
| Después del último inicio permitido | No válida | 19:45 |
| Minuto que no es múltiplo de 15 | No válida | 10:05 |
| Sábado o domingo | No válida | Sábado a las 10:00 |

**2. Valores límite**

| Límite | Valor justo debajo | Valor en el límite | Valor justo encima |
|---|---|---|---|
| Apertura (08:00), con paso de 15 min | 07:45 — No válida | 08:00 — Válida | 08:15 — Válida |
| Último inicio (19:30), con paso de 15 min | 19:15 — Válida | 19:30 — Válida | 19:45 — No válida |

**3. Interpretación**

Los límites de apertura y último inicio permitido son válidos porque la condición del código utiliza los operadores `<` y `>`. Por tanto, solo se rechazan las horas anteriores a las 08:00 y posteriores a las 19:30.

Para analizar los límites se utilizan días laborables y horas en intervalos de 15 minutos, evitando mezclar estas condiciones con las validaciones de fin de semana y minutos.

**4. Caso especial: cardiología a las 19:30**

La API acepta una cita de cardiología que comienza a las 19:30 y devuelve como hora de finalización las 20:15. Esto ocurre porque solo comprueba que la hora de inicio esté dentro del horario permitido, sin tener en cuenta la duración completa de la cita. Por tanto, la consulta puede terminar atendiendo después de su hora límite de cierre (19:30).

**Prueba de cancelación con menos de 24 horas**

No he incluido una prueba automatizada de este caso porque depende de la hora actual del sistema (`datetime.now()`). Para reproducirlo de forma determinista sería necesario controlar o simular el reloj. El código contempla esta restricción y devuelve HTTP 409 con el mensaje `Solo se puede cancelar con 24 horas de antelación`.


## Sesión 3 (Partes G y H)

### G.2 · Flechas rojas convertidas en puertos

Las tres dependencias externas identificadas como flechas rojas en el mapa de la Parte B se han convertido en puertos definidos en `dominio/puertos.py`. De esta forma, los casos de uso dependen de abstracciones y no de implementaciones concretas.

| Flecha roja (B.4) | Puerto (`dominio/puertos.py`) | Adaptador real (`adaptadores/`) | Doble en las pruebas (`tests/unit/dobles.py`) |
| ----------------- | ----------------------------- | ------------------------------- | --------------------------------------------- |
| PostgreSQL | `RepositorioCitas` | `RepositorioCitasSQL` (`repositorio_sql.py`) | `RepositorioEnMemoria` |
| SMTP (Mailpit) | `Notificador` | `NotificadorSMTP` (`notificador_smtp.py`) | `NotificadorEspia` |
| Reloj del sistema | `Reloj` | `RelojSistema` (`reloj_sistema.py`) | `RelojFijo` |

**¿Por qué el reloj es un puerto y no una simple llamada a `datetime.now()`?**

El reloj es una dependencia externa porque proporciona información temporal que los casos de uso no controlan. Si se utiliza directamente `datetime.now()`, las pruebas dependen de la hora real del sistema y no pueden controlar con precisión el instante en el que se ejecuta una operación.

Esto suponía un problema en la Parte E al probar la regla de cancelación con 24 horas de antelación: dependíamos del momento real de ejecución y no podíamos fijar de forma determinista el instante límite.

Al convertir el reloj en un puerto e inyectar `RelojFijo` en las pruebas, podemos establecer una fecha y hora conocidas. Así, en `test_limite_de_24_horas` se comprueban de forma reproducible los casos de 24 horas y 1 minuto, exactamente 24 horas y 23 horas y 59 minutos, sin depender del reloj real.

El reloj, la base de datos y el servicio SMTP tienen algo en común: son recursos externos que el dominio no controla. Por eso se representan mediante puertos, permitiendo sustituir sus implementaciones reales por dobles durante las pruebas y manteniendo el aislamiento del dominio.

### G.8 · Medición de las suites

### Resultados E10a · Medición con Docker arrancado

Se realizaron cinco ejecuciones de cada suite.

| Suite | Pruebas | Tiempo medio | Tiempo por prueba |
|---|---:|---:|---:|
| Caracterización | 31 | 2,441 s | 78,7 ms |
| Unitaria | 11 | 0,017 s | 1,6 ms |

Evidencia: `E10a_20261202T143619Z.txt`.

### Resultados E10b · Pruebas con Docker parado

Se detuvieron los tres contenedores y se ejecutaron exclusivamente las pruebas unitarias.

- Contenedores activos: ninguno.
- Pruebas ejecutadas: 11.
- Resultado: `11 passed, 31 deselected`.
- Tiempo: 0,45 s.
- Código de salida: 0.

Evidencia: `E10b_20261202T143949Z.txt`.

### Cálculo del rendimiento

Datos utilizados:

- N = 400
- f = 0,9
- tc = 78,7 ms
- tu = 1,6 ms

**Tiempo de la estrategia tradicional:**

Ttodas = N × tc = 400 × 78,7 = 31.480 ms.

**Tiempo de la estrategia piramidal:**

Tpirámide = f × N × tu + (1 − f) × N × tc

Tpirámide = 0,9 × 400 × 1,6 + 0,1 × 400 × 78,7

Tpirámide = 576 + 3.148 = 3.724 ms.

**Cociente:**

31.480 / 3.724 = 8,45.

La estrategia piramidal resulta aproximadamente 8,45 veces más rápida según este modelo.

**Comprobación de sentido:**

Se cumple que:

1 < 8,45 < 78,7 / 1,6 ≈ 49,2.

El cociente obtenido está entre 1 y la relación entre el coste de una prueba de caracterización y una unitaria, por lo que el resultado es coherente.

Además, si f = 0, no se ejecutaría ninguna prueba unitaria y ambas fórmulas darían el mismo resultado: N × tc.

### G.8 · Reflexión

### ¿Tu suite unitaria cumple la RC-3 del plan?

Sí. Se han probado los cinco caminos de cancelación sin utilizar el reloj real:

1. **La cita no existe:** se lanza `CitaNoEncontrada`.
2. **La cita ya estaba cancelada:** se lanza `OperacionNoPermitida`.
3. **La cita ya ha pasado:** se lanza `OperacionNoPermitida`.
4. **Quedan menos de 24 horas:** se lanza `OperacionNoPermitida`.
5. **Cancelación correcta:** cambia el estado de la cita y el Spy registra el SMS con el asunto «Cita cancelada».

### ¿La prueba de las 24 horas es determinista ahora?

Sí. Se inyecta un `RelojFijo` en los casos de uso. Para cancelar se utiliza un reloj distinto del empleado al reservar, calculado a partir del inicio de la cita y de una antelación exacta.

Así se prueban los límites de 24 horas y 1 minuto, 24 horas exactas y 23 horas y 59 minutos sin depender de la hora real del sistema.

En la Parte E, al depender del reloj real, no se podía controlar con precisión ese instante límite. Con la inyección de dependencias del reloj, las pruebas son ahora deterministas y reproducibles.

### H.2 · Dependencias transitivas

La prueba de fuego demuestra que las restricciones arquitectónicas deben comprobarse teniendo en cuenta las dependencias transitivas. Aunque no se modificó ningún archivo de la capa de aplicación, su contrato se rompió porque `aplicacion.citas` importa `dominio.modelos`, que pasó a depender directamente de `smtplib` y `sqlalchemy`.

Esto evidencia que una capa puede adquirir dependencias prohibidas indirectamente a través de otra capa. Por tanto, no basta con revisar las importaciones directas de cada módulo: es necesario analizar el grafo completo de dependencias. Al retirar las importaciones temporales, los tres contratos volvieron a cumplirse.

## Sesión 4 (Partes I y J)

### I.4 · Comparación de Trivy y Dependabot

Las dos herramientas contribuyen a la seguridad de las dependencias, pero actúan en momentos distintos y con objetivos complementarios.

Dependabot detecta que existen versiones actualizadas y comunica el cambio mediante pull requests. Su ventaja es el aviso proactivo: permite conocer y tramitar una actualización sin esperar a que se ejecute el pipeline de un cambio del proyecto. En este laboratorio, la PR #19 actualizó `python-multipart` de la versión 0.0.17 a la 0.0.31 y se fusionó antes de tomar la decisión recogida en la ADR-0003.

Trivy, en cambio, analiza las vulnerabilidades presentes en las dependencias de la imagen durante la ejecución del pipeline. Su ventaja es que comprueba el estado de seguridad del artefacto asociado al cambio que se está validando y puede bloquearlo mediante el gate G1.

La evidencia E13a muestra el gate G1 en rojo: Trivy detectó cuatro vulnerabilidades HIGH en `python-multipart` 0.0.17, incluida CVE-2024-53981, y el job terminó con código 1. La evidencia E13b muestra G1 y G2 en verde, con código 0. Este resultado coincide temporalmente con la actualización de Dependabot de la PR #19 y con la eliminación posterior de la dependencia. Por ello, no debe atribuirse el cambio a verde a una única de esas acciones sin aislarlas experimentalmente.

La conclusión es que Dependabot facilita conocer y aplicar actualizaciones, mientras que Trivy verifica las vulnerabilidades presentes en el artefacto durante CI. No se sustituyen: uno ayuda a mantener las dependencias actualizadas y el otro comprueba que el cambio que se pretende integrar cumple la política de seguridad.

## Cierre del Lab 2 · Seguridad y validación final

### Gestión de credenciales PostgreSQL

La revisión de seguridad identificó credenciales PostgreSQL escritas directamente en la configuración. Para resolverlo, se rotó la contraseña del rol `reservasalud` en el entorno local y se comprobó que la aplicación podía autenticarse con la nueva credencial.

La configuración local se trasladó a `.env`, que permanece excluido del repositorio. En `compose.yaml`, las variables `POSTGRES_PASSWORD` y `DATABASE_URL` pasan a ser obligatorias mediante interpolación con validación, evitando valores predeterminados con credenciales literales. Se recreó la API y se comprobó que la documentación de OpenAPI respondía correctamente en `/docs`.

También se eliminó el fallback con la contraseña antigua del fixture de caracterización. El job de pruebas de CI define su propia `DATABASE_URL` para el servicio PostgreSQL efímero de GitHub Actions; no utiliza la credencial local.

### Validación local

Después de los cambios se ejecutó la suite completa: **42 pruebas superadas** (31 de caracterización y 11 unitarias). Los **10 hooks de pre-commit** finalizaron correctamente. También se comprobó la configuración de Compose y se verificó que el archivo `.env` no se incorporaba al repositorio.

### Validación final de integración continua · E15

La evidencia E15 registra la ejecución del workflow `Calidad` de GitHub Actions:

- Ejecución: [48136171520](https://github.com/matteoconcio/reservasalud/actions/runs/48136171520).
- Evento: `pull_request`.
- Rama: `docs/plan-acs-cierre-lab2`.
- Commit validado: `5efe354c79de4688eb5f5d99f91b8dc1d99888a9`.
- Resultado global: `success`.
- G1 · Build, estilo, arquitectura y pruebas: `success`.
- G1 · SAST (Semgrep): `success`.
- G1 · SCA (Trivy): `success`.
- G2 · SonarQube Cloud (Sonar way): `success`.

Los cuatro jobs finalizaron correctamente. Con esta ejecución queda validado en CI el commit que incorpora el endurecimiento de la configuración de credenciales y de las pruebas. La rotación de la contraseña local se verificó por separado. La evidencia completa se conserva en `docs/evidencias/lab2/E15_20261208T203729Z.txt` y está enlazada desde `docs/evidencias/lab2/INDICE.md`.
\n
