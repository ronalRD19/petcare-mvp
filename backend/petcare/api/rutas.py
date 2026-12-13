"""Endpoints de la API. Cada ruta traduce un Result a HTTP."""
from datetime import date
from functools import wraps

from flask import Blueprint, current_app, g, jsonify, request, session

from petcare.api import formato as js
from petcare.dominio.agenda import horarios_del_dia
from petcare.dominio.result import Result
from petcare.servicios import catalogo, cuentas

bp = Blueprint("api", __name__)

ESTADOS_ERROR = {
    "credenciales_invalidas": 401, "no_autenticado": 401,
    "no_autorizado": 403, "servicio_no_encontrado": 404,
    "mascota_no_encontrada": 404, "solicitud_no_encontrada": 404,
    "correo_duplicado": 409, "horario_ocupado": 409,
    "transicion_invalida": 409, "fuera_de_plazo": 409,
    "mascota_con_reservas": 409,
}


def repo(nombre: str):
    return current_app.config["REPOS"][nombre]


def ahora():
    return current_app.config["AHORA"]()


def error(codigo: str):
    g.motivo = codigo
    return jsonify({"error": codigo}), ESTADOS_ERROR.get(codigo, 400)


def responder(resultado: Result, serializar, estado: int = 200):
    if not resultado.ok:
        return error(resultado.error)
    return jsonify(serializar(resultado.valor)), estado


def cuerpo() -> dict:
    datos = request.get_json(silent=True)
    return datos if isinstance(datos, dict) else {}


def requiere(rol: str | None = None):
    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            usuario = repo("usuarios").por_id(session.get("usuario_id"))
            if usuario is None:
                return error("no_autenticado")
            g.usuario, g.usuario_id = usuario, usuario.id
            if rol and usuario.rol != rol:
                return error("no_autorizado")
            return vista(*args, **kwargs)
        return envoltura
    return decorador


def fecha_de_consulta() -> date | None:
    texto = request.args.get("fecha")
    if not texto:
        return ahora().date()
    try:
        return date.fromisoformat(texto)
    except ValueError:
        return None


@bp.post("/auth/registro")
def registro():
    registrado = cuentas.registrar(cuerpo(), repo("usuarios"))
    if registrado.ok:
        session["usuario_id"] = registrado.valor.id
    return responder(registrado, js.usuario, 201)


@bp.post("/auth/login")
def login():
    datos = cuerpo()
    autenticado = cuentas.autenticar(datos.get("correo"),
                                     datos.get("contrasena"),
                                     repo("usuarios"))
    if autenticado.ok:
        session["usuario_id"] = autenticado.valor.id
    return responder(autenticado, js.usuario)


@bp.post("/auth/salir")
def salir():
    session.clear()
    return jsonify({"ok": True})


@bp.get("/auth/yo")
@requiere()
def yo():
    return jsonify(js.usuario(g.usuario))


@bp.get("/servicios")
def servicios():
    fecha = fecha_de_consulta()
    if fecha is None:
        return error("fecha_invalida")
    precio = request.args.get("precio_max", type=int)
    lista = catalogo.buscar(
        repo("servicios"), repo("solicitudes"), ahora(), fecha,
        request.args.get("categoria") or None,
        request.args.get("zona") or None, precio,
        request.args.get("solo_con_cupo") == "1")
    return jsonify([js.servicio(s) for s in lista])


@bp.get("/servicios/<int:servicio_id>")
def servicio(servicio_id: int):
    encontrado = repo("servicios").por_id(servicio_id)
    if encontrado is None:
        return error("servicio_no_encontrado")
    fecha = fecha_de_consulta()
    if fecha is None:
        return error("fecha_invalida")
    cupo = catalogo.primer_cupo(servicio_id, fecha,
                                repo("solicitudes"), ahora())
    return jsonify(js.servicio({**encontrado, "primer_cupo": cupo}))


@bp.get("/servicios/<int:servicio_id>/horarios")
def horarios(servicio_id: int):
    if repo("servicios").por_id(servicio_id) is None:
        return error("servicio_no_encontrado")
    fecha = fecha_de_consulta()
    if fecha is None:
        return error("fecha_invalida")
    ocupados = repo("solicitudes").horas_ocupadas(servicio_id, fecha)
    return jsonify(horarios_del_dia(fecha, ocupados, ahora()))
