from flask import request
from flask_socketio import join_room
from backend.extensions import socketio, db
from backend.auth.tokens import verify_token
from backend.models import User, Role
from backend.errors import ApiError

@socketio.on("connect")
def handle_connect(auth):
    if not auth or not isinstance(auth, dict):
        return False


    token = auth.get("token")
    if not token or not isinstance(token, str):
        return False

    try:
        data = verify_token(token)
        user = db.session.get(User, int(data["sub"]))
    except(ApiError, ValueError, TypeError):
        return False

    print("Socket korisnik:", user.role if user else None, flush=True)

    if user is None:
        return False

    join_room(f"token:{data['jti']}")
    join_room(f"user:{user.id}")

    if user.role == Role.ADMIN.value:
        join_room("admins")

    socketio.emit("connected", {"user_id": user.id, "role": user.role}, to=request.sid,)

def disconnect_token(jti):
    room = f"token:{jti}"
    connections = list(socketio.server.manager.get_participants("/", room))

    for sid, _ in connections:
        socketio.server.disconnect(sid, namespace = "/")
