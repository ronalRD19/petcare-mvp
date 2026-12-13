// Funcionalidad principal: reservar con validación de disponibilidad.
(async function () {
  if (!(await PetCare.exigirSesion("propietario"))) return;
  const parametros = new URLSearchParams(location.search);
  const id = parametros.get("id");
  const formulario = document.getElementById("reserva");
  const avisos = document.getElementById("avisos");
  const fecha = document.getElementById("rf");
  const horarios = document.getElementById("horarios");
  const seleccion = document.getElementById("sel");
  let horaElegida = null;

  const [servicio, mascotas] = await Promise.all([PetCare.api(`/servicios/${id}`), PetCare.api("/mascotas")]);
  if (!servicio.ok) { PetCare.aviso(avisos, PetCare.mensaje(servicio.datos)); formulario.hidden = true; return; }
  const s = servicio.datos;
  document.getElementById("titulo").textContent = `Reservar: ${s.nombre}`;
  document.getElementById("subtitulo").textContent = `${s.proveedor} · ${PetCare.cop(s.precio)}`;
  document.getElementById("volver").href = `servicio.html?id=${s.id}`;

  document.getElementById("mascotas").innerHTML = mascotas.datos.length
    ? mascotas.datos.map((m, i) => `<label><input type="radio" name="mascota" value="${m.id}" ${i === 0 ? "checked" : ""}>
        <span><strong>${PetCare.escapar(m.nombre)}</strong><br><small>${PetCare.escapar(m.especie)}${m.peso ? ` · ${m.peso} kg` : ""}</small></span></label>`).join("")
    : '<p class="muted">Primero <a href="mascotas.html">agrega una mascota</a>.</p>';

  async function cargarHorarios() {
    horaElegida = null;
    seleccion.textContent = "ninguno";
    const { datos } = await PetCare.api(`/servicios/${id}/horarios?fecha=${fecha.value}`);
    if (!Array.isArray(datos) || !datos.length) {
      horarios.innerHTML = '<p class="muted">Ese día no hay atención. Elige otra fecha.</p>';
      return;
    }
    horarios.innerHTML = datos.map((h) => `<button type="button" class="slot" aria-pressed="false" data-hora="${h.hora}"
      ${h.disponible ? "" : `disabled aria-label="${h.hora} sin cupo"`}>${PetCare.hora12(h.hora)}</button>`).join("");
  }

  horarios.addEventListener("click", (evento) => {
    const boton = evento.target.closest("button.slot");
    if (!boton || boton.disabled) return;
    horarios.querySelectorAll(".slot").forEach((b) => b.setAttribute("aria-pressed", "false"));
    boton.setAttribute("aria-pressed", "true");
    horaElegida = boton.dataset.hora;
    seleccion.textContent = `${PetCare.fechaCorta(fecha.value)}, ${PetCare.hora12(horaElegida)}`;
    PetCare.aviso(avisos, "");
  });

  formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const mascota = formulario.querySelector('input[name="mascota"]:checked');
    if (!mascota) { PetCare.aviso(avisos, "Elige la mascota."); return; }
    if (!horaElegida) { PetCare.aviso(avisos, "Elige un horario disponible."); return; }
    const boton = formulario.querySelector('button[type="submit"]');
    boton.disabled = true;
    const { ok, datos } = await PetCare.api("/solicitudes", {
      method: "POST",
      body: { servicio_id: Number(id), mascota_id: Number(mascota.value), fecha: fecha.value,
              hora: horaElegida, notas: document.getElementById("rn").value },
    });
    boton.disabled = false;
    if (ok) { location.href = `reserva-ok.html?id=${datos.id}`; return; }
    PetCare.aviso(avisos, PetCare.mensaje(datos));
    if (datos.error === "horario_ocupado") cargarHorarios();
  });

  fecha.min = PetCare.hoyIso();
  fecha.value = parametros.get("fecha") || PetCare.proximoDiaConAtencion();
  fecha.addEventListener("change", cargarHorarios);
  cargarHorarios();
})();
