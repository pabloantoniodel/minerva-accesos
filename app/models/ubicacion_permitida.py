# minerva-accesos/app/models/ubicacion_permitida.py
from app import db


class UbicacionPermitida(db.Model):
    __tablename__ = "ubicaciones_permitidas"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    radio_metros = db.Column(db.Float, default=200, nullable=False)

    def __repr__(self):
        return f"<UbicacionPermitida {self.nombre}>"
