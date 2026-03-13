# minerva-accesos/app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_override=None):
    app = Flask(__name__)
    from app.config import Config
    app.config.from_object(Config)
    if config_override:
        app.config.update(config_override)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Inicie sesión para acceder."

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp, url_prefix="/")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    with app.app_context():
        # Solo crear tablas propias de accesos (user, role, company ya existen en Minerva)
        from app.models.fichaje import Fichaje
        from app.models.ubicacion_permitida import UbicacionPermitida
        db.Model.metadata.create_all(
            db.engine,
            tables=[Fichaje.__table__, UbicacionPermitida.__table__],
        )

    return app
