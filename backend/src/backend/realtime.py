"""Zajednički WebSocket (Socket.IO) sloj.

Klijent se povezuje sa JWT tokenom: io(URL, { auth: { token } }).
Prijavu veze obrađuje handle_connect u socket_events.py: svaki korisnik ulazi u sobu
"user:<id>" i "token:<jti>", a administratori i u sobu "admins". Ostali delovi
aplikacije šalju događaje funkcijama ispod (notify_user, notify_admins, notify_users).

Događaji (dogovor sa frontendom, detalji u API.md):
  "notification"     - obaveštenje za jednog korisnika  {type, message, data}
  "admin_event"      - događaj za administratore        {type, data}
"""

from urllib.parse import urlsplit

from flask import Flask
from flask_socketio import SocketIO

ADMINS_ROOM = "admins"

_socketio = SocketIO()


def get_socketio() -> SocketIO:
    return _socketio


def user_room(user_id: int) -> str:
    return f"user:{user_id}"


def _origin_checker(allowed: list[str]):
    """Dozvoljava adrese iz CORS_ORIGINS i stranicu sa iste adrese kao server.

    Iza nginx-a (Docker) frontend i API su na istoj adresi, pa ovo radi i kada se
    aplikacija otvori sa drugog računara (npr. http://192.168.1.10:8080).
    """

    def check(origin, environ):
        if origin in allowed:
            return True
        host = environ.get("HTTP_X_FORWARDED_HOST") or environ.get("HTTP_HOST")
        return bool(origin and host) and urlsplit(origin).netloc == host.split(",")[0].strip()

    return check


def init_realtime(app: Flask) -> None:
    _socketio.init_app(
        app,
        cors_allowed_origins=_origin_checker(app.config["CORS_ORIGINS"]),
        message_queue=app.config["SOCKETIO_MESSAGE_QUEUE"] or None,
        async_mode="threading",
    )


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
