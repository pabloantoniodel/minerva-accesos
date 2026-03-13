# minerva-accesos/app/routes/admin.py
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models.user import User
from app.models.fichaje import Fichaje
from app.services.horas import resumen_dia

admin_bp = Blueprint("admin", __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not getattr(current_user, "is_admin", False):
            flash("Acceso restringido a administradores.", "danger")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)
    return decorated


def _usuarios_de_mi_empresa():
    """Usuarios visibles para el admin: solo los de su empresa. Sin company_id ve todos."""
    q = User.query.filter(User.deleted_at.is_(None))
    if current_user.company_id is not None:
        q = q.filter(User.company_id == current_user.company_id)
    return q.order_by(User.email)


@admin_bp.route("/")
@login_required
@admin_required
def index():
    return redirect(url_for("admin.usuarios"))


@admin_bp.route("/usuarios")
@login_required
@admin_required
def usuarios():
    usuarios_list = _usuarios_de_mi_empresa().all()
    return render_template("admin/usuarios.html", usuarios=usuarios_list)


@admin_bp.route("/fichajes")
@login_required
@admin_required
def fichajes():
    user_id = request.args.get("user_id", type=int)
    desde = request.args.get("desde")
    hasta = request.args.get("hasta")
    try:
        desde_d = datetime.strptime(desde, "%Y-%m-%d").date() if desde else date.today() - timedelta(days=7)
        hasta_d = datetime.strptime(hasta, "%Y-%m-%d").date() if hasta else date.today()
    except ValueError:
        desde_d = date.today() - timedelta(days=7)
        hasta_d = date.today()
    # Base: solo fichajes de usuarios de mi empresa
    q = Fichaje.query.join(User).filter(User.deleted_at.is_(None))
    if current_user.company_id is not None:
        q = q.filter(User.company_id == current_user.company_id)
    q = q.filter(
        Fichaje.fecha_hora >= datetime.combine(desde_d, datetime.min.time()),
        Fichaje.fecha_hora <= datetime.combine(hasta_d, datetime.max.time()),
    )
    if user_id:
        q = q.filter(Fichaje.user_id == user_id)
    fichajes_list = q.order_by(Fichaje.fecha_hora.desc()).limit(500).all()
    usuarios_list = _usuarios_de_mi_empresa().all()
    return render_template(
        "admin/fichajes.html",
        fichajes=fichajes_list,
        usuarios=usuarios_list,
        user_id=user_id,
        desde=desde_d.isoformat(),
        hasta=hasta_d.isoformat(),
    )


def _fichaje_pertenece_a_mi_empresa(f):
    """Comprueba que el fichaje sea de un usuario de la empresa del admin."""
    if current_user.company_id is None:
        return True
    return f.user and f.user.company_id == current_user.company_id


@admin_bp.route("/fichajes/<int:fichaje_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def fichaje_edit(fichaje_id):
    f = Fichaje.query.get_or_404(fichaje_id)
    if not _fichaje_pertenece_a_mi_empresa(f):
        abort(404)
    if request.method == "POST":
        fecha = request.form.get("fecha_hora")
        if fecha:
            try:
                f.fecha_hora = datetime.fromisoformat(fecha.replace("Z", "+00:00"))
            except ValueError:
                pass
        f.tipo = request.form.get("tipo") or f.tipo
        db.session.commit()
        flash("Registro actualizado.", "success")
        return redirect(url_for("admin.fichajes", user_id=f.user_id))
    return render_template("admin/fichaje_edit.html", fichaje=f)


@admin_bp.route("/fichajes/<int:fichaje_id>/delete", methods=["POST"])
@login_required
@admin_required
def fichaje_delete(fichaje_id):
    f = Fichaje.query.get_or_404(fichaje_id)
    if not _fichaje_pertenece_a_mi_empresa(f):
        abort(404)
    user_id = f.user_id
    db.session.delete(f)
    db.session.commit()
    flash("Registro eliminado.", "info")
    return redirect(url_for("admin.fichajes", user_id=user_id))
