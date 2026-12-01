import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_el_siguiente_profesional(cliente):
    # Preparar
    inicio = dia_laborable(hora=10)

    # Actuar
    r1 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    r2 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    # Comprobar
    assert r1.status_code == 201
    assert r2.status_code == 201

    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.json()["profesional"] == "Dra. Elena Vidal"


def test_sin_profesionales_libres_devuelve_409(cliente, buzon_sms):
    # Preparar
    inicio = dia_laborable(hora=10)

    # Actuar
    r1 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    r2 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    r3 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    # Comprobar
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r3.status_code == 409
    assert r3.json() == {"detail": "No hay profesionales libres"}
    assert len(buzon_sms.mensajes()) == 2


def test_telefono_con_espacios_se_normaliza_en_el_sms(cliente, buzon_sms):
    # Preparar
    inicio = dia_laborable(hora=10)
    datos = solicitud(inicio=inicio.isoformat(), telefono="600 111 222")

    # Actuar
    r = cliente.post("/citas", json=datos)

    # Comprobar
    assert r.status_code == 201
    assert len(buzon_sms.mensajes()) == 1
    assert buzon_sms.mensajes()[0]["para"] == "600111222@sms.reservasalud.test"


def test_texto_exacto_del_sms_de_confirmacion(cliente, buzon_sms):
    # Preparar
    inicio = dia_laborable(hora=10)

    # Actuar
    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    # Comprobar
    assert r.status_code == 201

    sms = buzon_sms.mensajes()
    assert len(sms) == 1

    assert sms[0]["asunto"] == "Cita confirmada"

    texto_esperado = (
        "ReservaSalud: cita de dermatologia el "
        + inicio.strftime("%d/%m/%Y")
        + " a las "
        + inicio.strftime("%H:%M")
        + " con Dr. Pablo Santos"
        + ". Ref. "
        + str(r.json()["id"])
    )

    assert sms[0]["texto"] == texto_esperado


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        (
            {"especialidad": "traumatologia"},
            "Especialidad desconocida",
        ),
        (
            {"paciente": ""},
            "Faltan datos del paciente",
        ),
        (
            {"telefono": "12345678"},
            "Teléfono no válido",
        ),
        (
            {"telefono": "600-111-222"},
            "Teléfono no válido",
        ),
        (
            {"inicio": "fecha-invalida"},
            "Fecha no válida",
        ),
        (
            {"inicio": "2020-01-06T10:00:00"},
            "No se puede reservar en el pasado",
        ),
    ],
    ids=[
        "especialidad",
        "paciente-vacio",
        "telefono-corto",
        "telefono-guiones",
        "fecha-ilegible",
        "fecha-pasada",
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []

    # Comportamiento observado: la API asigna el mismo profesional
    # a las citas de las 10:00 y las 10:15. Es incorrecto en una
    # clínica real porque la cita de cardiología dura 45 minutos
    # y ambas citas se solapan.


def test_cardiologia_10_00_y_10_15(cliente):
    # Preparar
    inicio_10 = dia_laborable(hora=10)
    inicio_10_15 = dia_laborable(hora=10, minuto=15)

    # Actuar
    r1 = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            inicio=inicio_10.isoformat(),
        ),
    )
    r2 = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            inicio=inicio_10_15.isoformat(),
        ),
    )

    # Issue #9: la API asigna el mismo profesional a las citas de
    # las 10:00 y las 10:15, aunque cardiología dura 45 minutos.
    # Ambas citas se solapan, algo que no debería ocurrir en una clínica.
    
    # Comprobar
    assert r1.status_code == 201
    assert r2.status_code == 201

    assert r1.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r2.json()["profesional"] == "Dra. Lucía Ferrer"
