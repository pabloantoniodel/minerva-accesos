# minerva-accesos/app/routes/auth.py
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        if not email or not password:
            flash("Introduzca email y contraseña.", "warning")
            return render_template("auth/login.html")
        user = User.query.filter_by(email=email, active=True).filter(User.deleted_at.is_(None)).first()
        if not user or not user.check_password(password):
            flash("Email o contraseña incorrectos.", "danger")
            return render_template("auth/login.html")
        login_user(user, remember=bool(request.form.get("remember")))
        next_url = request.args.get("next") or url_for("main.dashboard")
        return redirect(next_url)
    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Registro deshabilitado: se usa la base de datos de Minerva. Cualquier usuario de la empresa puede entrar con su email y contraseña."""
    flash("El registro no está disponible. Use su email y contraseña de Minerva para iniciar sesión.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("auth.login"))
