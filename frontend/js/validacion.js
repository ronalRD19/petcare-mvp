// HU-04: valida los formularios de registro y de mascotas antes de enviarlos.
(function () {
  const CORREO = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  const REGLAS = {
    nombre: (v) => v.trim().length >= 3 || "Escribe tu nombre completo.",
    email: (v) => CORREO.test(v.trim()) || "Escribe un correo válido, por ejemplo laura@correo.com.",
    pass: (v) => (v.length >= 8 && /\d/.test(v)) || "La contraseña debe tener mínimo 8 caracteres y un número.",
    mn: (v) => v.trim().length > 0 || "Escribe el nombre de la mascota.",
    me: (v) => v === "" || (Number(v) >= 0 && Number(v) <= 30) || "La edad debe estar entre 0 y 30 años.",
    mp: (v) => v === "" || (Number(v) > 0 && Number(v) <= 100) || "El peso debe estar entre 0,1 y 100 kg.",
  };

  function mostrarError(campo, mensaje) {
    let aviso = campo.parentElement.querySelector(".error-msg");
    campo.classList.toggle("is-error", Boolean(mensaje));
    campo.setAttribute("aria-invalid", mensaje ? "true" : "false");
    if (!mensaje) { if (aviso) aviso.remove(); return; }
    if (!aviso) {
      aviso = document.createElement("span");
      aviso.className = "error-msg";
      aviso.id = `${campo.id}-error`;
      campo.setAttribute("aria-describedby", aviso.id);
      campo.parentElement.appendChild(aviso);
    }
    aviso.textContent = mensaje;
  }

  document.querySelectorAll("form").forEach((formulario) => {
    formulario.noValidate = true;
    formulario.addEventListener("submit", (evento) => {
      let primeroConError = null;
      Object.entries(REGLAS).forEach(([id, regla]) => {
        const campo = formulario.querySelector(`#${id}`);
        if (!campo) return;
        const resultado = regla(campo.value);
        const mensaje = resultado === true ? "" : resultado;
        mostrarError(campo, mensaje);
        if (mensaje && !primeroConError) primeroConError = campo;
      });
      const acepta = formulario.querySelector('input[type="checkbox"][required]');
      if (acepta && !acepta.checked) {
        alertaCheckbox(acepta);
        primeroConError = primeroConError || acepta;
      }
      if (primeroConError) {
        evento.preventDefault();
        primeroConError.focus();
      }
    });
  });

  function alertaCheckbox(casilla) {
    const etiqueta = casilla.closest("label");
    if (etiqueta.nextElementSibling?.classList.contains("error-msg")) return;
    const aviso = document.createElement("p");
    aviso.className = "error-msg";
    aviso.textContent = "Debes aceptar la política de tratamiento de datos para continuar.";
    etiqueta.after(aviso);
    casilla.addEventListener("change", () => aviso.remove(), { once: true });
  }
})();
