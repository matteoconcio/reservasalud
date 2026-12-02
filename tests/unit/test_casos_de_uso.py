"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)
    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


@pytest.mark.parametrize(
    ("minutos_antes", "permitida"),
    [
        (24 * 60 + 1, True),
        (24 * 60, True),
        (24 * 60 - 1, False),
    ],
    ids=["24h-1min", "24h-exactas", "23h-59min"],
)
def test_limite_de_24_horas(minutos_antes, permitida):
    repo = RepositorioEnMemoria()
    espia = NotificadorEspia()

    cita = ReservarCita(repo, espia, RelojFijo(AHORA))(
        "Paciente Uno", "600111222", "dermatologia", LUNES_10
    )

    reloj_cancelacion = RelojFijo(cita.inicio - timedelta(minutes=minutos_antes))
    cancelar = CancelarCita(repo, espia, reloj_cancelacion)

    if permitida:
        cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "cancelada"
        assert espia.enviados[-1][1] == "Cita cancelada"
    else:
        with pytest.raises(OperacionNoPermitida):
            cancelar(cita.id)

        assert repo.obtener(cita.id).estado == "activa"
        assert len(espia.enviados) == 1


def test_cancelar_cita_inexistente_no_envia_sms():
    repo = RepositorioEnMemoria()
    espia = NotificadorEspia()
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(CitaNoEncontrada):
        cancelar(99)

    assert espia.enviados == []


def test_cancelar_cita_pasada_no_envia_sms():
    repo = RepositorioEnMemoria()
    espia = NotificadorEspia()

    cita = ReservarCita(repo, espia, RelojFijo(AHORA))(
        "Paciente Uno", "600111222", "dermatologia", LUNES_10
    )

    cancelar = CancelarCita(repo, espia, RelojFijo(cita.inicio + timedelta(minutes=1)))

    with pytest.raises(OperacionNoPermitida):
        cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "activa"
    assert len(espia.enviados) == 1


def test_cancelar_cita_ya_cancelada_no_envia_otro_sms():
    repo = RepositorioEnMemoria()
    espia = NotificadorEspia()

    cita = ReservarCita(repo, espia, RelojFijo(AHORA))(
        "Paciente Uno", "600111222", "dermatologia", LUNES_10
    )

    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))
    cancelar(cita.id)

    mensajes_tras_primera_cancelacion = len(espia.enviados)

    with pytest.raises(OperacionNoPermitida):
        cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "cancelada"
    assert len(espia.enviados) == mensajes_tras_primera_cancelacion
    assert espia.enviados[-1][1] == "Cita cancelada"


def test_sin_profesionales_libres_no_envia_sms_adicionales(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)

    with pytest.raises(SinDisponibilidad):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert len(espia.enviados) == 2
