He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E013

## Entrada 1

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):**
  1. «Ayudame con la practica, dime que hacer paso a paso, tu no hacer nada (hoy estoy en MAC, pero la vamos hacer con el DELL, entonces explicame como vamos hacer)» [adjunto: zip del repositorio reservasalud]
  2. «te paso tmb el PDF de la practica» [adjunto: PDF de la guía del Lab 2]
  3. «ahora dime paso a paso como hacer la practica»
  4. «cuales son?» [sobre los cuatro interruptores de Dependabot del Paso A.6]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica.
- **Dónde lo usé (parte, archivo o pregunta):** todo el laboratorio, como plan de trabajo por sesiones.
- **Propósito (para qué lo necesitaba):** usar la IA como tutor para ordenar las Partes 0 a J y localizar diferencias entre la guía y el repositorio.
- **Qué hace (con mis palabras; línea a línea si es corto):**

  Claude me ayudó a organizar el laboratorio en un orden de trabajo por sesiones, indicando qué pasos debía realizar y qué evidencias tenía que guardar en cada parte. También comparó la guía de la práctica con el repositorio y señaló diferencias importantes. Por ejemplo, la guía utiliza los puertos 8000 y 8025, mientras que mi archivo `compose.yaml` publica los puertos 18000 y 18025. Además, me avisó de dos cuestiones que debía tener en cuenta más adelante: Ruff elimina el import de la E12b antes de que pueda comprobarlo import-linter y el verificador seguirá indicando que la E15 está pendiente durante el paso J.1.

- **Evidencia de ejecución:** no aplica.

## Entrada 2

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):**
  1. [pegué la salida de `docker run --rm hello-world`: «Command 'docker' not found»]
  2. «es que yo no tengo la practica de administracion de datos porque no la tengo como asignatura»
  3. [captura de Docker Desktop → Settings → Resources → WSL integration]
  4. [pegué la salida: «permission denied while trying to connect to the docker API at unix:///var/run/docker.sock»]
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
  - Ubuntu: `sudo groupadd docker 2>/dev/null` y `sudo usermod -aG docker $USER`
  - PowerShell: `wsl --shutdown`
- **Dónde lo usé (parte, archivo o pregunta):** Parte 0, Paso 0.2.
- **Propósito (para qué lo necesitaba):** usar Docker Desktop desde Ubuntu (WSL2) sin instalar Docker Engine en Ubuntu.
- **Qué hace (con mis palabras; línea a línea si es corto):**

  Claude me explicó que Docker Desktop ejecuta el motor de Docker en su propio entorno WSL2 y que la integración con WSL permite utilizar el comando `docker` desde Ubuntu. También me explicó que el error «permission denied» aparecía porque mi usuario no tenía permisos para acceder al socket `/var/run/docker.sock`, que pertenece al usuario root y al grupo docker.

  - `sudo groupadd docker 2>/dev/null`: crea el grupo `docker`. Si ya existe, el error se envía a `/dev/null` para evitar mostrarlo.
  - `sudo usermod -aG docker $USER`: añade mi usuario al grupo `docker`. La opción `-aG` permite añadirlo sin eliminar los demás grupos a los que ya pertenece.
  - `wsl --shutdown`: apaga las instancias de WSL para que, al iniciar Ubuntu de nuevo, se actualicen los grupos de la sesión y se apliquen los nuevos permisos.

  Finalmente, Claude me explicó que pertenecer al grupo `docker` concede permisos muy elevados, prácticamente equivalentes a los de root en esa máquina, porque permite ejecutar contenedores con acceso a recursos del sistema.

- **Evidencia de ejecución:** `docs/evidencias/lab2/E0` (hello-world funcionando) y E1.

## Entrada 3

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):**
  1. [pegué la salida de la A.2, con el error de `gh repo view --web`: «exec: "xdg-open,x-www-browser,www-browser,wslview": executable file not found in $PATH»]
  2. [captura del ruleset «main protegida» y salida de `git switch main && git pull`]
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
  - `sudo apt install -y wslu`
  - `gh api "repos/{owner}/{repo}/rules/branches/main" --jq '.[].type'`
  - `cp .github/pull_request_template.md /tmp/pr-body.md` y `gh pr edit 4 --body-file /tmp/pr-body.md`
- **Dónde lo usé (parte, archivo o pregunta):** Parte A (Pasos A.2, A.5 y A.6).
- **Propósito (para qué lo necesitaba):** abrir el navegador desde WSL con `gh … --web`, comprobar las reglas del ruleset y rellenar la plantilla del PR desde la terminal.
- **Qué hace (con mis palabras; línea a línea si es corto):**

  Claude me explicó para qué servía cada comando y cómo solucionaba los problemas encontrados durante la práctica:

  - `sudo apt install -y wslu`: instala utilidades para WSL, entre ellas `wslview`, que permite abrir enlaces web desde Ubuntu utilizando el navegador de Windows. Esto soluciona el error que aparecía al ejecutar comandos de GitHub CLI con la opción `--web`.
  - `gh api "repos/{owner}/{repo}/rules/branches/main" --jq '.[].type'`: consulta mediante la API de GitHub las reglas configuradas para proteger la rama `main`. La opción `--jq` filtra la respuesta JSON para mostrar únicamente el tipo de cada regla. Los resultados `deletion`, `non_fast_forward` y `pull_request` corresponden, respectivamente, a impedir la eliminación de la rama, bloquear los force pushes y exigir que los cambios se integren mediante un pull request.
  - `cp .github/pull_request_template.md /tmp/pr-body.md`: copia la plantilla del pull request a un archivo temporal situado en `/tmp`, evitando modificar directamente el repositorio.
  - `gh pr edit 4 --body-file /tmp/pr-body.md`: actualiza la descripción del pull request número 4 utilizando el contenido del archivo temporal.

