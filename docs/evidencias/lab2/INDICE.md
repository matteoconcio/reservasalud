# Índice de evidencias · Lab 2 · E013

| ID | Qué demuestra | Archivo | Commit | Enlace (PR, ejecución del pipeline o Release) |
|---|---|---|---|---|
| E0 | Docker accesible desde Ubuntu sin sudo (no puntúa) | [E0_20261201T094757Z.txt](E0_20261201T094757Z.txt) | `d6b2036` | https://github.com/matteoconcio/reservasalud/pull/6 |
| E1 | Versiones del equipo | [E1_20261201T094522Z.txt](E1_20261201T094522Z.txt) | `d6b2036` | https://github.com/matteoconcio/reservasalud/pull/6  |
| E2 | Push directo a main rechazado por el ruleset | [E2_20261201T094539Z.txt](E2_20261201T094539Z.txt) | `858d5d1` | https://github.com/matteoconcio/reservasalud/pull/6 |
| E2b | Ruleset activo en el repositorio | [E2b_20261201T094550Z.txt](E2b_20261201T094550Z.txt) | `d6b2036` | https://github.com/matteoconcio/reservasalud/pull/6 |
| E3 | Reserva creada, historial y SMS en Mailpit | [E3_20261201T100938Z.txt](E3_20261201T100938Z.txt) | `a545687` | https://github.com/matteoconcio/reservasalud/pull/7 |
| E4 | Línea base de SonarQube Cloud en main | [E4_20261201T143851Z.txt](E4_20261201T143851Z.txt) | `b2da593` | https://github.com/matteoconcio/reservasalud/pull/8 |
| E5 | Concentración histórica de cambios, bus factor y complejidad ciclomática con Ruff | [E5_20261201T145040Z.txt](E5_20261201T145040Z.txt) | `b2da593` | https://github.com/matteoconcio/reservasalud/pull/8 |
| E6 | Suite de caracterización completa en verde | [E6_20261201T193604Z.txt](E6_20261201T193604Z.txt) | `41a20f3` | https://github.com/matteoconcio/reservasalud/pull/11 |
| E7a | Prueba de inyección SQL en rojo antes de corregir | [E7a_20261201T193137Z.txt](E7a_20261201T193137Z.txt) | `41a20f3` | https://github.com/matteoconcio/reservasalud/pull/11 |
| E7b (fallida) | Primer intento: la prueba de inyección SQL sigue fallando tras la primera corrección (código 1) | [E7b_20261201T193214Z.txt](E7b_20261201T193214Z.txt) | `41a20f3` | https://github.com/matteoconcio/reservasalud/pull/11 |
| E7b (superada) | Prueba de inyección SQL superada tras parametrizar la consulta | [E7b_20261201T193423Z.txt](E7b_20261201T193423Z.txt) | `41a20f3` | https://github.com/matteoconcio/reservasalud/pull/11 |
| E7c | Suite completa de caracterización después de corregir la inyección SQL | [E7c_20261201T193518Z.txt](E7c_20261201T193518Z.txt) | `41a20f3` | https://github.com/matteoconcio/reservasalud/pull/11 |
| E8 | Revisión estructural asistida por IA: 21 comentarios | [E8_revision-ia.md](E8_revision-ia.md) | `1118488` | https://github.com/matteoconcio/reservasalud/pull/12 |
| E9 | Refactorización por pasos y caracterización en verde sin el servicio heredado | [E9_20261202T141022Z.txt](E9_20261202T141022Z.txt) | `ac5f431` | https://github.com/matteoconcio/reservasalud/pull/13  |
| E10a | Medición: cinco ejecuciones de cada suite | [E10a_20261202T143619Z.txt](E10a_20261202T143619Z.txt) | `0976bd4` | https://github.com/matteoconcio/reservasalud/pull/14 |
| E10b | Pruebas unitarias en verde con Docker parado | [E10b_20261202T143949Z.txt](E10b_20261202T143949Z.txt) | `0976bd4` | https://github.com/matteoconcio/reservasalud/pull/14 |
| E11a | Prueba de fuego: dos contratos rotos | [E11a_20261202T153509Z.txt](E11a_20261202T153509Z.txt) | `50e267b` | https://github.com/matteoconcio/reservasalud/pull/16 |
| E11b | Tres contratos de arquitectura cumplidos | [E11b_20261202T153639Z.txt](E11b_20261202T153639Z.txt) | `50e267b` | https://github.com/matteoconcio/reservasalud/pull/16 |
| E12a | G0: Gitleaks bloquea un secreto | [E12a_20261208T113208Z.txt](E12a_20261208T113208Z.txt) | `54685e2` | https://github.com/matteoconcio/reservasalud/pull/24 |
| E12b | G0: import-linter bloquea un import prohibido | [E12b_20261208T114257Z.txt](E12b_20261208T114257Z.txt) | `54685e2` | https://github.com/matteoconcio/reservasalud/pull/24 |
| E13a | G1 en rojo: Trivy bloquea la CVE de python-multipart | [E13a_20261204T213456Z.txt](E13a_20261204T213456Z.txt) | `a40738a` | https://github.com/matteoconcio/reservasalud/actions/runs/47429486762 |
| E13b | G1 y G2 en verde; coincide con la actualización de Dependabot y la eliminación posterior | [E13b_20261204T221533Z.txt](E13b_20261204T221533Z.txt) | `86e63dd` | https://github.com/matteoconcio/reservasalud/actions/runs/47435996489 |
| E14a | G1: Semgrep bloquea SQL construido con cadenas | [E14a_20261208T120427Z.txt](E14a_20261208T120427Z.txt) | `bd00d02` | https://github.com/matteoconcio/reservasalud/actions/runs/48054531764 |
| E14b | G3: la fusión sin aprobación se rechaza | [E14b_20261208T125703Z.txt](E14b_20261208T125703Z.txt) | `269e2a8` | https://github.com/matteoconcio/reservasalud/pull/23 |
| E14c | G3: estado del PR sin aprobación | [E14c_20261208T125744Z.txt](E14c_20261208T125744Z.txt) | `269e2a8` | https://github.com/matteoconcio/reservasalud/pull/23 |
| E14d | Validación final de CI tras la rotación de credenciales: G1 y G2 superados en el commit 5efe354 | [E14d_20261208T203729Z.txt](E14d_20261208T203729Z.txt) | `5efe354` | https://github.com/matteoconcio/reservasalud/actions/runs/48136171520 |
| E15 | Release v1.0.0 con notas y paquete de evidencias | [E15_20261209T182212Z.txt](E15_20261209T182212Z.txt) | `61fe51d` | https://github.com/matteoconcio/reservasalud/releases/tag/v1.0.0 |
