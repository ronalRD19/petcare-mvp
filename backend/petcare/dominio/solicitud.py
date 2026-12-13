from dataclasses import dataclass
from datetime import date, datetime, timedelta

from petcare.dominio.agenda import inicio_de, validar_horario
from petcare.dominio.result import Result

LONGITUD_MAXIMA_NOTAS = 300
HORAS_MINIMAS_PARA_CANCELAR = 12
ACTIVAS = ("pendiente", "aceptada", "en_atencion")

TRANSICIONES_PROVEEDOR = {
    "aceptar": ("pendiente", "aceptada"),
    "rechazar": ("pendiente", "rechazada"),
    "iniciar": ("aceptada", "en_atencion"),
    "finalizar": ("en_atencion", "finalizada"),
}


@dataclass
class Solicitud:
    """Reserva de un servicio para una mascota, con su ciclo de estados."""

    id: int | None
    servicio_id: int
    mascota_id: int
    propietario_id: int
    fecha: date
    hora: str
    notas: str
    estado: str
    creada: datetime

    @classmethod
    def crear(cls, servicio_id: int, mascota_id: int, propietario_id: int,
              fecha: date, hora: str, notas: str, ocupados: set[str],
              ahora: datetime) -> Result:
        notas = (notas or "").strip()
        if len(notas) > LONGITUD_MAXIMA_NOTAS:
            return Result.fallo("notas_muy_largas")
        horario = validar_horario(fecha, hora, ocupados, ahora)
        if not horario.ok:
            return horario
        return Result.exito(cls(None, servicio_id, mascota_id,
                                propietario_id, fecha, hora, notas,
                                "pendiente", ahora))

    def responder(self, accion: str) -> Result:
        """Acción del proveedor: aceptar, rechazar, iniciar o finalizar."""
        transicion = TRANSICIONES_PROVEEDOR.get(accion)
        if transicion is None:
            return Result.fallo("accion_invalida")
        desde, hacia = transicion
        if self.estado != desde:
            return Result.fallo("transicion_invalida")
        self.estado = hacia
        return Result.exito(self)

    def cancelar(self, ahora: datetime) -> Result:
        """El propietario cancela sin costo hasta 12 horas antes."""
        if self.estado not in ("pendiente", "aceptada"):
            return Result.fallo("transicion_invalida")
        limite = inicio_de(self.fecha, self.hora) - timedelta(
            hours=HORAS_MINIMAS_PARA_CANCELAR)
        if ahora > limite:
            return Result.fallo("fuera_de_plazo")
        self.estado = "cancelada"
        return Result.exito(self)
