// HU-06: el proveedor acepta, rechaza y avanza las solicitudes reales.
(async function () {
  if (!(await PetCare.exigirSesion("proveedor"))) return;
  const tabla = document.getElementById("tabla");
  const avisos = document.getElementById("avisos");
  const ACCIONES = {
    pendiente: [["aceptar", "Aceptar", "btn-primary"], ["rechazar", "Rechazar", "btn-danger"]],
    aceptada: [["iniciar", "Iniciar atención", "btn-secondary"]],
    en_atencion: [["finalizar", "Marcar finalizada", "btn-secondary"]],
  };

  function fila(s) {
    const botones = (ACCIONES[s.estado] || [])
      .map(([accion, texto, clase]) => `<button class="btn ${clase} btn-sm" data-id="${s.id}" data-accion="${accion}">${texto}</button>`)
      .join(" ") || '<small class="muted">Sin acciones</small>';
    return `<tr><td><strong>${PetCare.escapar(s.mascota)}</strong><br><small>${PetCare.escapar(s.especie)}${s.peso ? ` · ${s.peso} kg` : ""} · ${PetCare.escapar(s.propietario)}</small>
      ${s.notas ? `<br><small>Nota: ${PetCare.escapar(s.notas)}</small>` : ""}</td>
      <td>${PetCare.escapar(s.servicio)}</td><td>${PetCare.fechaCorta(s.fecha)}, ${PetCare.hora12(s.hora)}</td>
      <td>${PetCare.badge(s.estado)}</td><td>${botones}</td></tr>`;
  }

  async function cargar() {
    const { datos } = await PetCare.api("/solicitudes");
    tabla.innerHTML = datos.map(fila).join("") || '<tr><td colspan="5" class="muted">No hay solicitudes todavía.</td></tr>';
    const pendientes = datos.filter((s) => s.estado === "pendiente").length;
    const hoy = datos.filter((s) => s.fecha === PetCare.hoyIso() && !["cancelada", "rechazada"].includes(s.estado)).length;
    const atendidas = datos.filter((s) => s.estado === "finalizada");
    document.getElementById("por-responder").textContent = pendientes;
    document.getElementById("para-hoy").textContent = hoy;
    document.getElementById("atendidas").textContent = atendidas.length;
    document.getElementById("ingresos").textContent = PetCare.cop(atendidas.reduce((t, s) => t + s.precio, 0));
    PetCare.aviso(avisos, pendientes
      ? `Tienes ${pendientes} ${pendientes === 1 ? "solicitud pendiente" : "solicitudes pendientes"}. Responde antes de 24 horas para que el propietario no la pierda.`
      : "");
  }

  tabla.addEventListener("click", async (evento) => {
    const boton = evento.target.closest("[data-accion]");
    if (!boton) return;
    const { ok, datos } = await PetCare.api(`/solicitudes/${boton.dataset.id}/${boton.dataset.accion}`, { method: "POST" });
    if (!ok) PetCare.aviso(avisos, PetCare.mensaje(datos));
    cargar();
  });

  cargar();
})();
