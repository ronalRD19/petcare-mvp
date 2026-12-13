// Confirmación con los datos reales de la solicitud creada.
(async function () {
  if (!(await PetCare.exigirSesion("propietario"))) return;
  const id = new URLSearchParams(location.search).get("id");
  const { ok, datos: s } = await PetCare.api(`/solicitudes/${id}`);
  const texto = document.getElementById("resumen");
  if (!ok) { texto.textContent = PetCare.mensaje(s); return; }
  texto.innerHTML = `${PetCare.escapar(s.proveedor)} recibió la solicitud de <strong>${PetCare.escapar(s.servicio)}</strong>
    para <strong>${PetCare.escapar(s.mascota)}</strong> el <strong>${PetCare.fechaCorta(s.fecha)} a las ${PetCare.hora12(s.hora)}</strong>.
    Tiene hasta 24 horas para aceptarla.`;
})();
