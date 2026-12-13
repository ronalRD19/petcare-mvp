// Comparación de 2 o 3 servicios elegidos en la búsqueda.
(async function () {
  if (!(await PetCare.exigirSesion("propietario"))) return;
  const parametros = new URLSearchParams(location.search);
  const ids = (parametros.get("ids") || "").split(",").filter(Boolean);
  const fecha = parametros.get("fecha") || PetCare.proximoDiaConAtencion();
  const tabla = document.getElementById("comparacion");
  const respuestas = await Promise.all(ids.map((id) => PetCare.api(`/servicios/${id}?fecha=${fecha}`)));
  const servicios = respuestas.filter((r) => r.ok).map((r) => r.datos);
  if (servicios.length < 2) {
    tabla.innerHTML = '<p class="muted">Elige entre 2 y 3 servicios en la <a href="buscar.html">búsqueda</a> para compararlos.</p>';
    return;
  }
  const masBarato = Math.min(...servicios.map((s) => s.precio));
  const filas = [
    ["Proveedor", (s) => PetCare.escapar(s.proveedor)],
    ["Ubicación", (s) => PetCare.escapar(s.zona)],
    ["Precio", (s) => `${PetCare.cop(s.precio)}${s.precio === masBarato ? " <strong>(más económico)</strong>" : ""}`],
    ["Duración", (s) => `${s.duracion_min} min`],
    [`Cupo ${PetCare.fechaCorta(fecha)}`, (s) => (s.primer_cupo ? `Desde ${PetCare.hora12(s.primer_cupo)}` : "Sin cupo")],
    ["Incluye", (s) => PetCare.escapar(s.descripcion)],
    ["", (s) => `<a class="btn btn-primary btn-sm" href="reservar.html?id=${s.id}&fecha=${fecha}">Reservar</a>`],
  ];
  tabla.innerHTML = `<div class="table-wrap"><table class="table"><thead><tr><th scope="col">Característica</th>
    ${servicios.map((s) => `<th scope="col"><div class="row" style="flex-wrap:nowrap;text-transform:none;letter-spacing:0">
    <span class="mini-ico ${PetCare.claseCategoria(s.categoria)}">${PetCare.icono(s.categoria)}</span>
    <span style="color:var(--text);font-size:15px">${PetCare.escapar(s.nombre)}</span></div></th>`).join("")}</tr></thead><tbody>
    ${filas.map(([titulo, valor]) => `<tr><th scope="row">${titulo}</th>${servicios.map((s) => `<td>${valor(s)}</td>`).join("")}</tr>`).join("")}
    </tbody></table></div>`;
})();
