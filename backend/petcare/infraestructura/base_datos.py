"""Persistencia en SQLite: esquema, conexión y repositorios."""
import sqlite3
from datetime import date, datetime

from petcare.dominio.cuentas import Mascota, Usuario
from petcare.dominio.solicitud import ACTIVAS, Solicitud

ESQUEMA = """
CREATE TABLE IF NOT EXISTS proveedores (
    id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, direccion TEXT,
    zona TEXT NOT NULL, telefono TEXT, correo TEXT);
CREATE TABLE IF NOT EXISTS servicios (
    id INTEGER PRIMARY KEY, proveedor_id INTEGER NOT NULL
    REFERENCES proveedores(id), nombre TEXT NOT NULL,
    categoria TEXT NOT NULL, precio INTEGER NOT NULL,
    duracion_min INTEGER NOT NULL, descripcion TEXT, condiciones TEXT);
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
    correo TEXT NOT NULL UNIQUE, hash_contrasena TEXT NOT NULL,
    rol TEXT NOT NULL DEFAULT 'propietario',
    proveedor_id INTEGER REFERENCES proveedores(id));
CREATE TABLE IF NOT EXISTS mascotas (
    id INTEGER PRIMARY KEY, propietario_id INTEGER NOT NULL
    REFERENCES usuarios(id), nombre TEXT NOT NULL, especie TEXT NOT NULL,
    raza TEXT, edad REAL, peso REAL, notas TEXT);
CREATE TABLE IF NOT EXISTS solicitudes (
    id INTEGER PRIMARY KEY, servicio_id INTEGER NOT NULL
    REFERENCES servicios(id), mascota_id INTEGER NOT NULL
    REFERENCES mascotas(id), propietario_id INTEGER NOT NULL
    REFERENCES usuarios(id), fecha TEXT NOT NULL, hora TEXT NOT NULL,
    notas TEXT, estado TEXT NOT NULL, creada TEXT NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS un_cupo_por_horario
    ON solicitudes(servicio_id, fecha, hora)
    WHERE estado IN ('pendiente', 'aceptada', 'en_atencion');
"""


def conectar(ruta: str) -> sqlite3.Connection:
    conexion = sqlite3.connect(ruta, check_same_thread=False)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    conexion.executescript(ESQUEMA)
    return conexion


class RepoUsuarios:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    def por_correo(self, correo: str) -> Usuario | None:
        fila = self.db.execute("SELECT * FROM usuarios WHERE correo = ?",
                               (correo.lower(),)).fetchone()
        return Usuario(**dict(fila)) if fila else None

    def por_id(self, usuario_id: int) -> Usuario | None:
        fila = self.db.execute("SELECT * FROM usuarios WHERE id = ?",
                               (usuario_id,)).fetchone()
        return Usuario(**dict(fila)) if fila else None

    def guardar(self, u: Usuario) -> Usuario:
        cursor = self.db.execute(
            "INSERT INTO usuarios (nombre, correo, hash_contrasena, rol, "
            "proveedor_id) VALUES (?, ?, ?, ?, ?)",
            (u.nombre, u.correo, u.hash_contrasena, u.rol, u.proveedor_id))
        self.db.commit()
        u.id = cursor.lastrowid
        return u


class RepoMascotas:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    def de_propietario(self, propietario_id: int) -> list[Mascota]:
        filas = self.db.execute(
            "SELECT * FROM mascotas WHERE propietario_id = ? ORDER BY id",
            (propietario_id,)).fetchall()
        return [Mascota(**dict(f)) for f in filas]

    def por_id(self, mascota_id: int) -> Mascota | None:
        fila = self.db.execute("SELECT * FROM mascotas WHERE id = ?",
                               (mascota_id,)).fetchone()
        return Mascota(**dict(fila)) if fila else None

    def guardar(self, m: Mascota) -> Mascota:
        cursor = self.db.execute(
            "INSERT INTO mascotas (propietario_id, nombre, especie, raza, "
            "edad, peso, notas) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (m.propietario_id, m.nombre, m.especie, m.raza, m.edad, m.peso,
             m.notas))
        self.db.commit()
        m.id = cursor.lastrowid
        return m

    def eliminar(self, mascota_id: int) -> None:
        self.db.execute("DELETE FROM mascotas WHERE id = ?", (mascota_id,))
        self.db.commit()

    def tiene_reservas_activas(self, mascota_id: int) -> bool:
        marcadores = ",".join("?" for _ in ACTIVAS)
        fila = self.db.execute(
            f"SELECT 1 FROM solicitudes WHERE mascota_id = ? AND estado IN "
            f"({marcadores})", (mascota_id, *ACTIVAS)).fetchone()
        return fila is not None


