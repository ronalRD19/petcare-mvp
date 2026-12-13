// HU-01: búsqueda real con filtros de categoría, zona, fecha, cupo y precio.
(async function () {
  if (!(await PetCare.exigirSesion("propietario"))) return;
  const parametros = new URLSearchParams(location.search);
  const chips = [...document.querySelectorAll('[aria-label="Categoría"] .chip')];
  const zona = document.getElementById("fz");
  const fecha = document.getElementById("ff");
  const conCupo = document.getElementById("fc");
  const precio = document.getElementById("fp");
  const resumen = document.getElementById("resumen");
  const lista = document.getElementById("resultados");
  const contador = document.getElementById("compare-count");
  const botonComparar = document.getElementById("compare-btn");
  let categoria = parametros.get("categoria") || "";

  fecha.min = PetCare.hoyIso();
  fecha.value = PetCare.proximoDiaConAtencion();
  chips.forEach((chip) => {
    chip.insertAdjacentHTML("afterbegin", PetCare.icono(chip.textContent.trim()));
    chip.setAttribute("aria-pressed", String(chip.textContent.trim() === categoria));
  });

  function tarjeta(s) {
    const cupo = s.primer_cupo
      ? `<span class="pill-ok">${PetCare.icono("reloj")} Desde ${PetCare.hora12(s.primer_cupo)}</span>`
      : '<span class="pill-ok pill-off">Sin cupo ese día</span>';
    return `<article class="card service-card card-hover">
      ${PetCare.portada(s.categoria)}
      <div class="body">
      <div><h3 style="margin:0 0 4px">${PetCare.escapar(s.nombre)}</h3>
      <span class="meta">${PetCare.icono("ubicacion")}${PetCare.escapar(s.proveedor)} · ${PetCare.escapar(s.zona)}</span></div>
      <div class="row between"><span class="price">${PetCare.cop(s.precio)}</span>${cupo}</div>
      <div class="row between"><label class="check"><input type="checkbox" data-compare value="${s.id}"><span>Comparar</span></label>
      <a class="btn btn-secondary btn-sm" href="servicio.html?id=${s.id}&fecha=${fecha.value}">Ver detalle</a></div></div></article>`;
  }

  function actualizarComparar() {
    const marcados = [...lista.querySelectorAll("input[data-compare]:checked")];
    contador.textContent = marcados.length;
    const valido = marcados.length >= 2 && marcados.length <= 3;
    botonComparar.setAttribute("aria-disabled", String(!valido));
    botonComparar.href = `comparar.html?ids=${marcados.map((c) => c.value).join(",")}&fecha=${fecha.value}`;
  }

  async function buscar() {
    const filtros = new URLSearchParams({ fecha: fecha.value });
    if (categoria) filtros.set("categoria", categoria);
    if (zona.value) filtros.set("zona", zona.value);
    if (precio.value) filtros.set("precio_max", precio.value);
    if (conCupo.checked) filtros.set("solo_con_cupo", "1");
    const { ok, datos } = await PetCare.api(`/servicios?${filtros}`);
    if (!ok) { resumen.textContent = PetCare.mensaje(datos); return; }
    resumen.textContent = datos.length
      ? `${datos.length} ${datos.length === 1 ? "servicio encontrado" : "servicios encontrados"} para el ${PetCare.fechaCorta(fecha.value)}`
      : "No hay servicios con esos filtros. Prueba con otra fecha, zona o precio.";
    lista.innerHTML = datos.map(tarjeta).join("");
    actualizarComparar();
  }

  document.querySelector('[aria-label="Categoría"]').addEventListener("click", (evento) => {
    const chip = evento.target.closest(".chip");
    if (!chip) return;
    const elegida = chip.textContent.trim();
    categoria = categoria === elegida ? "" : elegida;
    chips.forEach((c) => c.setAttribute("aria-pressed", String(c.textContent.trim() === categoria)));
    buscar();
  });
  document.getElementById("aplicar").addEventListener("click", buscar);
  lista.addEventListener("change", actualizarComparar);
  botonComparar.addEventListener("click", (e) => {
    if (botonComparar.getAttribute("aria-disabled") === "true") e.preventDefault();
  });
  buscar();
})();
