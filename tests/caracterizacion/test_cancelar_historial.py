from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    # Preparar
    inicio = dia_laborable(dias_vista=7, hora=10)
    datos = solicitud(inicio=inicio.isoformat())

    # Actuar
    r = cliente.post("/citas", json=datos)
    cita_id = r.json()["id"]

    cancelacion = cliente.delete(f"/citas/{cita_id}")

    # Comprobar
    assert r.status_code == 201
    assert cancelacion.status_code == 204

    mensajes = buzon_sms.mensajes()
    assert len(mensajes) == 2

    sms = mensajes[-1]
    assert sms["asunto"] == "Cita cancelada"

    texto_esperado = (
        "ReservaSalud: se ha cancelado su cita de "
        + datos["especialidad"]
        + " del "
        + inicio.strftime("%d/%m/%Y")
        + " a las "
        + inicio.strftime("%H:%M")
        + ". Ref. "
        + str(cita_id)
    )

    assert sms["texto"] == texto_esperado


def test_cancelar_dos_veces_devuelve_409(cliente):
    # Preparar
    inicio = dia_laborable(dias_vista=7, hora=10)
    r = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )
    cita_id = r.json()["id"]

    # Actuar
    primera = cliente.delete(f"/citas/{cita_id}")
    segunda = cliente.delete(f"/citas/{cita_id}")

    # Comprobar
    assert primera.status_code == 204
    assert segunda.status_code == 409
    assert segunda.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    # Actuar
    r = cliente.delete("/citas/999")

    # Comprobar
    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cancelar_cita_libera_hueco(cliente):
    # Preparar
    inicio = dia_laborable(hora=10)
    datos = solicitud(inicio=inicio.isoformat())

    # Actuar
    r1 = cliente.post("/citas", json=datos)
    r2 = cliente.post("/citas", json=datos)

    cita_id = r1.json()["id"]
    cancelacion = cliente.delete(f"/citas/{cita_id}")

    r3 = cliente.post("/citas", json=datos)

    # Comprobar
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert cancelacion.status_code == 204
    assert r3.status_code == 201
    assert r3.json()["profesional"] == r1.json()["profesional"]


def test_historial_ordenado_por_fecha_y_estado(cliente):
    # Preparar
    telefono = "600111222"
    inicio_tarde = dia_laborable(dias_vista=8, hora=10)
    inicio_temprano = dia_laborable(dias_vista=7, hora=10)

    # Actuar: reservar primero la fecha más tardía
    r1 = cliente.post(
        "/citas",
        json=solicitud(
            telefono=telefono,
            inicio=inicio_tarde.isoformat(),
        ),
    )

    r2 = cliente.post(
        "/citas",
        json=solicitud(
            telefono=telefono,
            inicio=inicio_temprano.isoformat(),
        ),
    )

    cancelacion = cliente.delete(f"/citas/{r1.json()['id']}")

    historial = cliente.get(f"/pacientes/{telefono}/citas")

    # Comprobar
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert cancelacion.status_code == 204
    assert historial.status_code == 200

    citas = historial.json()
    assert len(citas) == 2

    assert citas[0]["inicio"] == inicio_temprano.isoformat()
    assert citas[0]["estado"] == "activa"

    assert citas[1]["inicio"] == inicio_tarde.isoformat()
    assert citas[1]["estado"] == "cancelada"


def test_historial_paciente_sin_citas_devuelve_lista_vacia(cliente):
    # Actuar
    r = cliente.get("/pacientes/600111222/citas")

    # Comprobar
    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_duraciones_correctas(cliente):
    # Actuar
    r = cliente.get("/especialidades")

    # Comprobar
    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
