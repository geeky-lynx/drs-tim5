import time
from uuid import uuid4

import jwt
from flask import current_app

from backend.errors import ApiError
from backend.extensions import redis_client

ALGORITHM = "HS256"


def _blacklist_key(jti: str) -> str:
    return f"jwt:blacklist:{jti}"


def create_token(user_id: int) -> str:
    now = int(time.time())
    payload = {
        "sub": str(user_id),
        "jti": uuid4().hex,
        "iat": now,
        "exp": now + current_app.config["JWT_TTL_SECONDS"],
    }
    return jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm=ALGORITHM)


def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=[ALGORITHM],
            options={"require": ["sub", "jti", "iat", "exp"]},
        )
    except jwt.ExpiredSignatureError:
        raise ApiError(401, "token_expired", "Sesija je istekla. Prijavite se ponovo.")
    except jwt.InvalidTokenError:
        raise ApiError(401, "invalid_token", "Token nije ispravan.")

    if redis_client.client.exists(_blacklist_key(payload["jti"])):
        raise ApiError(401, "token_revoked", "Odjavljeni ste. Prijavite se ponovo.")
    return payload


def revoke_token(payload: dict) -> None:
    remaining = max(int(payload["exp"] - time.time()) + 1, 1)
    redis_client.client.set(_blacklist_key(payload["jti"]), "1", ex=remaining)
