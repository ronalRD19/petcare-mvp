import pytest

from petcare.api import create_app
from petcare.infraestructura.semilla import CONTRASENA_DEMO
from tests.conftest import LUNES


@pytest.fixture
def app(tmp_path):
    return create_app(str(tmp_path / "prueba.db"), secret_key="prueba",
                      ahora=lambda: LUNES)


@pytest.fixture
def client(app):
    return app.test_client()


def ingresar(client, correo):
    return client.post("/api/auth/login", json={
        "correo": correo, "contrasena": CONTRASENA_DEMO})


@pytest.fixture
def laura(client):
    ingresar(client, "laura@petcare.co")
    return client


@pytest.fixture
def proveedor(app):
    otro = app.test_client()
    ingresar(otro, "peludos@petcare.co")
    return otro
