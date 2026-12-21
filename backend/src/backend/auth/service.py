from functools import lru_cache

from flask import current_app
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from backend.auth import login_guard
from backend.errors import ApiError
from backend.extensions import db
from backend.models import Role, User


@lru_cache(maxsize=1)
def _dummy_hash() -> str:
    return generate_password_hash("nepostojeci-korisnik")


def _find_by_email(email: str) -> User | None:
    return db.session.scalar(select(User).where(User.email == email))


def _email_taken() -> ApiError:
    return ApiError(
        409,
        "email_taken",
        "Nalog sa ovom email adresom već postoji.",
        {"email": "Email adresa je zauzeta."},
    )


def register_user(data: dict) -> User:
    if _find_by_email(data["email"]):
        raise _email_taken()

    fields = {key: value for key, value in data.items() if key != "password"}
    user = User(**fields, role=Role.HIKER.value)
    user.set_password(data["password"])
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if _find_by_email(data["email"]):
            raise _email_taken()
        raise
    return user


def authenticate(email: str, password: str) -> User:
    login_guard.ensure_not_blocked(email)

    user = _find_by_email(email)
    if user is None:
        check_password_hash(_dummy_hash(), password)
        valid = False
    else:
        valid = user.check_password(password)

    if not valid:
        message = "Pogrešan email ili lozinka."
        if login_guard.record_failure(email):
            minutes = max(current_app.config["LOGIN_BLOCK_SECONDS"] // 60, 1)
            message += f" Nalog je zaključan na {minutes} min zbog previše neuspešnih pokušaja."
        raise ApiError(401, "invalid_credentials", message)

    login_guard.clear_failures(email)
    return user
