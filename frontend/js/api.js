// Conexión con el backend Flask y utilidades compartidas por las páginas.
const PetCare = (function () {
  const MENSAJES = {
    credenciales_invalidas: "Correo o contraseña incorrectos.",
    no_autenticado: "Tu sesión terminó. Vuelve a ingresar.",
    no_autorizado: "No tienes permiso para esta acción.",
    correo_duplicado: "Ya existe una cuenta con ese correo.",
    nombre_invalido: "Escribe tu nombre completo.",
    correo_invalido: "Escribe un correo válido, por ejemplo laura@correo.com.",
    contrasena_debil: "La contraseña debe tener mínimo 8 caracteres y un número.",
    horario_ocupado: "Alguien acaba de tomar ese horario. Elige otro.",
    horario_invalido: "Elige uno de los horarios disponibles.",
    dia_cerrado: "Los domingos no hay atención. Elige otro día.",
    fecha_pasada: "Ese horario ya pasó. Elige uno más adelante.",
    fecha_muy_lejana: "Solo se puede reservar hasta 30 días hacia adelante.",
    fecha_invalida: "Elige una fecha válida.",
    notas_muy_largas: "Las notas pueden tener máximo 300 caracteres.",
    mascota_no_encontrada: "Elige una de tus mascotas.",
    servicio_no_encontrado: "Ese servicio ya no existe.",
    solicitud_no_encontrada: "No encontramos esa solicitud.",
    transicion_invalida: "Esa acción no aplica en el estado actual.",
    fuera_de_plazo: "Solo se puede cancelar hasta 12 horas antes.",
    mascota_con_reservas: "No puedes eliminar una mascota con reservas activas.",
    nombre_mascota_requerido: "Escribe el nombre de la mascota.",
    especie_invalida: "Elige la especie.",
    edad_invalida: "La edad debe estar entre 0 y 30 años.",
    peso_invalido: "El peso debe estar entre 0,1 y 100 kg.",
  };

  const ESTADOS = {
    pendiente: ["Pendiente", "st-pendiente"],
    aceptada: ["Aceptada", "st-aceptada"],
    en_atencion: ["En atención", "st-atencion"],
    finalizada: ["Finalizada", "st-finalizada"],
    rechazada: ["Rechazada", "st-rechazada"],
    cancelada: ["Cancelada", "st-cancelada"],
  };

  async function api(ruta, opciones = {}) {
    const config = { headers: { "Content-Type": "application/json" }, ...opciones };
    if (config.body && typeof config.body !== "string") config.body = JSON.stringify(config.body);
    try {
      const respuesta = await fetch(`/api${ruta}`, config);
      const datos = await respuesta.json().catch(() => ({}));
      return { ok: respuesta.ok, estado: respuesta.status, datos };
    } catch {
      return { ok: false, estado: 0, datos: { error: "sin_conexion" } };
    }
  }

  function mensaje(datos) {
    if (datos.error === "sin_conexion") return "No hay conexión con el servidor.";
    return MENSAJES[datos.error] || "No pudimos completar la acción. Intenta de nuevo.";
  }

  const pesos = new Intl.NumberFormat("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 });
  const cop = (valor) => pesos.format(valor);

  function hora12(hora) {
    const [h, m] = hora.split(":").map(Number);
    const sufijo = h < 12 ? "a. m." : "p. m.";
    return `${((h + 11) % 12) + 1}:${String(m).padStart(2, "0")} ${sufijo}`;
  }

  function fechaCorta(iso) {
    const fecha = new Date(`${iso}T00:00:00`);
    return fecha.toLocaleDateString("es-CO", { weekday: "short", day: "numeric", month: "short" });
  }

  const hoyIso = () => new Date().toLocaleDateString("sv-SE");

  function proximoDiaConAtencion() {
    const dia = new Date();
    if (dia.getHours() >= 17) dia.setDate(dia.getDate() + 1);
    if (dia.getDay() === 0) dia.setDate(dia.getDate() + 1);
    return dia.toLocaleDateString("sv-SE");
  }

  function escapar(texto) {
    const div = document.createElement("div");
    div.textContent = texto ?? "";
    return div.innerHTML;
  }

  const ICONOS = {
    Veterinaria: '<path d="M6 3v5a4 4 0 0 0 8 0V3"/><path d="M10 12v2a5 5 0 0 0 10 0v-2"/><circle cx="20" cy="10" r="2"/>',
    "Peluquería": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>',
    Paseo: '<circle cx="5" cy="9" r="1.8"/><circle cx="9.5" cy="5" r="1.8"/><circle cx="14.5" cy="5" r="1.8"/><circle cx="19" cy="9" r="1.8"/><path d="M12 11c-3 0-6 3.5-6 6.2C6 19 7.4 20 9 20c1.3 0 2-.6 3-.6s1.7.6 3 .6c1.6 0 3-1 3-2.8 0-2.7-3-6.2-6-6.2z"/>',
    "Cuidado temporal": '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><path d="M12 17.5s-3-1.8-3-3.8a1.6 1.6 0 0 1 3-.8 1.6 1.6 0 0 1 3 .8c0 2-3 3.8-3 3.8z"/>',
    calendario: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    reloj: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    ubicacion: '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    escudo: '<path d="M12 3 4 6v6c0 4.5 3.4 8.2 8 9 4.6-.8 8-4.5 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
  };
  const CLASE_CATEGORIA = {
    Veterinaria: "cat-vet", "Peluquería": "cat-pelu",
    Paseo: "cat-paseo", "Cuidado temporal": "cat-cuidado",
  };

  function icono(nombre, clase = "icon") {
    return `<svg class="${clase}" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"
      aria-hidden="true">${ICONOS[nombre] || ICONOS.Paseo}</svg>`;
  }

  function claseCategoria(categoria) {
    return CLASE_CATEGORIA[categoria] || "cat-paseo";
  }

  function portada(categoria, extra = "") {
    return `<div class="cover ${claseCategoria(categoria)} ${extra}">
      ${icono(categoria, "cover-icon")}
      <span class="cover-tag">${escapar(categoria)}</span></div>`;
  }

  function badge(estado) {
    const [texto, clase] = ESTADOS[estado] || [estado, ""];
    return `<span class="badge ${clase}">${texto}</span>`;
  }

  function aviso(contenedor, texto, tipo = "warn") {
    contenedor.innerHTML = texto ? `<div class="alert alert-${tipo}" role="alert"><small>${escapar(texto)}</small></div>` : "";
  }

  async function exigirSesion(rol) {
    const { ok, datos } = await api("/auth/yo");
    if (!ok) {
      location.href = `login.html?volver=${encodeURIComponent(location.pathname.slice(1) + location.search)}`;
      return null;
    }
    if (rol && datos.rol !== rol) {
      location.href = datos.rol === "proveedor" ? "proveedor.html" : "panel.html";
      return null;
    }
    pintarUsuario(datos);
    return datos;
  }

  function pintarUsuario(usuario) {
    const chip = document.querySelector(".user-chip");
    if (!chip) return;
    const iniciales = usuario.nombre.split(" ").map((p) => p[0]).slice(0, 2).join("").toUpperCase();
    chip.innerHTML = `<span class="avatar" style="width:36px;height:36px;font-size:14px">${escapar(iniciales)}</span>
      <span>${escapar(usuario.nombre)}</span><button class="btn btn-ghost btn-sm" type="button" id="salir">Salir</button>`;
    chip.querySelector("#salir").addEventListener("click", async () => {
      await api("/auth/salir", { method: "POST" });
      location.href = "login.html";
    });
  }

  return { api, mensaje, cop, hora12, fechaCorta, hoyIso, proximoDiaConAtencion, escapar, badge, aviso, exigirSesion,
    icono, portada, claseCategoria };
})();
