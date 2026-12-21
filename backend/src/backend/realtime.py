"""Zajednički WebSocket (Socket.IO) sloj.

Klijent se povezuje sa JWT tokenom: io(URL, { auth: { token } }).
Posle uspešne prijave svaki korisnik ulazi u sobu "user:<id>", a administratori
i u sobu "admins". Ostali delovi aplikacije ne rade direktno sa socketio objektom,
već pozivaju funkcije ispod (notify_user, notify_admins, notify_users).

Događaji (dogovor sa frontendom, detalji u API.md):
  "notification"     - obaveštenje za jednog korisnika  {type, message, data}
  "admin_event"      - događaj za administratore        {type, data}
"""

from flask import Flask, request
from flask_socketio import SocketIO, join_room

from backend.errors import ApiError

ADMINS_ROOM = "admins"

_socketio = SocketIO()



def get_socketio() -> SocketIO:
    return _socketio


def user_room(user_id: int) -> str:
    return f"user:{user_id}"


def init_realtime(app: Flask) -> None:
    _socketio.init_app(
        app,
        cors_allowed_origins=app.config["CORS_ORIGINS"],
        message_queue=app.config["SOCKETIO_MESSAGE_QUEUE"] or None,
        async_mode="threading",
    )


@_socketio.on("connect")
def handle_connect(auth):
    # Uvoz ovde da izbegnemo kružni uvoz (decorators -> models -> extensions)
    from backend.auth.tokens import verify_token
    from backend.extensions import db
    from backend.models import Role, User

    token = auth.get("token") if isinstance(auth, dict) else None
    if not token:
        return False  # odbija vezu

    try:
        payload = verify_token(token)
    except ApiError:
        return False

    user = db.session.get(User, int(payload["sub"]))
    if user is None:
        return False

    join_room(user_room(user.id))
    if user.role == Role.ADMIN.value:
        join_room(ADMINS_ROOM)
    _socketio.emit("connected", {"user_id": user.id, "role": user.role}, to=request.sid)
    return None


def notify_user(user_id: int, type_: str, message: str, data: dict | None = None) -> None:
    """Šalje obaveštenje jednom korisniku (svim njegovim otvorenim tabovima)."""
    _socketio.emit(
        "notification",
        {"type": type_, "message": message, "data": data or {}},
        to=user_room(user_id),
    )


def notify_users(user_ids, type_: str, message: str, data: dict | None = None) -> None:
    """Isto obaveštenje za više korisnika (npr. pratioci staze)."""
    for user_id in set(user_ids):
        notify_user(user_id, type_, message, data)


def notify_admins(type_: str, data: dict | None = None) -> None:
    """Događaj koji vide svi prijavljeni administratori."""
    _socketio.emit("admin_event", {"type": type_, "data": data or {}}, to=ADMINS_ROOM)


def external_emitter(redis_url: str) -> SocketIO:
    """Za zasebne procese (worker za nevreme, imejl...) koji nemaju Flask server.

    Primer:  emitter = external_emitter(REDIS_URL)
             emitter.emit("notification", {...}, to=user_room(5))
    Poruka ide kroz Redis do Flask servera, a on je prosleđuje klijentu.
    """
    return SocketIO(message_queue=redis_url)
