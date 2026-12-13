"""Usuarios y mascotas: validaciones de los formularios (HU-04)."""
import hashlib
import hmac
import re
import secrets
from dataclasses import dataclass

from petcare.dominio.result import Result

PATRON_CORREO = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]{2,}")
ESPECIES = ("Perro", "Gato", "Otro")
ITERACIONES_HASH = 100_000


def _hash(contrasena: str, sal: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", contrasena.encode(), sal.encode(),
                               ITERACIONES_HASH).hex()


@dataclass
class Usuario:
    id: int | None
    nombre: str
    correo: str
    hash_contrasena: str
    rol: str = "propietario"
    proveedor_id: int | None = None

    @classmethod
    def crear(cls, nombre: str, correo: str, contrasena: str) -> Result:
        nombre, correo = (nombre or "").strip(), (correo or "").strip()
        if len(nombre) < 3:
            return Result.fallo("nombre_invalido")
        if not PATRON_CORREO.fullmatch(correo):
            return Result.fallo("correo_invalido")
        contrasena = contrasena or ""
        if len(contrasena) < 8 or not re.search(r"\d", contrasena):
            return Result.fallo("contrasena_debil")
        sal = secrets.token_hex(16)
        return Result.exito(cls(None, nombre, correo.lower(),
                                f"{sal}${_hash(contrasena, sal)}"))

    def verificar(self, contrasena: str) -> bool:
        sal, esperado = self.hash_contrasena.split("$", 1)
        return hmac.compare_digest(_hash(contrasena or "", sal), esperado)


def _numero_en_rango(valor, minimo: float, maximo: float) -> bool:
    if valor in (None, ""):
        return True
    try:
        return minimo <= float(valor) <= maximo
    except (TypeError, ValueError):
        return False


@dataclass
class Mascota:
    id: int | None
    propietario_id: int
    nombre: str
    especie: str
    raza: str
    edad: float | None
    peso: float | None
    notas: str

    @classmethod
    def crear(cls, propietario_id: int, datos: dict) -> Result:
        nombre = (datos.get("nombre") or "").strip()
        if not nombre:
            return Result.fallo("nombre_mascota_requerido")
        if datos.get("especie") not in ESPECIES:
            return Result.fallo("especie_invalida")
        if not _numero_en_rango(datos.get("edad"), 0, 30):
            return Result.fallo("edad_invalida")
        if not _numero_en_rango(datos.get("peso"), 0.1, 100):
            return Result.fallo("peso_invalido")
        edad, peso = datos.get("edad"), datos.get("peso")
        return Result.exito(cls(
            None, propietario_id, nombre, datos["especie"],
            (datos.get("raza") or "").strip(),
            float(edad) if edad not in (None, "") else None,
            float(peso) if peso not in (None, "") else None,
            (datos.get("notas") or "").strip()))
