# minerva-accesos/app/services/horas.py
from datetime import datetime, date, timedelta
from collections import defaultdict
from app.models.fichaje import Fichaje


def _pares_entrada_salida(fichajes_ordenados):
    """Agrupa por día y devuelve pares (entrada, salida) por día. Entrada sin salida → (entrada, None)."""
    por_dia = defaultdict(list)
    for f in fichajes_ordenados:
        d = f.fecha_hora.date() if hasattr(f.fecha_hora, "date") else f.fecha_hora
        por_dia[d].append(f)
    resultado = []
    for d in sorted(por_dia.keys(), reverse=True):
        lista = sorted(por_dia[d], key=lambda x: x.fecha_hora)
        i = 0
        while i < len(lista):
            if lista[i].tipo == "entrada":
                entrada = lista[i]
                salida = None
                if i + 1 < len(lista) and lista[i + 1].tipo == "salida":
                    salida = lista[i + 1]
                    i += 2
                else:
                    i += 1
                resultado.append((d, entrada, salida))
            else:
                i += 1
    return resultado


def minutos_trabajados_dia(fichajes_dia):
    """Calcula minutos trabajados en un día a partir de pares entrada-salida."""
    pares = _pares_entrada_salida(fichajes_dia)
    total = 0
    for _d, entrada, salida in pares:
        if salida:
            delta = salida.fecha_hora - entrada.fecha_hora
            total += int(delta.total_seconds() / 60)
    return total


def resumen_dia(user_id, dia: date):
    """Para un usuario y una fecha: minutos totales, si el día está completo, y lista de tramos (entrada–salida).
    Cada tramo puede ser hora de comida, asuntos propios, etc. Entrada sin salida → tramo con hora_salida None y 0 min."""
    from app import db
    inicio = datetime.combine(dia, datetime.min.time())
    fin = inicio + timedelta(days=1)
    fichajes = (
        Fichaje.query.filter_by(user_id=user_id)
        .filter(Fichaje.fecha_hora >= inicio, Fichaje.fecha_hora < fin)
        .order_by(Fichaje.fecha_hora)
        .all()
    )
    pares = _pares_entrada_salida(fichajes)
    tramos = []
    total_minutos = 0
    for _, entrada, salida in pares:
        if salida:
            mins = int((salida.fecha_hora - entrada.fecha_hora).total_seconds() / 60)
            total_minutos += mins
            tramos.append({
                "hora_entrada": entrada.fecha_hora,
                "hora_salida": salida.fecha_hora,
                "minutos": mins,
            })
        else:
            tramos.append({
                "hora_entrada": entrada.fecha_hora,
                "hora_salida": None,
                "minutos": 0,
            })
    ultimo = fichajes[-1] if fichajes else None
    completo = ultimo and ultimo.tipo == "salida"
    return total_minutos, completo, tramos


def resumen_semana(user_id, hasta_fecha: date = None):
    """Resumen por día de la semana actual: cada día incluye lista de tramos (varios pares entrada–salida)."""
    hasta_fecha = hasta_fecha or date.today()
    lunes = hasta_fecha - timedelta(days=hasta_fecha.weekday())
    dias_semana = [lunes + timedelta(days=i) for i in range(7)]
    total_minutos = 0
    por_dia = []
    for d in dias_semana:
        if d > hasta_fecha:
            break
        minutos, completo, tramos = resumen_dia(user_id, d)
        total_minutos += minutos
        por_dia.append({
            "fecha": d,
            "minutos": minutos,
            "completo": completo,
            "tramos": tramos,
        })
    return total_minutos, por_dia
