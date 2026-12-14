from functools import wraps

from flask import g, request

from backend.auth.tokens import verify_token
from backend.errors import ApiError
from backend.extensions import db
from backend.models import Role, User


def _authenticate() -> None:
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise ApiError(401, "missing_token", "Morate biti prijavljeni.")

    payload = verify_token(token.strip())
    user = db.session.get(User, int(payload["sub"]))
    if user is None:
        raise ApiError(401, "invalid_token", "Nalog više ne postoji.")
    g.current_user = user
    g.token_payload = payload


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        _authenticate()
        return view(*args, **kwargs)

    return wrapper


def role_required(*roles: Role):
    allowed = {Role(role).value for role in roles}

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            _authenticate()
            if g.current_user.role not in allowed:
                raise ApiError(403, "forbidden", "Nemate dozvolu za ovu akciju.")
            return view(*args, **kwargs)

        return wrapper

    return decorator
