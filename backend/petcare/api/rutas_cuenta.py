"""Mascotas y solicitudes del usuario con sesión."""
from flask import g, jsonify

from petcare.api import formato as js
from petcare.api.rutas import (ahora, bp, cuerpo, error, repo, requiere,
                               responder)
from petcare.servicios import cuentas, reservas


@bp.get("/mascotas")
@requiere("propietario")
def mascotas():
    lista = repo("mascotas").de_propietario(g.usuario_id)
    return jsonify([js.mascota(m) for m in lista])


@bp.post("/mascotas")
@requiere("propietario")
def agregar_mascota():
    creada = cuentas.agregar_mascota(g.usuario_id, cuerpo(),
                                     repo("mascotas"))
    return responder(creada, js.mascota, 201)


@bp.delete("/mascotas/<int:mascota_id>")
@requiere("propietario")
def eliminar_mascota(mascota_id: int):
    eliminada = cuentas.eliminar_mascota(g.usuario_id, mascota_id,
                                         repo("mascotas"))
    return responder(eliminada, lambda _: {"ok": True})


def _detalle(solicitud) -> dict:
    return repo("solicitudes").detalle("solicitud", solicitud.id)[0]


@bp.post("/solicitudes")
@requiere("propietario")
def solicitar():
    repos = {n: repo(n) for n in ("servicios", "mascotas", "solicitudes")}
    creada = reservas.solicitar(g.usuario_id, cuerpo(), repos, ahora())
    return responder(creada, lambda s: js.solicitud(_detalle(s)), 201)


@bp.get("/solicitudes")
@requiere()
def solicitudes():
    if g.usuario.rol == "proveedor":
        filas = repo("solicitudes").detalle("proveedor",
                                            g.usuario.proveedor_id)
    else:
        filas = repo("solicitudes").detalle("propietario", g.usuario_id)
    return jsonify([js.solicitud(f) for f in filas])


@bp.get("/solicitudes/<int:solicitud_id>")
@requiere()
def una_solicitud(solicitud_id: int):
    filas = repo("solicitudes").detalle("solicitud", solicitud_id)
    visibles = [f for f in filas
                if f["propietario_id"] == g.usuario_id
                or f["proveedor_id"] == g.usuario.proveedor_id]
    if not visibles:
        return error("solicitud_no_encontrada")
    return jsonify(js.solicitud(visibles[0]))


@bp.post("/solicitudes/<int:solicitud_id>/cancelar")
@requiere("propietario")
def cancelar(solicitud_id: int):
    cancelada = reservas.cancelar(g.usuario_id, solicitud_id,
                                  repo("solicitudes"), ahora())
    return responder(cancelada, lambda s: js.solicitud(_detalle(s)))


@bp.post("/solicitudes/<int:solicitud_id>/<accion>")
@requiere("proveedor")
def responder_solicitud(solicitud_id: int, accion: str):
    repos = {n: repo(n) for n in ("servicios", "solicitudes")}
    respondida = reservas.responder(g.usuario.proveedor_id, solicitud_id,
                                    accion, repos)
    return responder(respondida, lambda s: js.solicitud(_detalle(s)))
