from datetime import date, datetime

import pytest

from petcare.dominio.agenda import HORARIOS, horarios_del_dia, validar_horario

MARTES = date(2026, 12, 8)
DOMINGO = date(2026, 12, 13)


def test_dia_habil_tiene_siete_horarios_libres(ahora):
    horarios = horarios_del_dia(MARTES, set(), ahora)

    assert [h["hora"] for h in horarios] == list(HORARIOS)
    assert all(h["disponible"] for h in horarios)


def test_horario_ocupado_aparece_no_disponible(ahora):
    horarios = horarios_del_dia(MARTES, {"09:30"}, ahora)

    assert {h["hora"]: h["disponible"] for h in horarios}["09:30"] is False


def test_los_horarios_que_ya_pasaron_hoy_no_estan_disponibles(ahora):
    horarios = horarios_del_dia(ahora.date(), set(), ahora)

    libres = [h["hora"] for h in horarios if h["disponible"]]
    assert libres[0] == "09:30"


def test_el_domingo_no_hay_atencion(ahora):
    assert horarios_del_dia(DOMINGO, set(), ahora) == []


def test_reservar_un_horario_libre_es_valido(ahora):
    assert validar_horario(MARTES, "11:00", set(), ahora).ok is True


@pytest.mark.parametrize("fecha, hora, ocupados, error", [
    (MARTES, "10:15", set(), "horario_invalido"),
    (DOMINGO, "11:00", set(), "dia_cerrado"),
    (date(2026, 12, 7), "08:00", set(), "fecha_pasada"),
    (date(2026, 12, 1), "11:00", set(), "fecha_pasada"),
    (date(2027, 1, 20), "11:00", set(), "fecha_muy_lejana"),
    (MARTES, "11:00", {"11:00"}, "horario_ocupado"),
])
def test_horarios_que_no_se_pueden_reservar(ahora, fecha, hora, ocupados,
                                            error):
    resultado = validar_horario(fecha, hora, ocupados, ahora)

    assert resultado.ok is False
    assert resultado.error == error


def test_se_puede_reservar_hasta_30_dias_despues(ahora):
    assert validar_horario(date(2027, 1, 6), "11:00", set(),
                           ahora).ok is True
    assert validar_horario(date(2026, 12, 7), "09:30", set(),
                           datetime(2026, 12, 7, 9, 29)).ok is True
