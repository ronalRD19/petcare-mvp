"""Búsqueda de servicios con filtros y disponibilidad (HU-01)."""
from datetime import date, datetime

from petcare.dominio.agenda import horarios_del_dia


def primer_cupo(servicio_id: int, fecha: date, repo_solicitudes,
                ahora: datetime) -> str | None:
    ocupados = repo_solicitudes.horas_ocupadas(servicio_id, fecha)
    libres = [h["hora"] for h in horarios_del_dia(fecha, ocupados, ahora)
              if h["disponible"]]
    return libres[0] if libres else None


def _pasa_filtros(servicio: dict, categoria: str | None, zona: str | None,
                  precio_max: int | None) -> bool:
    if categoria and servicio["categoria"] != categoria:
        return False
    if zona and servicio["zona"] != zona:
        return False
    return precio_max is None or servicio["precio"] <= precio_max


def buscar(repo_servicios, repo_solicitudes, ahora: datetime, fecha: date,
           categoria: str | None = None, zona: str | None = None,
           precio_max: int | None = None,
           solo_con_cupo: bool = False) -> list[dict]:
    """Servicios que cumplen los filtros, con su primer cupo del día."""
    resultados = []
    for servicio in repo_servicios.todos():
        if not _pasa_filtros(servicio, categoria, zona, precio_max):
            continue
        cupo = primer_cupo(servicio["id"], fecha, repo_solicitudes, ahora)
        if solo_con_cupo and cupo is None:
            continue
        resultados.append({**servicio, "primer_cupo": cupo})
    return resultados
