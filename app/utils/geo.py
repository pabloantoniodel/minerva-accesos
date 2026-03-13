# minerva-accesos/app/utils/geo.py
import math


def distancia_haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia en metros entre dos puntos (aproximación Haversine)."""
    R = 6371000  # radio Tierra en metros
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def dentro_de_zona(lat: float, lon: float, centro_lat: float, centro_lon: float, radio_m: float) -> bool:
    if not lat or not lon or not radio_m:
        return False
    return distancia_haversine_m(lat, lon, centro_lat, centro_lon) <= radio_m
