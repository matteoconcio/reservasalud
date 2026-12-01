from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto"),
    [
        (8, 0),
        (8, 15),
        (10, 0),
        (19, 15),
        (19, 30),
    ],
    ids=["08:00", "08:15", "10:00", "19:15", "19:30"],
)
def test_horas_validas_se_aceptan(cliente, hora, minuto):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )

    assert r.status_code == 201


@pytest.mark.parametrize(
    ("hora", "minuto", "detalle"),
    [
        (7, 45, "Fuera del horario de consulta"),
        (10, 5, "Las citas empiezan cada 15 minutos"),
        (19, 45, "Fuera del horario de consulta"),
    ],
    ids=["07:45", "10:05", "19:45"],
)
def test_horas_no_validas_devuelven_422(cliente, buzon_sms, hora, minuto, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_sabado_devuelve_422_sin_sms(cliente, buzon_sms):
    # Preparar
    d = dia_laborable(dias_vista=14, hora=10)
    sabado = d + timedelta(days=5 - d.weekday())

    # Actuar
    r = cliente.post(
        "/citas",
        json=solicitud(inicio=sabado.isoformat()),
    )

    # Comprobar
    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}
    assert buzon_sms.mensajes() == []


def test_cardiologia_a_las_19_30(cliente):
    # Preparar
    inicio = dia_laborable(hora=19, minuto=30)

    # Actuar
    r = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            inicio=inicio.isoformat(),
        ),
    )

    # Comprobar
    assert r.status_code == 201
    assert r.json()["fin"] == (inicio + timedelta(minutes=45)).isoformat()
