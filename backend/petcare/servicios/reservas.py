"""Casos de uso de la funcionalidad principal: reservar un servicio."""
from datetime import date, datetime

from petcare.dominio.result import Result
from petcare.dominio.solicitud import Solicitud


def solicitar(usuario_id: int, datos: dict, repos: dict,
              ahora: datetime) -> Result:
    """Crea la solicitud si la mascota es del usuario y hay cupo."""
    servicio = repos["servicios"].por_id(datos.get("servicio_id"))
    if servicio is None:
        return Result.fallo("servicio_no_encontrado")
    mascota = repos["mascotas"].por_id(datos.get("mascota_id"))
    if mascota is None or mascota.propietario_id != usuario_id:
        return Result.fallo("mascota_no_encontrada")
    try:
        fecha = date.fromisoformat(datos.get("fecha") or "")
    except ValueError:
        return Result.fallo("fecha_invalida")
    ocupados = repos["solicitudes"].horas_ocupadas(servicio["id"], fecha)
    creada = Solicitud.crear(servicio["id"], mascota.id, usuario_id, fecha,
                             datos.get("hora"), datos.get("notas"),
                             ocupados, ahora)
    if not creada.ok:
        return creada
    if not repos["solicitudes"].guardar(creada.valor):
        return Result.fallo("horario_ocupado")
    return creada


def cancelar(usuario_id: int, solicitud_id: int, repo_solicitudes,
             ahora: datetime) -> Result:
    solicitud = repo_solicitudes.por_id(solicitud_id)
    if solicitud is None or solicitud.propietario_id != usuario_id:
        return Result.fallo("solicitud_no_encontrada")
    cancelada = solicitud.cancelar(ahora)
    if cancelada.ok:
        repo_solicitudes.guardar(solicitud)
    return cancelada


def responder(proveedor_id: int, solicitud_id: int, accion: str,
              repos: dict) -> Result:
    """El proveedor acepta, rechaza, inicia o finaliza (HU-06)."""
    solicitud = repos["solicitudes"].por_id(solicitud_id)
    if solicitud is None:
        return Result.fallo("solicitud_no_encontrada")
    servicio = repos["servicios"].por_id(solicitud.servicio_id)
    if servicio["proveedor_id"] != proveedor_id:
        return Result.fallo("solicitud_no_encontrada")
    respondida = solicitud.responder(accion)
    if respondida.ok:
        repos["solicitudes"].guardar(solicitud)
    return respondida
