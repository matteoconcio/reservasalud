"""Utilidades para las pruebas de caracterización de citas-api.

Necesitan PostgreSQL y Mailpit en marcha: `docker compose up -d postgres mailpit`.
Las pruebas llaman a la API dentro del mismo proceso (TestClient), así que no hace
falta arrancar el contenedor citas-api.
"""

import os
from datetime import datetime, timedelta

import httpx2 as httpx
import pytest
from sqlalchemy import create_engine, text

os.environ.setdefault("SMTP_HOST", "localhost")
os.environ.setdefault("SMTP_PORT", "11025")
MAILPIT_API = os.environ.get("MAILPIT_API", "http://localhost:18025/api/v1")


def pytest_collection_modifyitems(items):
    """Marca como «caracterizacion» todas las pruebas de esta carpeta (para filtrarlas con -m)."""
    for item in items:
        if "caracterizacion" in item.path.parts:
            item.add_marker(pytest.mark.caracterizacion)


class BuzonSMS:
    """Lee los «SMS» que la API ha enviado a Mailpit."""

    def limpiar(self) -> None:
        httpx.delete(f"{MAILPIT_API}/messages", timeout=5).raise_for_status()

    def mensajes(self) -> list[dict]:
        """Devuelve los mensajes recibidos, del más antiguo al más reciente."""
        r = httpx.get(f"{MAILPIT_API}/messages", timeout=5)
        r.raise_for_status()
        resumenes = list(reversed(r.json()["messages"]))
        salida = []
        for m in resumenes:
            detalle = httpx.get(f"{MAILPIT_API}/message/{m['ID']}", timeout=5).json()
            salida.append(
                {
                    "para": detalle["To"][0]["Address"],
                    "asunto": detalle["Subject"],
                    "texto": detalle["Text"].strip(),
                }
            )
        return salida


@pytest.fixture(scope="session")
def app():
    """Importa la aplicación una sola vez por sesión de pruebas."""
    from citas_api.main import app as aplicacion

    return aplicacion


@pytest.fixture
def cliente(app):
    """Cliente HTTP en proceso, con la base de datos y el buzón vacíos."""
    from fastapi.testclient import TestClient

    motor = create_engine(os.environ["DATABASE_URL"])
    with motor.begin() as conn:
        conn.execute(text("TRUNCATE citas RESTART IDENTITY"))
    motor.dispose()
    BuzonSMS().limpiar()
    with TestClient(app) as c:
        yield c


@pytest.fixture
def buzon_sms() -> BuzonSMS:
    return BuzonSMS()


def dia_laborable(dias_vista: int = 7, hora: int = 10, minuto: int = 0) -> datetime:
    """Primer lunes a viernes que cae al menos `dias_vista` días después de hoy, a la hora dada."""
    d = datetime.now() + timedelta(days=dias_vista)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d.replace(hour=hora, minute=minuto, second=0, microsecond=0)


def solicitud(**cambios) -> dict:
    """Una solicitud de cita válida; cambiad solo el campo que queráis probar."""
    base = {
        "paciente": "Paciente Prueba Uno",
        "telefono": "+34600111222",
        "especialidad": "dermatologia",
        "inicio": dia_laborable().isoformat(),
    }
    base.update(cambios)
    return base
