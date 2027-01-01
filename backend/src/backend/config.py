import os

from dotenv import find_dotenv, load_dotenv

MIN_SECRET_BYTES = 32


def _flag(name: str, default: str = "false") -> bool:
    # bool("false") je True, pa tekst iz .env-a poredimo eksplicitno
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


def _list(name: str, default: str) -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


def load_config(overrides: dict | None = None) -> dict:
    load_dotenv(find_dotenv(usecwd=True))
    # TODO: Procistiti malo polja, deluje mi kao da ima moze
    #       Mozda i nema potrebe, ali nisam siguran
    #       - Marko
    config = {
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL"),
        "SQLALCHEMY_ENGINE_OPTIONS": {"pool_pre_ping": True},
        "REDIS_URL": os.getenv("REDIS_URL"),
        "JWT_SECRET": os.getenv("JWT_SECRET"),
        "JWT_TTL_SECONDS": int(os.getenv("JWT_TTL_SECONDS", "3600")),
        "LOGIN_MAX_ATTEMPTS": int(os.getenv("LOGIN_MAX_ATTEMPTS", "3")),
        "LOGIN_BLOCK_SECONDS": int(os.getenv("LOGIN_BLOCK_SECONDS", "900")),
        "MAX_CONTENT_LENGTH": 10 * 1024 * 1024,
        "FLASK_DEBUG": bool(os.getenv("FLASK_DEBUG", "False")),
        "DEBUG": _flag("FLASK_DEBUG"),
        # Adrese klijenta kojima je dozvoljen pristup (CORS i WebSocket), odvojene zarezom
        "CORS_ORIGINS": _list("CORS_ORIGINS", "http://localhost:5173"),
        # Redis kanal preko koga i drugi procesi (worker-i) mogu da šalju WebSocket događaje.
        # Prazno = bez reda poruka (dovoljno za jedan proces i za testove).
        "SOCKETIO_MESSAGE_QUEUE": os.getenv("SOCKETIO_MESSAGE_QUEUE", os.getenv("REDIS_URL")),
        "HOST": os.getenv("HOST", "127.0.0.1"),
        "PORT": int(os.getenv("PORT", "5000")),

        "SMTP_HOST": os.getenv("SMTP_HOST"),
        "SMTP_PORT": int(os.getenv("SMTP_PORT", "587")),
        "SMTP_USER": os.getenv("SMTP_USER"),
        "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD"),
        "SMTP_FROM": os.getenv("SMTP_FROM") or os.getenv("SMTP_USER"),
        "SMTP_STARTTLS": _flag("SMTP_STARTTLS", "true"),
    }
    config.update(overrides or {})

    for key in ("SQLALCHEMY_DATABASE_URI", "REDIS_URL", "JWT_SECRET"):
        if not config[key]:
            raise RuntimeError(f"Nedostaje podešavanje {key}. Pogledaj .env.example.")
    if len(config["JWT_SECRET"].encode()) < MIN_SECRET_BYTES:
        raise RuntimeError(f"JWT_SECRET mora imati bar {MIN_SECRET_BYTES} bajta.")
    return config
