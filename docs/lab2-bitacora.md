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

## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
