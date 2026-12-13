# PetCare MVP

Plataforma web para buscar, comparar y reservar servicios para mascotas
(veterinaria, peluquería, paseo y cuidado temporal) en Bogotá.

Proyecto académico de Análisis y diseño de sistemas, Corporación
Universitaria Iberoamericana, 2026-2. Autor: Ronald David Zambrano Salas.

## Funcionalidad principal del MVP

**Buscar y reservar un servicio con validación de disponibilidad.**

1. El propietario inicia sesión y busca servicios por categoría, zona,
   fecha y precio máximo.
2. Puede comparar entre 2 y 3 servicios lado a lado.
3. Elige mascota, fecha y horario. Solo se muestran como disponibles los
   horarios libres.
4. El backend vuelve a validar el horario al guardar. Si otra persona lo
   tomó primero, responde `409 horario_ocupado` y la interfaz lo avisa.
5. El proveedor ve la solicitud y la acepta, rechaza, inicia o finaliza.
6. El propietario sigue el estado y puede cancelar hasta 12 horas antes.

Reglas de agenda:

- Horarios: 8:00, 9:30, 11:00, 12:30, 14:00, 15:30 y 17:00.
- Domingo cerrado.
- No se reserva en el pasado ni con más de 30 días de anticipación.
- Un horario solo puede tener una solicitud activa (pendiente, aceptada o
  en atención). Esto se garantiza con un índice único parcial en la base
  de datos, no solo en el código.

## Tecnologías

| Capa | Tecnología |
|------|------------|
| Frontend | HTML5, CSS3 y JavaScript sin frameworks (interfaz de la Act. 2) |
| Backend | Python 3 y Flask (API REST JSON) |
| Persistencia | SQLite |
| Pruebas | pytest (56 pruebas unitarias y de integración) |

Flask sirve también los archivos del frontend, así que todo corre en un
solo puerto y no hace falta configurar CORS.

## Estructura

```
petcare-mvp/
  frontend/            Páginas HTML, css/ y js/
    js/api.js          Cliente de la API y utilidades compartidas
  backend/
    app.py             Punto de entrada
    petcare/
      dominio/         Reglas de negocio puras (agenda, solicitud, cuentas)
      servicios/       Casos de uso (catálogo, reservas, cuentas)
      infraestructura/ SQLite: esquema, repositorios y datos de ejemplo
      api/             Rutas Flask y traducción de resultados a HTTP
    tests/
      unit/            Reglas de dominio
      integration/     Endpoints con base de datos temporal
```

Los errores esperados (horario ocupado, contraseña débil, etc.) viajan
como `Result` desde el dominio hasta la ruta, que los traduce a un código
HTTP. Las excepciones quedan solo para fallos de infraestructura.

## Cómo ejecutarlo

Requisitos: Python 3.10 o superior.

En Windows basta con doble clic en `iniciar.bat`. A mano:

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Abrir http://localhost:5000. La base `petcare.db` se crea sola con datos
de ejemplo la primera vez.

Cuentas de prueba (contraseña `petcare2026`):

| Rol | Correo |
|-----|--------|
| Propietario | laura@petcare.co |
| Proveedor (Peludos Spa) | peludos@petcare.co |

También se puede crear una cuenta nueva desde "Regístrate".

## Pruebas

```bash
cd backend
python -m pytest -q
```

## API

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | /api/auth/registro | Crear cuenta de propietario |
| POST | /api/auth/login | Iniciar sesión |
| POST | /api/auth/salir | Cerrar sesión |
| GET | /api/auth/yo | Usuario actual |
| GET | /api/servicios | Buscar (fecha, categoria, zona, precio_max, solo_con_cupo) |
| GET | /api/servicios/{id} | Detalle de un servicio |
| GET | /api/servicios/{id}/horarios?fecha= | Horarios del día con disponibilidad |
| GET, POST | /api/mascotas | Listar o registrar mascotas |
| DELETE | /api/mascotas/{id} | Eliminar mascota sin reservas activas |
| GET, POST | /api/solicitudes | Listar o crear solicitudes |
| GET | /api/solicitudes/{id} | Detalle de una solicitud |
| POST | /api/solicitudes/{id}/cancelar | Cancelar (propietario) |
| POST | /api/solicitudes/{id}/{accion} | aceptar, rechazar, iniciar, finalizar (proveedor) |

Códigos de error: 400 validación, 401 sin sesión, 403 sin permiso,
404 no encontrado, 409 conflicto (horario ocupado, transición inválida,
fuera de plazo).

## Variables de entorno

| Variable | Uso | Valor por defecto |
|----------|-----|-------------------|
| PETCARE_DB | Ruta del archivo SQLite | petcare.db |
| SECRET_KEY | Firma de la sesión | valor de desarrollo |

## Limitaciones conocidas

- Pagos, calificaciones y notificaciones quedan fuera del MVP.
- La recuperación de contraseña y el panel de administración son solo
  prototipo visual.
- SQLite es suficiente para la demostración; para producción se cambiaría
  por PostgreSQL sin tocar el dominio.
