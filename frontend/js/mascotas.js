// Mis mascotas: listar, agregar y eliminar contra la API.
(async function () {
  if (!(await PetCare.exigirSesion("propietario"))) return;
  const lista = document.getElementById("lista-mascotas");
  const formulario = document.getElementById("form-mascota");
  const avisos = document.getElementById("avisos");
  if (new URLSearchParams(location.search).has("bienvenida")) {
    PetCare.aviso(avisos, "¡Cuenta creada! Agrega tu primera mascota para poder reservar.", "ok");
  }

  function tarjeta(m) {
    const detalle = [m.especie, m.raza, m.edad != null ? `${m.edad} años` : "", m.peso ? `${m.peso} kg` : ""]
      .filter(Boolean).join(" · ");
    return `<article class="card row between"><div class="row"><span class="avatar avatar-lg esp-${PetCare.escapar(m.especie)}">${PetCare.escapar(m.nombre[0])}</span>
      <div><h3 style="margin:0">${PetCare.escapar(m.nombre)}</h3><small>${PetCare.escapar(detalle)}</small>
      ${m.notas ? `<br><small>Notas: ${PetCare.escapar(m.notas)}</small>` : ""}</div></div>
      <button class="btn btn-danger btn-sm" data-eliminar="${m.id}">Eliminar</button></article>`;
  }

  async function cargar() {
    const { datos } = await PetCare.api("/mascotas");
    lista.innerHTML = datos.map(tarjeta).join("") || '<p class="muted">Todavía no tienes mascotas registradas.</p>';
  }

  formulario.addEventListener("submit", async (evento) => {
    const invalido = evento.defaultPrevented;
    evento.preventDefault();
    if (invalido) return;
    const valor = (id) => document.getElementById(id).value;
    const { ok, datos } = await PetCare.api("/mascotas", {
      method: "POST",
      body: { nombre: valor("mn"), especie: valor("ms"), edad: valor("me"), raza: valor("mr"),
              peso: valor("mp"), notas: valor("mo") },
    });
    PetCare.aviso(avisos, ok ? `${datos.nombre} quedó registrada.` : PetCare.mensaje(datos), ok ? "ok" : "warn");
    if (ok) { formulario.reset(); cargar(); }
  });

  lista.addEventListener("click", async (evento) => {
    const boton = evento.target.closest("[data-eliminar]");
    if (!boton) return;
    const { ok, datos } = await PetCare.api(`/mascotas/${boton.dataset.eliminar}`, { method: "DELETE" });
    PetCare.aviso(avisos, ok ? "Mascota eliminada." : PetCare.mensaje(datos), ok ? "ok" : "warn");
    cargar();
  });

  cargar();
})();
