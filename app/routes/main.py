# minerva-accesos/app/routes/main.py
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, make_response
from flask_login import login_required, current_user
from app import db
from app.models.fichaje import Fichaje
from app.models.ubicacion_permitida import UbicacionPermitida
from app.services.horas import resumen_dia, resumen_semana
from app.utils.geo import dentro_de_zona
from sqlalchemy import func
import csv
import io

main_bp = Blueprint("main", __name__)

# Rutas de empleado: todos los datos (dashboard, historial, export) son solo del usuario actual.
# No se usa nunca user_id de la petición; siempre current_user.id.


def _get_client_ip():
    return request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr


def _comprobar_zona(lat, lon):
    """Comprueba si (lat, lon) está en alguna ubicación permitida o en la config OFICINA_*."""
    if lat is None or lon is None:
        return None
    ubicaciones = UbicacionPermitida.query.all()
    for u in ubicaciones:
        if dentro_de_zona(lat, lon, u.latitude, u.longitude, u.radio_metros):
            return True
    from flask import current_app
    clat = current_app.config.get("OFICINA_LAT") or 0
    clon = current_app.config.get("OFICINA_LON") or 0
    radio = current_app.config.get("OFICINA_RADIO_M") or 200
    if clat and clon and radio:
        return dentro_de_zona(lat, lon, clat, clon, radio)
    return None


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        if getattr(current_user, "is_admin", False):
            return redirect(url_for("admin.index"))
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    hoy = date.today()
    minutos_hoy, completo_hoy, _ = resumen_dia(current_user.id, hoy)
    total_semana, por_dia_semana = resumen_semana(current_user.id, hasta_fecha=hoy)
    # Si el último fichaje es entrada, solo mostrar botón Salida; si no, solo Entrada
    ultimo = (
        Fichaje.query.filter_by(user_id=current_user.id)
        .order_by(Fichaje.fecha_hora.desc())
        .limit(1)
        .first()
    )
    mostrar_solo_salida = ultimo is not None and (ultimo.tipo or "").strip().lower() == "entrada"
    hora_entrada = ultimo.fecha_hora if mostrar_solo_salida and ultimo else None
    return render_template(
        "main/dashboard.html",
        minutos_hoy=minutos_hoy,
        completo_hoy=completo_hoy,
        total_semana_minutos=total_semana,
        por_dia_semana=por_dia_semana,
        mostrar_solo_salida=mostrar_solo_salida,
        hora_entrada=hora_entrada,
    )


@main_bp.route("/fichar", methods=["POST"])
@login_required
def fichar():
    data = request.get_json() or {}
    tipo = (data.get("tipo") or "").strip().lower()
    if tipo not in ("entrada", "salida"):
        return jsonify({"ok": False, "error": "tipo debe ser 'entrada' o 'salida'"}), 400
    lat = data.get("latitude")
    lon = data.get("longitude")
    if lat is not None:
        try:
            lat = float(lat)
        except (TypeError, ValueError):
            lat = None
    if lon is not None:
        try:
            lon = float(lon)
        except (TypeError, ValueError):
            lon = None
    ip = _get_client_ip()
    dentro = _comprobar_zona(lat, lon)
    f = Fichaje(
        user_id=current_user.id,
        tipo=tipo,
        fecha_hora=datetime.utcnow(),
        latitude=lat,
        longitude=lon,
        ip_cliente=ip,
        dentro_zona=dentro,
    )
    db.session.add(f)
    db.session.commit()
    return jsonify({"ok": True, "id": f.id, "tipo": tipo, "dentro_zona": dentro})


@main_bp.route("/historial")
@login_required
def historial():
    # Solo datos del usuario actual; ignorar cualquier user_id en la URL
    pagina = request.args.get("page", 1, type=int)
    por_pagina = 20
    # Listar días con resumen (agrupamos por día)
    # Días distintos con al menos un fichaje
    dias_query = (
        db.session.query(func.date(Fichaje.fecha_hora).label("dia"))
        .filter(Fichaje.user_id == current_user.id)
        .distinct()
        .order_by(func.date(Fichaje.fecha_hora).desc())
    )
    todos_dias = [r[0] for r in dias_query.all()]
    total_dias = len(todos_dias)
    offset = (pagina - 1) * por_pagina
    dias_pagina = todos_dias[offset : offset + por_pagina]
    filas = []
    for d in dias_pagina:
        minutos, completo, tramos = resumen_dia(current_user.id, d)
        filas.append({
            "fecha": d,
            "minutos": minutos,
            "completo": completo,
            "tramos": tramos,
        })
    return render_template(
        "main/historial.html",
        filas=filas,
        pagina=pagina,
        total_paginas=(total_dias + por_pagina - 1) // por_pagina if total_dias else 1,
        total_dias=total_dias,
    )


@main_bp.route("/export/csv")
@login_required
def export_csv():
    # Solo exportar fichajes del usuario actual
    desde = request.args.get("desde")
    hasta = request.args.get("hasta")
    try:
        desde_d = datetime.strptime(desde, "%Y-%m-%d").date() if desde else date.today() - timedelta(days=30)
        hasta_d = datetime.strptime(hasta, "%Y-%m-%d").date() if hasta else date.today()
    except ValueError:
        desde_d = date.today() - timedelta(days=30)
        hasta_d = date.today()
    fichajes = (
        Fichaje.query.filter_by(user_id=current_user.id)
        .filter(func.date(Fichaje.fecha_hora) >= desde_d, func.date(Fichaje.fecha_hora) <= hasta_d)
        .order_by(Fichaje.fecha_hora)
        .all()
    )
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Fecha/hora", "Tipo", "Latitud", "Longitud", "IP", "Dentro zona"])
    for f in fichajes:
        writer.writerow([
            f.fecha_hora.isoformat() if f.fecha_hora else "",
            f.tipo,
            f.latitude or "",
            f.longitude or "",
            f.ip_cliente or "",
            "Sí" if f.dentro_zona else ("No" if f.dentro_zona is False else ""),
        ])
    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = f"attachment; filename=fichajes_{current_user.email}_{desde_d}_{hasta_d}.csv"
    return response

