// Panel del propietario: próximas reservas y mascotas reales.
(async function () {
  const usuario = await PetCare.exigirSesion("propietario");
  if (!usuario) return;
  document.getElementById("saludo").textContent = `Hola, ${usuario.nombre.split(" ")[0]}`;
  document.querySelectorAll("[data-icono]").forEach((nodo) => {
    nodo.innerHTML = PetCare.icono(nodo.dataset.icono);
  });

  const [solicitudes, mascotas] = await Promise.all([
    PetCare.api("/solicitudes"), PetCare.api("/mascotas"),
  ]);
  const proximas = solicitudes.datos
    .filter((s) => ["pendiente", "aceptada", "en_atencion"].includes(s.estado))
    .slice(0, 3);
  document.getElementById("proximas").innerHTML = proximas.length
    ? proximas.map((s) => `<div class="list-item">
        <div class="row" style="flex-wrap:nowrap">
        <span class="mini-ico ${PetCare.claseCategoria(s.categoria)}">${PetCare.icono(s.categoria)}</span>
        <div><strong>${PetCare.escapar(s.servicio)}</strong> · ${PetCare.escapar(s.proveedor)}<br>
        <small class="muted">${PetCare.escapar(s.mascota)} · ${PetCare.fechaCorta(s.fecha)}, ${PetCare.hora12(s.hora)}</small></div></div>
        ${PetCare.badge(s.estado)}</div>`).join("")
    : '<p class="muted">No tienes reservas próximas. <a href="buscar.html">Busca un servicio</a>.</p>';

  const lista = mascotas.datos;
  document.getElementById("pregunta").textContent = lista.length
    ? `¿Qué necesita ${lista[0].nombre} hoy?` : "Agrega tu primera mascota para reservar.";
  document.getElementById("mis-mascotas").innerHTML = lista.length
    ? lista.map((m) => `<div class="list-item" style="justify-content:flex-start">
        <span class="avatar esp-${PetCare.escapar(m.especie)}">${PetCare.escapar(m.nombre[0])}</span>
        <div><strong>${PetCare.escapar(m.nombre)}</strong><br>
        <small>${PetCare.escapar([m.especie, m.raza, m.peso ? `${m.peso} kg` : ""].filter(Boolean).join(" · "))}</small></div></div>`).join("")
    : '<p class="muted"><a href="mascotas.html">Agrega una mascota</a>.</p>';
})();
