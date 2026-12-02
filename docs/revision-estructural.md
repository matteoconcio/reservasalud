# Revisión estructural de servicio_citas.py

## F.1 · Revisión con SOLID y code smells

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---|---|---|
| DIP — Dependency Inversion Principle | `__init__` y métodos `reservar` y `cancelar` | Alta | issue (blocking): la clase crea directamente el motor SQLAlchemy y utiliza `smtplib.SMTP` para enviar notificaciones. Esto acopla la lógica del servicio a implementaciones concretas y dificulta sustituirlas durante las pruebas o en otros entornos. Propongo inyectar las dependencias mediante interfaces o abstracciones. |
| OCP — Open/Closed Principle y duplicidad de reglas | `DURACIONES` y método `reservar` | Media | suggestion (non-blocking): las duraciones están definidas en el diccionario `DURACIONES`, pero el método `reservar` vuelve a decidir la duración mediante `if esp == "cardiologia"`. Esto crea dos fuentes de verdad y obliga a modificar el método cuando se añade una especialidad con una duración diferente. Propongo consultar directamente `DURACIONES[esp]` para calcular la hora de finalización. |
| DRY — Código duplicado | Final de `reservar` y método `cancelar` | Media | suggestion (non-blocking): ambos métodos construyen y envían notificaciones mediante el mismo procedimiento SMTP. Esta duplicación hace que cualquier cambio en la configuración o el envío de mensajes tenga que aplicarse en dos lugares. Propongo extraer el envío de notificaciones a un componente independiente. |

## F.3 · Auditoría de la revisión con IA (E8)

| N.º | Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|---|
| 1 | La consulta del historial era vulnerable a inyección SQL (CWE-89). | **Correcto** | E7a reproduce la vulnerabilidad: una entrada manipulada devuelve citas de otro paciente. E7b demuestra que, tras parametrizar la consulta con `:t`, la prueba pasa. |
| 2 | La URL de conexión a la base de datos contiene credenciales por defecto en el código. | **Correcto** | En `ServicioCitas.__init__` se define una URL de respaldo con usuario y contraseña (`reservasalud:reservasalud`) cuando no existe `DATABASE_URL`. Se comprueba directamente en las líneas 31–34 de la versión revisada. |
| 4 | La clase `ServicioCitas` acumula demasiadas responsabilidades y debería dividirse. | **Discutible** | La clase gestiona validaciones, persistencia, asignación de profesionales, excepciones HTTP y envío de SMS. Es una señal de posible incumplimiento de SRP, pero el número adecuado de clases y la separación concreta dependen del diseño y del alcance del proyecto. |
| 6 | La lógica del servicio lanza excepciones `HTTPException`, mezclando la lógica de negocio con HTTP. | **Correcto** | En `servicio_citas.py` aparecen excepciones `HTTPException` dentro de los métodos del servicio. Esto hace que esa capa dependa directamente de FastAPI. |
| 7 | La duración de las especialidades está definida en más de un lugar. | **Correcto** | Existe el diccionario `DURACIONES`, pero en `reservar` se vuelve a decidir la duración mediante `if esp == "cardiologia": 45 else 30`. Si se añade otra especialidad o cambia una duración, hay más de un lugar que revisar. |
| 8 | El envío de SMS está duplicado entre reservar y cancelar. | **Correcto** | Los métodos `reservar` y `cancelar` construyen y envían mensajes mediante código SMTP similar. La duplicación se observa comparando ambos bloques de envío. |
| 9 | La comprobación de disponibilidad no detecta citas que se solapan parcialmente. | **Correcto** | La consulta de ocupación compara únicamente `inicio = :i`. Además, la prueba de caracterización del solapamiento de cardiología a las 10:00 y 10:15 documenta que el sistema permite esa situación. |
| 14 | La validación de la hora no comprueba los microsegundos. | **Correcto** | La condición comprueba `inicio.second != 0`, pero no comprueba `inicio.microsecond`. Por tanto, una hora con segundos iguales a cero y microsegundos distintos de cero puede superar esa comprobación. |
| 19 | Hay una infracción Ruff B904 al lanzar `HTTPException` dentro de un bloque `except`. | **Correcto** | La salida de Ruff de la E5 señala B904 en `servicio_citas.py`. La regla recomienda encadenar la excepción original mediante `raise ... from exc` o suprimir explícitamente el contexto cuando corresponda. |

### Comparación de las dos revisiones

**¿Qué encontramos nosotros que la IA no vio?**

En nuestra revisión estructural identificamos el problema de consultas N+1 en `historial`: se consulta el nombre del profesional dentro del bucle que recorre las citas. Esto puede provocar consultas adicionales a la base de datos por cada resultado. No aparece entre los 21 comentarios de E8.

**¿Qué vio la IA que nosotros no?**

La IA señaló aspectos que no habíamos destacado en nuestra primera revisión, como la validación incompleta de microsegundos, la posible condición de carrera al reservar simultáneamente y los problemas de gestión de recursos SMTP. También identificó la vulnerabilidad de inyección SQL.

**¿Detectó la inyección SQL?**

Sí. La IA identificó la vulnerabilidad CWE-89 en la consulta del historial. La comprobación independiente mediante E7a confirmó que era explotable, y E7b verificó que la consulta parametrizada corregía el problema.

**¿Cuánto tiempo habría costado comprobar todas sus afirmaciones sin las pruebas de caracterización?**

Habría sido necesario revisar manualmente los métodos afectados, preparar datos de prueba, reproducir los casos de seguridad y volver a ejecutar las operaciones de reserva, cancelación e historial. Las pruebas de caracterización redujeron ese trabajo porque permitieron comprobar rápidamente el comportamiento existente y distinguir los problemas reales de las recomendaciones que requerían más análisis.
