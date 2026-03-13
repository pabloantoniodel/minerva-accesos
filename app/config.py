# minerva-accesos/app/config.py
import os
from dotenv import load_dotenv

load_dotenv()


def get_database_url():
    """Usa la misma base de datos que Minerva (POSTGRES_*) si no hay DATABASE_URL."""
    url = os.getenv("DATABASE_URL", "").strip() or os.getenv("SQLALCHEMY_DATABASE_URI", "").strip()
    if url:
        return url
    user = os.getenv("POSTGRES_USER", "minerva")
    password = os.getenv("POSTGRES_PASSWORD", "")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "minerva")
    if host and db:
        return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return "sqlite:///minerva_accesos.db"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_DATABASE_URI = get_database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    # Ubicación permitida (opcional)
    OFICINA_LAT = float(os.getenv("OFICINA_LAT", 0) or 0)
    OFICINA_LON = float(os.getenv("OFICINA_LON", 0) or 0)
    OFICINA_RADIO_M = float(os.getenv("OFICINA_RADIO_M", 200) or 200)
