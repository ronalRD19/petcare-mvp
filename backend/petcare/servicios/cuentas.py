from petcare.dominio.cuentas import Mascota, Usuario
from petcare.dominio.result import Result


def registrar(datos: dict, repo_usuarios) -> Result:
    creado = Usuario.crear(datos.get("nombre"), datos.get("correo"),
                           datos.get("contrasena"))
    if not creado.ok:
        return creado
    if repo_usuarios.por_correo(creado.valor.correo):
        return Result.fallo("correo_duplicado")
    return Result.exito(repo_usuarios.guardar(creado.valor))


def autenticar(correo: str, contrasena: str, repo_usuarios) -> Result:
    usuario = repo_usuarios.por_correo(correo or "")
    if usuario is None or not usuario.verificar(contrasena):
        return Result.fallo("credenciales_invalidas")
    return Result.exito(usuario)


def agregar_mascota(usuario_id: int, datos: dict, repo_mascotas) -> Result:
    creada = Mascota.crear(usuario_id, datos)
    if not creada.ok:
        return creada
    return Result.exito(repo_mascotas.guardar(creada.valor))


def eliminar_mascota(usuario_id: int, mascota_id: int,
                     repo_mascotas) -> Result:
    mascota = repo_mascotas.por_id(mascota_id)
    if mascota is None or mascota.propietario_id != usuario_id:
        return Result.fallo("mascota_no_encontrada")
    if repo_mascotas.tiene_reservas_activas(mascota_id):
        return Result.fallo("mascota_con_reservas")
    repo_mascotas.eliminar(mascota_id)
    return Result.exito()
