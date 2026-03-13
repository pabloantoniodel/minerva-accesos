#!/usr/bin/env python3
"""Crear o marcar como admin un usuario por email."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
load_dotenv()

from app import create_app, db
from app.models.user import User

def main():
    email = (os.getenv("ADMIN_EMAIL") or input("Email del usuario admin: ")).strip().lower()
    if not email:
        print("Email requerido.")
        return 1
    app = create_app()
    with app.app_context():
        user = User.query.filter_by(email=email).first()
        if not user:
            password = os.getenv("ADMIN_PASSWORD") or input("Contraseña (nuevo usuario): ")
            if len(password) < 6:
                print("Contraseña mínimo 6 caracteres.")
                return 1
            user = User(email=email, name="Admin", is_admin=True)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            print(f"Usuario admin creado: {email}")
        else:
            user.is_admin = True
            db.session.commit()
            print(f"Usuario marcado como admin: {email}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
