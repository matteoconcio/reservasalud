"""Pruebas unitarias de la API con dobles, sin PostgreSQL ni SMTP."""

from datetime import datetime

from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)


def crear_cliente() -> TestClient:
    deps = Dependencias(
        RepositorioEnMemoria(),
        NotificadorEspia(),
        RelojFijo(AHORA),
    )
    return TestClient(crear_app(deps))


def test_cancelar_cita_inexistente_devuelve_404():
    with crear_cliente() as cliente:
        respuesta = cliente.delete("/citas/99")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "La cita no existe"


def test_reservar_con_telefono_no_valido_devuelve_422():
    with crear_cliente() as cliente:
        respuesta = cliente.post(
            "/citas",
            json={
                "paciente": "Paciente Prueba",
                "telefono": "abc",
                "especialidad": "dermatologia",
                "inicio": "2026-11-30T10:00:00",
            },
        )

    assert respuesta.status_code == 422
    assert isinstance(respuesta.json()["detail"], str)
