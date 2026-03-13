# Minerva Accesos

Aplicación web de **control de accesos y fichaje horario** con Python y Flask.

## Requisitos

- Python 3.10+
- SQLite (desarrollo) o PostgreSQL (producción)

## Instalación

```bash
cd minerva-accesos
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env (SECRET_KEY, DATABASE_URL si usa PostgreSQL)
```

## Ejecución

```bash
python run.py
```

Por defecto escucha en `http://0.0.0.0:5001`.

## Primer uso

1. **Base de datos**: usar la misma que Minerva (variables `POSTGRES_HOST`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` en `.env`). No hace falta registrar usuarios aquí: **cualquier usuario de Minerva** puede entrar con su **email y contraseña** de Minerva.
2. Los usuarios con **rol administrador o superuser** en Minerva verán el menú de administración (listado de usuarios y fichajes, editar/eliminar registros).
3. Iniciar sesión con un usuario de Minerva y usar **Entrar** / **Salir** en el panel. La ubicación se pide en el navegador al fichar.

## Funcionalidades

- **Login y registro** con email y contraseña (bcrypt).
- **Panel de usuario**: fecha/hora, botones Entrar/Salir, horas del día y resumen semanal.
- **Geolocalización**: lat/lon al fichar; opción de zona permitida (oficina + radio en metros).
- **Historial** por días y **exportación a CSV**.
- **Rol administrador**: listado de usuarios y fichajes, filtros por fecha y usuario, edición y borrado de registros.

## Configuración

| Variable | Descripción |
|---------|-------------|
| `SECRET_KEY` | Clave secreta de la aplicación (obligatoria en producción). |
| `DATABASE_URL` | SQLite por defecto (`sqlite:///minerva_accesos.db`) o `postgresql://user:pass@host:5432/db`. |
| `OFICINA_LAT`, `OFICINA_LON`, `OFICINA_RADIO_M` | Opcional: coordenadas y radio en metros para marcar "dentro de zona". |

## Estructura

- `app/` — aplicación Flask (blueprints: auth, main, admin).
- `app/models/` — User, Fichaje, UbicacionPermitida.
- `app/routes/` — auth (login, registro, logout), main (dashboard, fichar, historial, CSV), admin (usuarios, fichajes, editar/eliminar).
- `app/templates/` — Jinja2 + Bootstrap 5.

## Seguridad

- Contraseñas con bcrypt.
- CSRF en formularios y en peticiones AJAX (header `X-CSRFToken`).
- Flask-Login para sesiones. En producción usar HTTPS y cookies seguras.
