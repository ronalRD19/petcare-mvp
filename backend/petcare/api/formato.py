"""Formato JSON que recibe el frontend."""


def usuario(u) -> dict:
    return {"id": u.id, "nombre": u.nombre, "correo": u.correo,
            "rol": u.rol}


def servicio(s: dict) -> dict:
    claves = ("id", "nombre", "categoria", "precio", "duracion_min",
              "descripcion", "condiciones", "proveedor", "zona",
              "direccion", "telefono", "correo", "primer_cupo")
    return {clave: s.get(clave) for clave in claves}


def mascota(m) -> dict:
    return {"id": m.id, "nombre": m.nombre, "especie": m.especie,
            "raza": m.raza, "edad": m.edad, "peso": m.peso,
            "notas": m.notas}


def solicitud(f: dict) -> dict:
    claves = ("id", "servicio_id", "servicio", "categoria", "precio",
              "proveedor", "mascota", "especie", "peso", "propietario",
              "fecha", "hora", "notas", "estado", "creada")
    return {clave: f.get(clave) for clave in claves}
