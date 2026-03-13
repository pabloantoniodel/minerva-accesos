# minerva-accesos/app/models/company.py
# Tabla "company" de Minerva (solo para FK user.company_id). No la creamos.
from app import db


class Company(db.Model):
    __tablename__ = "company"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
