from flask import Blueprint, g, request

from backend.auth.decorators import login_required
from backend.auth.service import authenticate, register_user
from backend.auth.tokens import create_token, revoke_token
from backend.auth.validation import validate_login, validate_registration

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = validate_registration(request.get_json(silent=True))
    user = register_user(data)
    return {"user": user.to_dict()}, 201


@auth_bp.post("/login")
def login():
    email, password = validate_login(request.get_json(silent=True))
    user = authenticate(email, password)
    return {"token": create_token(user.id), "user": user.to_dict()}


@auth_bp.post("/logout")
@login_required
def logout():
    revoke_token(g.token_payload)
    from backend.socket_events import disconnect_token
    disconnect_token(g.token_payload['jti'])
    return "", 204


@auth_bp.get("/me")
@login_required
def me():
    return {"user": g.current_user.to_dict()}
