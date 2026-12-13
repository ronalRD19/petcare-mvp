from datetime import date, datetime

import pytest

from petcare.dominio.solicitud import Solicitud

MARTES = date(2026, 12, 8)


def nueva(ahora, notas="", ocupados=frozenset(), hora="11:00"):
    return Solicitud.crear(1, 10, 100, MARTES, hora, notas, set(ocupados),
                           ahora)


def en_estado(estado, ahora):
    solicitud = nueva(ahora).valor
    solicitud.estado = estado
    return solicitud


def test_una_solicitud_nueva_queda_pendiente(ahora):
    resultado = nueva(ahora, notas="  Secar con toalla  ")

    assert resultado.ok is True
    assert resultado.valor.estado == "pendiente"
    assert resultado.valor.notas == "Secar con toalla"


def test_no_se_crea_si_el_horario_ya_esta_ocupado(ahora):
    assert nueva(ahora, ocupados={"11:00"}).error == "horario_ocupado"


def test_las_notas_no_pueden_pasar_de_300_caracteres(ahora):
    assert nueva(ahora, notas="x" * 301).error == "notas_muy_largas"


@pytest.mark.parametrize("estado, accion, esperado", [
    ("pendiente", "aceptar", "aceptada"),
    ("pendiente", "rechazar", "rechazada"),
    ("aceptada", "iniciar", "en_atencion"),
    ("en_atencion", "finalizar", "finalizada"),
])
def test_el_proveedor_avanza_el_estado(ahora, estado, accion, esperado):
    solicitud = en_estado(estado, ahora)

    assert solicitud.responder(accion).ok is True
    assert solicitud.estado == esperado


@pytest.mark.parametrize("estado, accion", [
    ("finalizada", "aceptar"), ("rechazada", "iniciar"),
    ("pendiente", "finalizar"), ("cancelada", "aceptar"),
])
def test_transiciones_no_permitidas(ahora, estado, accion):
    solicitud = en_estado(estado, ahora)

    resultado = solicitud.responder(accion)

    assert resultado.error == "transicion_invalida"
    assert solicitud.estado == estado


def test_accion_desconocida(ahora):
    assert en_estado("pendiente", ahora).responder("borrar").error == \
        "accion_invalida"


def test_cancelar_con_mas_de_12_horas_de_anticipacion(ahora):
    solicitud = en_estado("aceptada", ahora)

    assert solicitud.cancelar(datetime(2026, 12, 7, 22, 0)).ok is True
    assert solicitud.estado == "cancelada"


def test_no_se_cancela_a_menos_de_12_horas(ahora):
    solicitud = en_estado("pendiente", ahora)

    resultado = solicitud.cancelar(datetime(2026, 12, 8, 0, 1))

    assert resultado.error == "fuera_de_plazo"
    assert solicitud.estado == "pendiente"


def test_no_se_cancela_una_solicitud_finalizada(ahora):
    assert en_estado("finalizada", ahora).cancelar(ahora).error == \
        "transicion_invalida"
