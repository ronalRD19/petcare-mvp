"""App Flask: sirve el frontend y expone la API de PetCare."""
from datetime import datetime
from pathlib import Path
from typing import Callable
from uuid import uuid4

from flask import Flask, g, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from petcare.api import rutas, rutas_cuenta  # noqa: F401
from petcare.infraestructura.base_datos import (RepoMascotas,
                                                RepoServicios,
                                                RepoSolicitudes,
                                                RepoUsuarios, conectar)
from petcare.infraestructura.semilla import sembrar

FRONTEND = Path(__file__).resolve().parents[3] / "frontend"


def _contexto() -> str:
    return (f"[request_id={g.get('request_id', '-')}] "
            f"[user_id={g.get('usuario_id', '-')}]")


def _registrar_bordes(app: Flask) -> None:
    @app.before_request
    def entrar():
        if request.path.startswith("/api/"):
            g.request_id = uuid4().hex[:8]
            print(f"{_contexto()} Action=start {request.method} "
                  f"{request.path}")

    @app.after_request
    def salir(respuesta):
        if request.path.startswith("/api/"):
            motivo = g.get("motivo")
            estado = f"failed reason={motivo}" if motivo else "success"
            print(f"{_contexto()} Action=end "
                  f"status={respuesta.status_code} {estado}")
        return respuesta

    @app.errorhandler(HTTPException)
    def error_http(excepcion):
        if not request.path.startswith("/api/"):
            return excepcion
        g.motivo = excepcion.name.lower().replace(" ", "_")
        return jsonify({"error": g.motivo}), excepcion.code


def create_app(ruta_db: str = "petcare.db", secret_key: str = "dev",
               ahora: Callable[[], datetime] = datetime.now) -> Flask:
    app = Flask(__name__, static_folder=None)
    app.config.update(SECRET_KEY=secret_key, AHORA=ahora)
    db = conectar(ruta_db)
    sembrar(db, ahora())
    app.config["REPOS"] = {
        "usuarios": RepoUsuarios(db), "mascotas": RepoMascotas(db),
        "servicios": RepoServicios(db), "solicitudes": RepoSolicitudes(db),
    }
    _registrar_bordes(app)
    app.register_blueprint(rutas.bp, url_prefix="/api")

    @app.get("/")
    @app.get("/<path:archivo>")
    def frontend(archivo: str = "login.html"):
        return send_from_directory(FRONTEND, archivo)

    return app
