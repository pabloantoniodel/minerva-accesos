# minerva-accesos/app/models/user.py
# Usa la tabla "user" de Minerva (misma BD). is_admin se calcula por roles.
import bcrypt
from flask_login import UserMixin
from app import db
from sqlalchemy import Table, Column, Integer, ForeignKey, DateTime, String
from sqlalchemy.orm import relationship

# Tabla de asociación user_role (Minerva)
user_role = Table(
    "user_role",
    db.Model.metadata,
    Column("user_id", Integer, ForeignKey("user.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("role.id"), primary_key=True),
)


class Role(db.Model):
    __tablename__ = "role"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)



class User(UserMixin, db.Model):
    """Usuario de Minerva (tabla 'user'). Cualquier usuario de la empresa puede entrar; is_admin si tiene rol admin/superuser."""
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id"), nullable=True, index=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, index=True)
    password = db.Column(db.String(128), nullable=False)  # hash bcrypt (Minerva)
    registration_date = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    email_verified = db.Column(db.Boolean, nullable=False, server_default=db.text("false"))
    last_login_at = db.Column(db.DateTime, nullable=True)
    auth_version = db.Column(db.Integer, nullable=False, server_default=db.text("1"))
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    updated_at = db.Column(db.DateTime, onupdate=db.func.now())
    deleted_at = db.Column(db.DateTime, nullable=True)
    active = db.Column(db.Boolean, server_default=db.text("true"), nullable=False)

    roles = relationship("Role", secondary=user_role, backref="users", lazy="selectin")
    fichajes = db.relationship("Fichaje", back_populates="user", order_by="Fichaje.fecha_hora.desc()", foreign_keys="Fichaje.user_id")

    def check_password(self, plain: str) -> bool:
        if not plain or not self.password:
            return False
        try:
            # bcrypt limita a 72 bytes; compatible con hashes de Minerva (passlib/bcrypt)
            pwd_bytes = plain.encode("utf-8", errors="replace")[:72]
            hash_bytes = self.password.encode("utf-8") if isinstance(self.password, str) else self.password
            return bcrypt.checkpw(pwd_bytes, hash_bytes)
        except Exception:
            return False

    @property
    def is_admin(self) -> bool:
        """True si tiene rol admin o superuser."""
        if not self.roles:
            return False
        names = {r.name.strip().lower() for r in self.roles}
        return "admin" in names or "superuser" in names

    def __repr__(self):
        return f"<User {self.email}>"
