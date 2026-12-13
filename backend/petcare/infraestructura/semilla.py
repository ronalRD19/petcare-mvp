"""Datos de demostración: proveedores, servicios y usuarios de prueba."""
from datetime import datetime, timedelta

from petcare.dominio.cuentas import Mascota, Usuario
from petcare.dominio.solicitud import Solicitud
from petcare.infraestructura.base_datos import (RepoMascotas,
                                                RepoSolicitudes,
                                                RepoUsuarios)

CONTRASENA_DEMO = "petcare2026"

PROVEEDORES = [
    (1, "Peludos Spa", "Cl. 63 # 9-20", "Chapinero", "601 555 0123",
     "hola@peludosspa.co"),
    (2, "Pet Glam", "Cra. 15 # 119-40", "Usaquén", "601 555 0456",
     "citas@petglam.co"),
    (3, "Huellas Limpias", "Cl. 39 # 19-12", "Teusaquillo", "601 555 0789",
     "contacto@huellaslimpias.co"),
    (4, "VetSalud 24h", "Av. Suba # 115-30", "Suba", "601 555 0912",
     "agenda@vetsalud.co"),
    (5, "Huellitas Paseadores", "Cl. 85 # 11-05", "Chapinero",
     "300 555 0145", "paseos@huellitas.co"),
    (6, "Casa Patitas", "Cra. 7 # 140-60", "Usaquén", "601 555 0678",
     "reservas@casapatitas.co"),
]

SERVICIOS = [
    (1, 1, "Baño y corte", "Peluquería", 45000, 90,
     "Baño con champú neutro, corte según la raza, corte de uñas y "
     "limpieza de oídos."),
    (2, 2, "Baño medicado", "Peluquería", 55000, 75,
     "Baño con champú medicado para piel sensible o con alergias."),
    (3, 3, "Baño y secado", "Peluquería", 38000, 60,
     "Baño, secado y cepillado. Ideal para mantenimiento mensual."),
    (4, 4, "Consulta general", "Veterinaria", 70000, 30,
     "Valoración general, peso, revisión de piel, oídos y dientes."),
    (5, 4, "Vacunación", "Veterinaria", 60000, 20,
     "Aplicación de vacuna según el plan de tu mascota, con carné."),
    (6, 5, "Paseo grupal 1 h", "Paseo", 20000, 60,
     "Paseo en grupo de máximo 5 perros por el parque de la 93."),
    (7, 5, "Paseo individual 1 h", "Paseo", 32000, 60,
     "Paseo solo con tu perro, ideal para perros reactivos."),
    (8, 6, "Guardería por día", "Cuidado temporal", 50000, 480,
     "Cuidado de 8 a. m. a 4 p. m. con juego, descanso y fotos."),
]

CONDICIONES = ("Llevar a la mascota con correa o guacal. Cancelación sin "
               "costo hasta 12 horas antes.")


def _usuario(repo: RepoUsuarios, nombre: str, correo: str, rol: str,
             proveedor_id: int | None = None) -> Usuario:
    usuario = Usuario.crear(nombre, correo, CONTRASENA_DEMO).valor
    usuario.rol, usuario.proveedor_id = rol, proveedor_id
    return repo.guardar(usuario)


def _proxima_fecha_habil(ahora: datetime, dias: int):
    fecha = ahora.date() + timedelta(days=dias)
    return fecha + timedelta(days=1) if fecha.weekday() == 6 else fecha


def sembrar(db, ahora: datetime) -> None:
    """Carga los datos solo si la base está vacía."""
    if db.execute("SELECT COUNT(*) FROM proveedores").fetchone()[0]:
        return
    db.executemany("INSERT INTO proveedores VALUES (?, ?, ?, ?, ?, ?)",
                   PROVEEDORES)
    db.executemany(
        "INSERT INTO servicios (id, proveedor_id, nombre, categoria, "
        "precio, duracion_min, descripcion, condiciones) "
        f"VALUES (?, ?, ?, ?, ?, ?, ?, '{CONDICIONES}')", SERVICIOS)
    db.commit()
    usuarios = RepoUsuarios(db)
    laura = _usuario(usuarios, "Laura Gómez", "laura@petcare.co",
                     "propietario")
    _usuario(usuarios, "Peludos Spa", "peludos@petcare.co", "proveedor", 1)
    mascotas = RepoMascotas(db)
    max_ = mascotas.guardar(Mascota.crear(laura.id, {
        "nombre": "Max", "especie": "Perro", "raza": "Criollo", "edad": 4,
        "peso": 18, "notas": "Le da miedo el secador."}).valor)
    mascotas.guardar(Mascota.crear(laura.id, {
        "nombre": "Luna", "especie": "Gato", "raza": "Mestiza", "edad": 2,
        "peso": 4, "notas": "Esterilizada."}).valor)
    reserva = Solicitud.crear(1, max_.id, laura.id,
                              _proxima_fecha_habil(ahora, 3), "11:00",
                              "Secar con toalla, por favor.", set(),
                              ahora).valor
    RepoSolicitudes(db).guardar(reserva)