class RepoServicios:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    CONSULTA = ("SELECT s.*, p.nombre AS proveedor, p.zona, p.direccion, "
                "p.telefono, p.correo FROM servicios s "
                "JOIN proveedores p ON p.id = s.proveedor_id")

    def todos(self) -> list[dict]:
        return [dict(f) for f in self.db.execute(
            self.CONSULTA + " ORDER BY s.precio").fetchall()]

    def por_id(self, servicio_id: int) -> dict | None:
        fila = self.db.execute(self.CONSULTA + " WHERE s.id = ?",
                               (servicio_id,)).fetchone()
        return dict(fila) if fila else None


def _a_solicitud(fila: sqlite3.Row) -> Solicitud:
    datos = dict(fila)
    datos["fecha"] = date.fromisoformat(datos["fecha"])
    datos["creada"] = datetime.fromisoformat(datos["creada"])
    return Solicitud(**datos)


class RepoSolicitudes:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db

    def horas_ocupadas(self, servicio_id: int, fecha: date) -> set[str]:
        marcadores = ",".join("?" for _ in ACTIVAS)
        filas = self.db.execute(
            f"SELECT hora FROM solicitudes WHERE servicio_id = ? AND "
            f"fecha = ? AND estado IN ({marcadores})",
            (servicio_id, fecha.isoformat(), *ACTIVAS)).fetchall()
        return {f["hora"] for f in filas}

    def por_id(self, solicitud_id: int) -> Solicitud | None:
        fila = self.db.execute("SELECT * FROM solicitudes WHERE id = ?",
                               (solicitud_id,)).fetchone()
        return _a_solicitud(fila) if fila else None

    def guardar(self, s: Solicitud) -> bool:
        """Inserta o actualiza. False si otro ya tomó ese horario."""
        try:
            if s.id is None:
                cursor = self.db.execute(
                    "INSERT INTO solicitudes (servicio_id, mascota_id, "
                    "propietario_id, fecha, hora, notas, estado, creada) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (s.servicio_id, s.mascota_id, s.propietario_id,
                     s.fecha.isoformat(), s.hora, s.notas, s.estado,
                     s.creada.isoformat()))
                s.id = cursor.lastrowid
            else:
                self.db.execute("UPDATE solicitudes SET estado = ? "
                                "WHERE id = ?", (s.estado, s.id))
            self.db.commit()
            return True
        except sqlite3.IntegrityError:
            self.db.rollback()
            return False

    FILTROS = {"propietario": "so.propietario_id", "proveedor": "pr.id",
               "solicitud": "so.id"}

    def detalle(self, por: str, valor: int) -> list[dict]:
        """Solicitudes con datos de servicio, mascota y propietario."""
        consulta = (
            "SELECT so.*, se.nombre AS servicio, se.precio, se.categoria, "
            "pr.nombre AS proveedor, pr.id AS proveedor_id, "
            "m.nombre AS mascota, m.especie, m.peso, "
            "u.nombre AS propietario FROM solicitudes so "
            "JOIN servicios se ON se.id = so.servicio_id "
            "JOIN proveedores pr ON pr.id = se.proveedor_id "
            "JOIN mascotas m ON m.id = so.mascota_id "
            "JOIN usuarios u ON u.id = so.propietario_id "
            f"WHERE {self.FILTROS[por]} = ? ORDER BY so.fecha, so.hora")
        return [dict(f) for f in self.db.execute(consulta, (valor,))]
