# ADR-0002: Arquitectura como prueba automatizada

- **Estado:** Aceptado
- **Fecha:** 2026-12-02
- **Decisores:** Equipo de desarrollo

## Contexto

El ADR-0001 documenta la adopción de una arquitectura hexagonal en el proyecto ReservaSalud, estableciendo la separación entre las capas de API, adaptadores, aplicación y dominio.

Sin embargo, documentar estas restricciones no garantiza que se mantengan en futuras modificaciones. Un desarrollador podría introducir accidentalmente dependencias de frameworks o infraestructura en el dominio, debilitando el aislamiento de las capas y aumentando el acoplamiento del sistema.

Por tanto, es necesario convertir las reglas arquitectónicas documentadas en restricciones verificables automáticamente.

## Decisión

Se adopta **import-linter** para definir y comprobar contratos de arquitectura sobre las dependencias entre módulos del proyecto.

Se establecen los siguientes contratos:

1. **Orden de las capas:** se respeta la dirección de dependencias `api > adaptadores > aplicacion > dominio`.
2. **Aislamiento del dominio:** el dominio no puede importar frameworks ni componentes de infraestructura, como FastAPI, SQLAlchemy, SMTP o bibliotecas equivalentes.
3. **Aislamiento de los casos de uso:** la capa de aplicación no puede importar directamente frameworks ni tecnologías de infraestructura; debe comunicarse mediante los puertos definidos en el dominio.

Los contratos se configuran en `pyproject.toml` y se verifican mediante el comando `lint-imports`.

## Alternativas consideradas

- **Revisión manual en cada Pull Request:** permite detectar problemas mediante la inspección del código, pero depende del criterio y la atención de los revisores. No garantiza una comprobación sistemática.
- **Prueba propia basada en `ast`:** permitiría analizar las importaciones mediante la biblioteca estándar de Python, pero exigiría desarrollar y mantener lógica específica para detectar las dependencias prohibidas.
- **No añadir controles automatizados:** mantiene la arquitectura únicamente como documentación y deja las posibles infracciones sujetas a detección manual.

Se descartan estas alternativas y se elige import-linter por ofrecer una solución específica para expresar y verificar restricciones arquitectónicas.

## Consecuencias

**Positivas:**

- Las reglas arquitectónicas quedan expresadas como contratos ejecutables.
- Las infracciones pueden detectarse de forma reproducible durante el desarrollo y en futuras integraciones.
- Se reduce la dependencia de las revisiones manuales para comprobar las restricciones entre capas.
- La prueba de fuego documentada en E11a demuestra que introducir dependencias prohibidas en el dominio rompe los contratos del dominio y de aplicación debido a las dependencias transitivas.
- La evidencia E11b demuestra que, al retirar las importaciones indebidas, los tres contratos vuelven a cumplirse.

**Negativas:**

- Se añade una herramienta de desarrollo que debe mantenerse y ejecutarse en el flujo de trabajo.
- Es necesario actualizar los contratos cuando cambie justificadamente la estructura arquitectónica del proyecto.

## Riesgos aceptados y limitaciones

- La opción `ignore_imports` de import-linter podría utilizarse para excluir dependencias y ocultar infracciones. Cualquier excepción deberá estar justificada y documentada.
- La herramienta analiza importaciones estáticas. Por tanto, no garantiza detectar todas las dependencias introducidas dinámicamente durante la ejecución.
- Que los contratos se cumplan no demuestra por sí solo que el diseño sea correcto en todos sus aspectos; únicamente verifica las restricciones de dependencias definidas.

## Referencias

- ADR-0001: decisión de arquitectura hexagonal.
- `pyproject.toml`: configuración de los contratos de import-linter.
- E11a: prueba de fuego con dos contratos rotos.
- E11b: verificación de los tres contratos cumplidos.
