Herramienta: Claude (claude.ai) · Fecha: 2026-12-01 · Medio: chat, en la conversación en la que trabajo el laboratorio · Archivo revisado: src/citas_api/servicio_citas.py (etiqueta lab2-inicio)

# Revisión del PR: `src/citas_api/servicio_citas.py`

## Seguridad

**1. Línea 182 · Inyección SQL (CWE-89, OWASP A03) · Gravedad: alta**
El teléfono que llega en la URL se mete en el SQL con una f-string. Un valor como `x' OR '1'='1` cambia la consulta y devuelve las citas de todos los pacientes, que son datos de salud.
*Propuesta:* consulta parametrizada (`WHERE telefono = :t` con `{"t": tel}`), igual que el resto del archivo, y una prueba de regresión con ese valor.

**2. Líneas 31–34 · Credenciales escritas en el código (CWE-798) · Gravedad: alta**
El valor por defecto de `DATABASE_URL` contiene usuario y contraseña de PostgreSQL. Si alguien despliega sin la variable de entorno, se usan esas credenciales, y además quedan en el historial de Git.
*Propuesta:* no dar un valor por defecto con credenciales. Exigir `DATABASE_URL` y fallar al arrancar si falta. Los secretos, fuera del repositorio.

**3. Líneas 176–201 · Control de acceso (OWASP A01) · Gravedad: alta**
`historial` devuelve las citas de cualquier teléfono sin ninguna autenticación ni autorización: basta con conocer o adivinar un teléfono. Esto es independiente de la inyección.
*Propuesta:* exigir autenticación y comprobar que quien consulta es el paciente o personal autorizado. Como mínimo, documentar el riesgo en el plan.

## Diseño (SOLID)

**4. Líneas 29–201 · SRP · Gravedad: alta**
`ServicioCitas` crea el esquema, valida datos, decide la asignación de profesional, persiste, envía SMS y produce errores HTTP. Tiene seis motivos para cambiar.
*Propuesta:* separar reglas de dominio, casos de uso, repositorio y notificador.

**5. Líneas 35, 80, 131, 153, 155 y 172 · DIP · Gravedad: alta**
La clase crea sus dependencias: `create_engine`, `smtplib.SMTP` y `datetime.now()`. No se pueden sustituir en una prueba.
*Propuesta:* recibir por el constructor un repositorio, un notificador y un reloj, declarados como interfaces (`typing.Protocol`).

**6. Líneas 12, 70–87, 111 y 150–157 · Separación de capas · Gravedad: media**
La lógica de negocio lanza `fastapi.HTTPException`, así que las reglas dependen del framework web.
*Propuesta:* excepciones de dominio propias, traducidas a códigos HTTP en la capa de la API.

**7. Líneas 15 y 88–91 · OCP / dos fuentes de verdad · Gravedad: media**
La duración está en `DURACIONES` y además en un `if esp == "cardiologia"`. Si cambia una duración en el diccionario, `/especialidades` y `reservar` dejarán de coincidir.
*Propuesta:* `fin = inicio + timedelta(minutes=DURACIONES[esp])`.

**8. Líneas 122–133 y 163–174 · DRY · Gravedad: media**
La construcción y el envío del SMS están duplicados en `reservar` y `cancelar`.
*Propuesta:* un único componente `enviar(telefono, asunto, texto)`.

## Fiabilidad y corrección

**9. Líneas 99–106 · Solapamiento de citas · Gravedad: alta**
La disponibilidad solo compara el inicio exacto (`inicio = :i`). Con una cita de cardiología de 10:00 a 10:45, otra a las 10:15 se asigna al mismo profesional, y las dos se solapan.
*Propuesta:* comprobar intervalos: `inicio < :fin AND fin > :inicio`.

**10. Líneas 93–119 · Condición de carrera · Gravedad: media**
Dos peticiones simultáneas para la misma franja pueden ver las dos «0 ocupadas» e insertar las dos, porque no hay bloqueo ni restricción en la base de datos.
*Propuesta:* una restricción en la base de datos (por ejemplo, de exclusión sobre profesional e intervalo) o un bloqueo (`SELECT … FOR UPDATE`).

**11. Líneas 112–133 · Consistencia entre BD y notificación · Gravedad: media**
La cita se confirma en la base de datos al salir del `with` (línea 119) y después se envía el SMS. Si el SMTP falla, la API responde 500, pero la cita queda creada y el paciente sin aviso.
*Propuesta:* definir qué debe pasar (reintentos, cola de envíos pendientes o registrar el fallo) y devolver la cita creada con el aviso pendiente.

**12. Líneas 131–133 y 172–174 · Gestión de recursos · Gravedad: media**
Si `send_message` lanza una excepción, `s.quit()` no se ejecuta y la conexión queda abierta.
*Propuesta:* `with smtplib.SMTP(...) as s:`.

**13. Líneas 77 y 80 · Zonas horarias · Gravedad: media**
Si `inicio` llega con desfase horario (por ejemplo, `+01:00`), `fromisoformat` devuelve una fecha con zona. Al compararla con `datetime.now()`, que no la tiene, salta un `TypeError` y la respuesta es un 500.
*Propuesta:* normalizar a una zona (Europe/Madrid), rechazar o convertir las entradas con desfase, y obtener la hora de un reloj inyectado.

**14. Línea 84 · Validación incompleta · Gravedad: baja**
Se comprueban los segundos pero no los microsegundos: `10:00:00.5` se acepta.
*Propuesta:* exigir `inicio.second == 0 and inicio.microsecond == 0`.

**15. Línea 74 · Validación de teléfono débil · Gravedad: baja**
`lstrip("+")` quita todos los `+` iniciales, así que `+++600111222` se acepta y se guarda con los tres `+`. Tampoco hay límite superior de longitud.
*Propuesta:* normalizar y validar con un formato único, por ejemplo E.164 (`^\+?\d{9,15}$`).

## Pruebas

**16. Archivo completo · Capacidad para ser probado · Gravedad: alta**
No hay pruebas unitarias, y por el punto 5 ninguna regla se puede probar sin PostgreSQL y un servidor SMTP. Las reglas de 24 h y de «ya ha pasado» dependen de la hora de ejecución.
*Propuesta:* pruebas de caracterización antes de cambiar nada; después, pruebas unitarias con dobles (repositorio en memoria, notificador espía y reloj fijo).

**17. Línea 38 · Efectos en el constructor · Gravedad: media**
`__init__` ejecuta DDL (`crear_tablas`). Como `main.py` crea el servicio al importarse, importar la aplicación ya exige una base de datos.
*Propuesta:* sacar la creación del esquema del constructor (migraciones o un paso de arranque explícito).

## Estilo y mantenibilidad

**18. Líneas 67–141 · Complejidad · Gravedad: media**
`reservar` tiene una complejidad ciclomática de 13, por encima de 10.
*Propuesta:* extraer la validación a una función y la asignación de profesional a otra.

**19. Línea 79 · Ruff B904 · Gravedad: baja**
Se relanza la excepción sin `from`, y se pierde la causa original.
*Propuesta:* `except ValueError as exc: raise … from exc`.

**20. Líneas 56, 103, 151 y 160 · Cadenas mágicas · Gravedad: baja**
Los estados `'activa'` y `'cancelada'` están repetidos como literales.
*Propuesta:* un `Enum` o constantes con nombre.

**21. Firmas de los métodos · Tipado · Gravedad: baja**
`datos` es un `dict` sin tipo, y los métodos no tienen anotaciones.
*Propuesta:* anotaciones de tipo y un modelo de entrada explícito.
