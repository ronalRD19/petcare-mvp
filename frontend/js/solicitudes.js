// HU-02: mis solicitudes con filtro por estado, métricas y cancelación.
(async function () {
  if (!(await PetCare.exigirSesion("propietario"))) return;
  const lista = document.getElementById("lista");
  const avisos = document.getElementById("avisos");
  const grupo = document.querySelector('[aria-label="Filtrar por estado"]');
  const FILTROS = {
    Todas: null,
    Activas: ["pendiente", "aceptada", "en_atencion"],
    Finalizadas: ["finalizada"],
    "Canceladas y rechazadas": ["cancelada", "rechazada"],
  };
  const PASOS = ["pendiente", "aceptada", "en_atencion", "finalizada"];
  let todas = [];
  let filtro = null;

  function linea(estado) {
    if (!PASOS.includes(estado)) return "";
    const hasta = PASOS.indexOf(estado);
    return `<ol class="timeline">${["Pendiente", "Aceptada", "En atención", "Finalizada"]
      .map((t, i) => `<li class="${i <= hasta ? "done" : ""}">${t}</li>`).join("")}</ol>`;
  }

  function tarjeta(s) {
    const cancelable = ["pendiente", "aceptada"].includes(s.estado);
    return `<article class="card card-tight stack"><div class="row between">
      <div class="row" style="flex-wrap:nowrap"><span class="mini-ico ${PetCare.claseCategoria(s.categoria)}">${PetCare.icono(s.categoria)}</span>
      <div><strong>${PetCare.escapar(s.servicio)}</strong> · ${PetCare.escapar(s.proveedor)}<br>
      <small class="muted">${PetCare.escapar(s.mascota)} · ${PetCare.fechaCorta(s.fecha)}, ${PetCare.hora12(s.hora)}</small></div></div>
      <div class="row">${PetCare.badge(s.estado)}${cancelable ? `<button class="btn btn-danger btn-sm" data-cancelar="${s.id}">Cancelar</button>` : ""}</div>
      </div>${linea(s.estado)}</article>`;
  }

  function pintar() {
    const visibles = todas.filter((s) => !filtro || filtro.includes(s.estado));
    lista.innerHTML = visibles.map(tarjeta).join("") || '<p class="muted">No hay solicitudes en este filtro.</p>';
    const activas = todas.filter((s) => FILTROS.Activas.includes(s.estado));
    const finalizadas = todas.filter((s) => s.estado === "finalizada");
    document.getElementById("m-activas").textContent = activas.length;
    document.getElementById("m-finalizadas").textContent = finalizadas.length;
    document.getElementById("m-gasto").textContent = PetCare.cop(
      todas.filter((s) => !["cancelada", "rechazada"].includes(s.estado)).reduce((t, s) => t + s.precio, 0));
    const conteo = {};
    todas.forEach((s) => { conteo[s.mascota] = (conteo[s.mascota] || 0) + 1; });
    document.getElementById("m-mascota").textContent =
      Object.entries(conteo).sort((a, b) => b[1] - a[1])[0]?.[0] || "—";
  }

  async function cargar() {
    const { ok, datos } = await PetCare.api("/solicitudes");
    if (!ok) { PetCare.aviso(avisos, PetCare.mensaje(datos)); return; }
    todas = datos;
    pintar();
  }

  grupo.addEventListener("click", (evento) => {
    const chip = evento.target.closest("button");
    if (!chip) return;
    grupo.querySelectorAll("button").forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
    filtro = FILTROS[chip.textContent.trim()];
    pintar();
  });

  lista.addEventListener("click", async (evento) => {
    const boton = evento.target.closest("[data-cancelar]");
    if (!boton) return;
    const { ok, datos } = await PetCare.api(`/solicitudes/${boton.dataset.cancelar}/cancelar`, { method: "POST" });
    PetCare.aviso(avisos, ok ? "Solicitud cancelada." : PetCare.mensaje(datos), ok ? "ok" : "warn");
    cargar();
  });

  cargar();
})();
