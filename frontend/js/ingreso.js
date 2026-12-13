// Login y registro contra la API. Al entrar, cada rol va a su panel.
(function () {
  const formulario = document.querySelector("form");
  const avisos = document.getElementById("avisos");
  const esRegistro = Boolean(document.getElementById("nombre"));
  const volver = new URLSearchParams(location.search).get("volver");

  formulario.addEventListener("submit", async (evento) => {
    const invalido = evento.defaultPrevented;
    evento.preventDefault();
    if (invalido) return;
    const datos = {
      correo: document.getElementById("email").value,
      contrasena: document.getElementById("pass").value,
    };
    if (esRegistro) datos.nombre = document.getElementById("nombre").value;
    const ruta = esRegistro ? "/auth/registro" : "/auth/login";
    const { ok, datos: respuesta } = await PetCare.api(ruta, { method: "POST", body: datos });
    if (!ok) {
      PetCare.aviso(avisos, PetCare.mensaje(respuesta));
      return;
    }
    if (esRegistro) location.href = "mascotas.html?bienvenida=1";
    else if (respuesta.rol === "proveedor") location.href = "proveedor.html";
    else location.href = volver || "panel.html";
  });
})();
