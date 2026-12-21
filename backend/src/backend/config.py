import os

from dotenv import find_dotenv, load_dotenv

MIN_SECRET_BYTES = 32


def load_config(overrides: dict | None = None) -> dict:
    load_dotenv(find_dotenv(usecwd=True))
    config = {
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL"),
        "REDIS_URL": os.getenv("REDIS_URL"),
        "JWT_SECRET": os.getenv("JWT_SECRET"),
        "JWT_TTL_SECONDS": int(os.getenv("JWT_TTL_SECONDS", "3600")),
        "LOGIN_MAX_ATTEMPTS": int(os.getenv("LOGIN_MAX_ATTEMPTS", "3")),
        "LOGIN_BLOCK_SECONDS": int(os.getenv("LOGIN_BLOCK_SECONDS", "900")),
        "MAX_CONTENT_LENGTH": 10 * 1024 * 1024,
        "FLASK_DEBUG": bool(os.getenv("FLASK_DEBUG", "False")),

        "SMTP_HOST": os.getenv("SMTP_HOST"),
        "SMTP_PORT": int(os.getenv("SMTP_PORT", "587")),
        "SMTP_USER": os.getenv("SMTP_USER"),
        "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD"),
    }
    config.update(overrides or {})

    for key in ("SQLALCHEMY_DATABASE_URI", "REDIS_URL", "JWT_SECRET"):
        if not config[key]:
            raise RuntimeError(f"Nedostaje podešavanje {key}. Pogledaj .env.example.")
    if len(config["JWT_SECRET"].encode()) < MIN_SECRET_BYTES:
        raise RuntimeError(f"JWT_SECRET mora imati bar {MIN_SECRET_BYTES} bajta.")
    return config
