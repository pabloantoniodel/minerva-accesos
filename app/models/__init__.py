# minerva-accesos/app/models/__init__.py
from app.models.user import User, Role
from app.models.fichaje import Fichaje
from app.models.ubicacion_permitida import UbicacionPermitida
from app.models.company import Company

__all__ = ["User", "Role", "Fichaje", "UbicacionPermitida", "Company"]
