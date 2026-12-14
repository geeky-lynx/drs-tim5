from flask import current_app

from backend.errors import ApiError
from backend.extensions import redis_client


def _fail_key(email: str) -> str:
    return f"login:fail:{email}"


def _block_key(email: str) -> str:
    return f"login:block:{email}"


def _blocked_error(seconds: int) -> ApiError:
    return ApiError(
        429,
        "login_blocked",
        "Previše neuspešnih pokušaja. Pokušajte ponovo kasnije.",
        headers={"Retry-After": str(seconds)},
    )


def ensure_not_blocked(email: str) -> None:
    remaining = redis_client.client.ttl(_block_key(email))
    if remaining >= 0:
        raise _blocked_error(max(remaining, 1))


def record_failure(email: str) -> None:
    window = current_app.config["LOGIN_BLOCK_SECONDS"]
    with redis_client.client.pipeline(transaction=True) as pipe:
        pipe.incr(_fail_key(email))
        pipe.expire(_fail_key(email), window, nx=True)
        attempts, _ = pipe.execute()

    if attempts >= current_app.config["LOGIN_MAX_ATTEMPTS"]:
        with redis_client.client.pipeline(transaction=True) as pipe:
            pipe.set(_block_key(email), "1", ex=window)
            pipe.delete(_fail_key(email))
            pipe.execute()
        raise _blocked_error(window)


def clear_failures(email: str) -> None:
    redis_client.client.delete(_fail_key(email))
