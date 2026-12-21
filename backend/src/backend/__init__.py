from flask import Flask
from flask_cors import CORS

from backend.config import load_config
from backend.errors import register_error_handlers
from backend.extensions import db, migrate, redis_client, socketio
from backend.realtime import init_realtime, socketio
from backend.hiking.routes import hiking_bp


def create_app(overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(load_config(overrides))

    db.init_app(app)
    migrate.init_app(app, db)
    redis_client.init_app(app)
    register_error_handlers(app)
    socketio.init_app(app)

    # Dozvoljavamo pozive samo sa adrese klijenta (CORS_ORIGINS u .env)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    init_realtime(app)

    from backend import models  # noqa: F401

    # Svaki deo aplikacije ima svoj blueprint; svi su pod /api
    from backend.auth.routes import auth_bp
    from backend.health import health_bp
    from backend.users.routes import admin_bp, users_bp

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    # Osoba 3: ovde dodati trails_bp sa url_prefix="/api/trails"
    from backend import socket_events #noqa: F401
    app.register_blueprint(hiking_bp, url_prefix="/api/hiking")
    
    return app


def main() -> None:
    """Lokalno pokretanje (uv run backend). U Docker-u se koristi gunicorn."""
    app = create_app()
    socketio.run(
        app,
        host=app.config["HOST"],
        port=app.config["PORT"],
        debug=app.config["DEBUG"],
        allow_unsafe_werkzeug=True,
    )
    # TODO(marko): ako je ovaj kod iznad ok, ovaj komentar moze da se izbrise
    # socketio.run(app, port = 5000, allow_unsafe_werkzeug=True)