- **Evidencia de ejecución:** la consulta de las reglas devolvió `deletion`, `non_fast_forward` y `pull_request` (bitácora, sesión 1). El PR #4 tiene la plantilla rellenada.

## Entrada 4

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** «ayudame tu» [sobre cómo rellenar la plantilla del PR #4].
- **Código recibido (el fragmento, o la ruta del archivo donde está):** el texto de la descripción del PR #4, en https://github.com/matteoconcio/reservasalud/pull/4
- **Dónde lo usé (parte, archivo o pregunta):** Paso A.6, descripción del PR #4.
- **Propósito (para qué lo necesitaba):** rellenar la plantilla del PR de Dependabot.
- **Qué hace (con mis palabras; línea a línea si es corto):**

  Claude me ayudó a completar y comprender la descripción del pull request número 4. En ella se explica que el cambio activa la configuración de Dependabot y que únicamente modifica un archivo. También me explicó por qué algunas casillas de la plantilla se dejan sin marcar o aparecen como N/A: los gates se incorporan en la Parte I y en este cambio no se añaden dependencias nuevas ni se modifica ningún pipeline.

  Además, me explicó el significado de `open-pull-requests-limit: 0`, que desactiva los pull requests rutinarios de actualización de versiones, pero permite que Dependabot siga generando avisos y pull requests relacionados con actualizaciones de seguridad, agrupándolos en uno. Por último, me indicó que, para deshacer el cambio, basta con revertir el pull request.

- **Evidencia de ejecución:** PR #4 fusionado con la descripción rellenada.

## Entrada 5

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** «ayudame tu» [sobre cómo rellenar docs/lab2-ia.md].
- **Código recibido (el fragmento, o la ruta del archivo donde está):** borrador de este archivo (entradas 1 a 5, sin el campo «Qué hace»).
- **Dónde lo usé (parte, archivo o pregunta):** Paso A.7, `docs/lab2-ia.md`.
- **Propósito (para qué lo necesitaba):** no olvidar ningún uso y copiar los prompts literales.
- **Qué hace (con mis palabras; línea a línea si es corto):**
  Claude me ayudó a organizar las declaraciones de uso de IA y a documentar los prompts, el código recibido, el propósito y la forma en que utilicé las respuestas durante el laboratorio.

# Entrada 6

-   **Herramienta:** Claude (claude.ai)

-   **Prompt (literal, copiado tal cual):**

    ``` text
    Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request.
    Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja)
    y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.
    ```

-   **Código recibido (el fragmento, o la ruta del archivo donde
    está):** `docs/evidencias/lab2/E8_revision-ia.md`, con 21
    comentarios sobre `src/citas_api/servicio_citas.py`.

-   **Dónde lo usé (parte, archivo o pregunta):** Parte F, apartado F.2,
    revisión estructural asistida por IA.

-   **Propósito (para qué lo necesitaba):** obtener una revisión del
    código para identificar posibles violaciones de SOLID, problemas de
    seguridad, errores de diseño, deficiencias en las pruebas y
    problemas de estilo.

-   **Qué hace (con mis palabras; línea a línea si es corto):**

    Claude analizó el archivo `src/citas_api/servicio_citas.py` como si
    fuera una revisión de Pull Request y generó 21 comentarios sobre
    posibles problemas de seguridad, diseño, fiabilidad, pruebas y
    mantenibilidad. Los comentarios incluyen la ubicación del problema,
    su gravedad y una propuesta de mejora.

    La revisión se realizó en la misma conversación en la que había
    trabajado anteriormente el laboratorio, por lo que no fue un
    análisis completamente independiente. Guardé el resultado íntegro en
    `docs/evidencias/lab2/E8_revision-ia.md`. Después debo comprobar los
    comentarios contra el código y las pruebas, clasificándolos como
    correctos, discutibles o alucinaciones en el apartado F.3.

-   **Evidencia de ejecución:** `docs/evidencias/lab2/E8_revision-ia.md`
    (21 comentarios).

## Entrada 7

- **Herramienta:** ChatGPT (GPT-6).
- **Prompt (literal, copiado tal cual):** «Aunque sean las credenciales de desarrollo de Docker Compose, el código de producción no debe llevar ninguna contraseña por defecto. Si falta la variable, tiene que fallar enseguida y con un mensaje claro».
- **Código recibido (el fragmento, o la ruta del archivo donde está):** sustitución de la lectura de `DATABASE_URL` en `src/citas_api/api/app.py`:

  ```python
  url = os.environ.get("DATABASE_URL")
  if not url:
      raise RuntimeError("Falta la variable de entorno DATABASE_URL")
  ```

- **Dónde lo usé (parte, archivo o pregunta):** J.1, cierre del plan de ACS para la versión 1.0.0; corrección de seguridad en `src/citas_api/api/app.py`, PR #25.

- **Propósito (para qué lo necesitaba):** eliminar las credenciales PostgreSQL codificadas por defecto en la configuración de producción y exigir que la URL de conexión se proporcione mediante una variable de entorno.

- **Qué hace (con mis palabras; línea a línea si es corto):**

  La aplicación obtiene `DATABASE_URL` del entorno. Si la variable no está definida o está vacía, lanza un `RuntimeError` con un mensaje explícito. Así se evita iniciar la aplicación con unas credenciales por defecto incluidas en el código.

- **Evidencia de ejecución:** PR #25, [corrección de credenciales por defecto](https://github.com/matteoconcio/reservasalud/pull/25). Los checks de G1 y G2 finalizaron correctamente.
