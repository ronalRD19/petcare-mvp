MARTES = "2026-12-08"


def mascota_max(client):
    return client.get("/api/mascotas").get_json()[0]["id"]


def reservar(client, hora="09:30", fecha=MARTES, servicio_id=1):
    return client.post("/api/solicitudes", json={
        "servicio_id": servicio_id, "mascota_id": mascota_max(client),
        "fecha": fecha, "hora": hora, "notas": "Secar con toalla"})


def test_login_correcto_e_incorrecto(client):
    malo = client.post("/api/auth/login",
                       json={"correo": "laura@petcare.co",
                             "contrasena": "mala"})
    bueno = client.post("/api/auth/login",
                        json={"correo": "laura@petcare.co",
                              "contrasena": "petcare2026"})

    assert malo.status_code == 401
    assert bueno.get_json()["rol"] == "propietario"


def test_buscar_filtra_por_categoria_zona_y_precio(client):
    respuesta = client.get("/api/servicios?categoria=Peluquería"
                           "&precio_max=50000")

    nombres = [s["nombre"] for s in respuesta.get_json()]
    assert nombres == ["Baño y secado", "Baño y corte"]


def test_horarios_marcan_el_cupo_ocupado(laura):
    reservar(laura)

    horarios = laura.get(f"/api/servicios/1/horarios?fecha={MARTES}")

    estado = {h["hora"]: h["disponible"] for h in horarios.get_json()}
    assert estado["09:30"] is False
    assert estado["11:00"] is True


def test_reservar_crea_la_solicitud_pendiente(laura):
    respuesta = reservar(laura)

    cuerpo = respuesta.get_json()
    assert respuesta.status_code == 201
    assert cuerpo["estado"] == "pendiente"
    assert cuerpo["servicio"] == "Baño y corte"
    assert cuerpo["mascota"] == "Max"


def test_dos_reservas_al_mismo_horario_la_segunda_da_409(laura):
    reservar(laura)

    segunda = reservar(laura)

    assert segunda.status_code == 409
    assert segunda.get_json()["error"] == "horario_ocupado"


def test_reservar_sin_sesion_da_401(client):
    respuesta = client.post("/api/solicitudes", json={})

    assert respuesta.status_code == 401


def test_no_se_reserva_con_mascota_ajena(laura):
    respuesta = laura.post("/api/solicitudes", json={
        "servicio_id": 1, "mascota_id": 999, "fecha": MARTES,
        "hora": "09:30"})

    assert respuesta.status_code == 404


def test_reservar_un_domingo_da_400(laura):
    respuesta = reservar(laura, fecha="2026-12-13")

    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"] == "dia_cerrado"


def test_el_proveedor_acepta_y_el_propietario_lo_ve(laura, proveedor):
    solicitud_id = reservar(laura).get_json()["id"]

    aceptada = proveedor.post(f"/api/solicitudes/{solicitud_id}/aceptar")
    mias = laura.get("/api/solicitudes").get_json()

    assert aceptada.get_json()["estado"] == "aceptada"
    assert {s["id"]: s["estado"] for s in mias}[solicitud_id] == "aceptada"


def test_rechazar_libera_el_horario(laura, proveedor):
    solicitud_id = reservar(laura).get_json()["id"]
    proveedor.post(f"/api/solicitudes/{solicitud_id}/rechazar")

    otra = reservar(laura)

    assert otra.status_code == 201


def test_el_propietario_no_puede_aceptar(laura):
    solicitud_id = reservar(laura).get_json()["id"]

    respuesta = laura.post(f"/api/solicitudes/{solicitud_id}/aceptar")

    assert respuesta.status_code == 403


def test_cancelar_con_anticipacion(laura):
    solicitud_id = reservar(laura).get_json()["id"]

    respuesta = laura.post(f"/api/solicitudes/{solicitud_id}/cancelar")

    assert respuesta.get_json()["estado"] == "cancelada"


def test_el_proveedor_solo_ve_las_solicitudes_de_sus_servicios(
        laura, proveedor):
    reservar(laura, servicio_id=4)

    recibidas = proveedor.get("/api/solicitudes").get_json()

    assert {s["proveedor"] for s in recibidas} == {"Peludos Spa"}
