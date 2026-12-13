import pytest

from petcare.dominio.cuentas import Mascota, Usuario


def test_usuario_valido_guarda_la_contrasena_con_hash():
    usuario = Usuario.crear("Laura Gómez", "Laura@Correo.com",
                            "clave1234").valor

    assert usuario.correo == "laura@correo.com"
    assert "clave1234" not in usuario.hash_contrasena
    assert usuario.verificar("clave1234") is True
    assert usuario.verificar("otra12345") is False


@pytest.mark.parametrize("nombre, correo, clave, error", [
    ("Lu", "lu@correo.com", "clave1234", "nombre_invalido"),
    ("Laura", "laura@correo", "clave1234", "correo_invalido"),
    ("Laura", "laura@correo.com", "corta1", "contrasena_debil"),
    ("Laura", "laura@correo.com", "sinnumeros", "contrasena_debil"),
])
def test_datos_de_registro_invalidos(nombre, correo, clave, error):
    assert Usuario.crear(nombre, correo, clave).error == error


def test_mascota_valida():
    mascota = Mascota.crear(1, {"nombre": " Max ", "especie": "Perro",
                                "edad": "4", "peso": 18}).valor

    assert mascota.nombre == "Max"
    assert mascota.edad == 4.0
    assert mascota.peso == 18.0


@pytest.mark.parametrize("datos, error", [
    ({"nombre": "", "especie": "Perro"}, "nombre_mascota_requerido"),
    ({"nombre": "Max", "especie": "Dragón"}, "especie_invalida"),
    ({"nombre": "Max", "especie": "Perro", "edad": 31}, "edad_invalida"),
    ({"nombre": "Max", "especie": "Perro", "peso": 0}, "peso_invalido"),
    ({"nombre": "Max", "especie": "Perro", "peso": "mucho"},
     "peso_invalido"),
])
def test_mascota_invalida(datos, error):
    assert Mascota.crear(1, datos).error == error
