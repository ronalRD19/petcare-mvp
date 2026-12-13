def test_agregar_y_listar_mascotas(laura):
    creada = laura.post("/api/mascotas", json={
        "nombre": "Toby", "especie": "Perro", "peso": 7})

    nombres = [m["nombre"] for m in laura.get("/api/mascotas").get_json()]
    assert creada.status_code == 201
    assert nombres == ["Max", "Luna", "Toby"]


def test_mascota_invalida_da_400(laura):
    respuesta = laura.post("/api/mascotas", json={
        "nombre": "Toby", "especie": "Perro", "peso": 500})

    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"] == "peso_invalido"


def test_no_se_elimina_una_mascota_con_reservas_activas(laura):
    max_id = laura.get("/api/mascotas").get_json()[0]["id"]

    respuesta = laura.delete(f"/api/mascotas/{max_id}")

    assert respuesta.status_code == 409


def test_registro_inicia_sesion(client):
    respuesta = client.post("/api/auth/registro", json={
        "nombre": "Andrés Ruiz", "correo": "andres@correo.com",
        "contrasena": "perros2026"})

    assert respuesta.status_code == 201
    assert client.get("/api/auth/yo").get_json()["nombre"] == "Andrés Ruiz"
    assert client.get("/api/mascotas").get_json() == []


def test_el_frontend_se_sirve_desde_flask(client):
    assert client.get("/").status_code == 200
    assert b"PetCare" in client.get("/buscar.html").data
