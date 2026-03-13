# minerva-accesos/app/models/fichaje.py
from app import db


class Fichaje(db.Model):
    __tablename__ = "fichajes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    tipo = db.Column(db.String(20), nullable=False)  # "entrada" | "salida"
    fecha_hora = db.Column(db.DateTime, nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    ip_cliente = db.Column(db.String(45), nullable=True)
    dentro_zona = db.Column(db.Boolean, nullable=True)  # True/False/None si no se comprueba

    user = db.relationship("User", back_populates="fichajes")

    def __repr__(self):
        return f"<Fichaje {self.tipo} {self.fecha_hora} user={self.user_id}>"
