# ADR-0001: Adoptar arquitectura hexagonal en citas-api

-   **Estado:** propuesta
    
-   **Fecha:** 2026-12-01
    
-   **Decisores:** equipo de desarrollo y responsable técnico
    

## Contexto

El servicio `citas-api` concentra las reglas de negocio y las dependencias externas en `src/citas_api/servicio_citas.py`. Esta situación dificulta modificar el código y probar su comportamiento de forma aislada.

Las mediciones realizadas en la Parte C muestran los siguientes problemas:

-   El método `reservar` tiene una complejidad ciclomática de **13**, superior al umbral de 10 establecido para el código nuevo.
    
-   El método `cancelar` tiene una complejidad ciclomática de **5** y contiene reglas temporales que dependen de `datetime.now()`.
    
-   `servicio_citas.py` presenta un indicador de hotspot de **240**, frente a los **15** de `main.py`.
    
-   De los 10 cambios registrados en `servicio_citas.py`, Marta Ruiz realizó 8 y Óscar Lema 2. Esto supone una concentración del **80 %** de los cambios en una sola persona y representa un riesgo de dependencia del conocimiento.
    
-   El servicio depende directamente de **PostgreSQL, SMTP y el reloj del sistema**. Estas dependencias dificultan sustituir los servicios externos durante las pruebas.
    

Además, la deuda técnica estimada por SonarQube es de 89 minutos y el ratio es del 0,7 %. Aunque la calificación de mantenibilidad es A, este indicador no refleja por sí solo los problemas de complejidad, concentración de cambios y acoplamiento detectados.

Por tanto, necesitamos separar las reglas de negocio de los detalles tecnológicos para facilitar las pruebas, el mantenimiento y la evolución del sistema.

## Opciones consideradas

1.  **Arquitectura hexagonal (puertos y adaptadores).** El dominio declara mediante interfaces los servicios que necesita. Los adaptadores implementan esas interfaces para conectar con PostgreSQL, SMTP y el reloj del sistema. La raíz de composición selecciona las implementaciones concretas.
    
2.  **Arquitectura por capas tradicional.** Separar presentación, lógica de negocio y acceso a datos, manteniendo las dependencias entre capas sin aplicar inversión de dependencias. Mejoraría la organización del código, pero el servicio seguiría condicionado por las implementaciones tecnológicas.
    
3.  **No refactorizar y probar solo de extremo a extremo (E2E).** Mantener la implementación actual y ampliar las pruebas que recorren la API completa, utilizando PostgreSQL y Mailpit reales. Su ventaja es que permite comprobar el comportamiento observable del sistema sin modificar su arquitectura. Sin embargo, estas pruebas necesitan levantar Docker y sus servicios, por lo que su ejecución es más lenta y costosa que la de pruebas unitarias aisladas. Además, no permiten controlar fácilmente el reloj del sistema: la regla de cancelación de 24 horas depende de `datetime.now()`, lo que dificulta probar de forma determinista sus valores límite. Tampoco aíslan las causas de los fallos, porque intervienen varios componentes reales.
    
4.  **No hacer nada.** Mantener la estructura y la estrategia de pruebas actuales, sin refactorizar ni ampliar la cobertura. No requiere esfuerzo inicial, pero conserva el acoplamiento, la complejidad y la dificultad para realizar pruebas aisladas.
    
5.  **Reescribir la aplicación desde cero.** Permitiría diseñar una estructura nueva, pero supondría un coste elevado y un riesgo importante de perder comportamientos existentes si no se reproducen correctamente todas las reglas de negocio.
    

## Decisión

Elegimos la **arquitectura hexagonal (puertos y adaptadores)** porque permite invertir las dependencias y separar las reglas de negocio de la infraestructura.

El dominio no dependerá directamente de PostgreSQL, SMTP ni del reloj del sistema. En su lugar, definirá los puertos necesarios y los adaptadores proporcionarán las implementaciones concretas.

En producción se utilizarán adaptadores para PostgreSQL y SMTP. En las pruebas se podrán utilizar dobles de prueba, como un repositorio en memoria, un servicio de notificaciones simulado y un reloj controlado.

La selección de las implementaciones se realizará desde una única raíz de composición.

La refactorización se realizará progresivamente, conservando el comportamiento actual mediante pruebas de caracterización antes de modificar la implementación.

## Consecuencias

-   **Positivas:**
    
    -   Menor acoplamiento entre las reglas de negocio y la infraestructura.
        
    -   Posibilidad de probar el dominio sin necesitar una conexión real a PostgreSQL o SMTP.
        
    -   Control del tiempo en las pruebas de las reglas de cancelación de 24 horas.
        
    -   Mayor facilidad para sustituir tecnologías externas.
        
    -   Límites arquitectónicos verificables mediante contratos de importación.
        
-   **Negativas (lo que aceptamos pagar):**
    
    -   Coste inicial de definir los puertos, implementar los adaptadores y configurar la raíz de composición.
        
    -   Necesidad de modificar progresivamente el servicio existente.
        
    -   Mayor número de módulos e interfaces, lo que añade estructura al proyecto.
        
    -   Necesidad de mantener pruebas de caracterización para asegurar que la refactorización no cambia el comportamiento existente.
        
-   **Cómo sabremos si nos equivocamos (indicador y umbral):**
    
    -   **Contratos arquitectónicos:** si el dominio importa directamente FastAPI, SQLAlchemy, SMTP u otras tecnologías de infraestructura, la decisión no se estará aplicando correctamente. Umbral: **0 dependencias prohibidas**.
        
    -   **Complejidad:** si los métodos nuevos o refactorizados superan una complejidad ciclomática de 10, no estaremos reduciendo suficientemente la complejidad. Umbral: **V(G) ≤ 10**.
        
    -   **Testabilidad:** si las pruebas unitarias del dominio necesitan levantar PostgreSQL o iniciar un servidor SMTP real, la separación no será efectiva. Umbral: **0 dependencias reales de infraestructura en las pruebas unitarias del dominio**.
        
    -   **Regresión funcional:** si las pruebas de caracterización dejan de pasar después de la refactorización, se habrá alterado el comportamiento existente. Umbral: **100 % de las pruebas de caracterización en verde**.