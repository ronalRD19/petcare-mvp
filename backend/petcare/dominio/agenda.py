"""Reglas de disponibilidad: qué horarios se pueden reservar."""
from datetime import date, datetime, timedelta

from petcare.dominio.result import Result

HORARIOS = ("08:00", "09:30", "11:00", "12:30", "14:00", "15:30", "17:00")
DIAS_MAXIMOS_ANTICIPACION = 30
DOMINGO = 6


def inicio_de(fecha: date, hora: str) -> datetime:
    horas, minutos = (int(parte) for parte in hora.split(":"))
    return datetime(fecha.year, fecha.month, fecha.day, horas, minutos)


def horarios_del_dia(fecha: date, ocupados: set[str],
                     ahora: datetime) -> list[dict]:
    """Los 7 horarios del día, marcando los ocupados o ya pasados."""
    if fecha.weekday() == DOMINGO:
        return []
    return [{"hora": hora,
             "disponible": hora not in ocupados
             and inicio_de(fecha, hora) > ahora}
            for hora in HORARIOS]


def validar_horario(fecha: date, hora: str, ocupados: set[str],
                    ahora: datetime) -> Result:
    """Verifica que el horario elegido todavía se pueda reservar."""
    if hora not in HORARIOS:
        return Result.fallo("horario_invalido")
    if fecha.weekday() == DOMINGO:
        return Result.fallo("dia_cerrado")
    if inicio_de(fecha, hora) <= ahora:
        return Result.fallo("fecha_pasada")
    limite = ahora.date() + timedelta(days=DIAS_MAXIMOS_ANTICIPACION)
    if fecha > limite:
        return Result.fallo("fecha_muy_lejana")
    if hora in ocupados:
        return Result.fallo("horario_ocupado")
    return Result.exito()
