// Detalle real de un servicio y su primer cupo.
(async function () {
  if (!(await PetCare.exigirSesion("propietario"))) return;
  const parametros = new URLSearchParams(location.search);
  const id = parametros.get("id");
  const fecha = parametros.get("fecha") || PetCare.proximoDiaConAtencion();
  const { ok, datos: s } = await PetCare.api(`/servicios/${id}?fecha=${fecha}`);
  const contenedor = document.getElementById("detalle");
  if (!ok) { PetCare.aviso(contenedor, PetCare.mensaje(s)); return; }
  document.title = `${s.nombre} | PetCare`;
  const iniciales = s.proveedor.split(" ").map((p) => p[0]).slice(0, 2).join("");
  const duracion = s.duracion_min >= 60
    ? `${Math.floor(s.duracion_min / 60)} h ${s.duracion_min % 60 ? `${s.duracion_min % 60} min` : ""}`
    : `${s.duracion_min} min`;
  contenedor.innerHTML = `<div class="layout-side" style="grid-template-columns:1fr 340px">
    <section class="card stack">${PetCare.portada(s.categoria, "cover-lg")}
    <div><h1 style="margin-top:8px">${PetCare.escapar(s.nombre)}</h1>
    <p>${PetCare.escapar(s.descripcion)} Duración aproximada: ${duracion}.</p></div>
    <div class="grid grid-2"><div><h3>Horario de atención</h3><p>Lunes a sábado<br>8:00 a. m. a 6:00 p. m.</p></div>
    <div><h3>Condiciones</h3><p>${PetCare.escapar(s.condiciones)}</p></div></div></section>
    <aside class="stack"><div class="card"><p class="muted" style="margin:0">Precio</p><p class="stat" style="margin:0">${PetCare.cop(s.precio)}</p>
    <p class="muted">${s.primer_cupo ? `${PetCare.fechaCorta(fecha)}: cupo desde las ${PetCare.hora12(s.primer_cupo)}` : `${PetCare.fechaCorta(fecha)}: sin cupo, prueba otro día`}</p>
    <a class="btn btn-accent btn-block" href="reservar.html?id=${s.id}&fecha=${fecha}">Reservar</a></div>
    <div class="card"><div class="row"><span class="avatar avatar-lg">${PetCare.escapar(iniciales)}</span><div><h3 style="margin:0">${PetCare.escapar(s.proveedor)}</h3>
    <small>${PetCare.escapar(s.direccion)}, ${PetCare.escapar(s.zona)}</small></div></div>
    <p style="margin-top:12px"><small>Teléfono: ${PetCare.escapar(s.telefono)}<br>Correo: ${PetCare.escapar(s.correo)}</small></p></div></aside></div>`;
})();
