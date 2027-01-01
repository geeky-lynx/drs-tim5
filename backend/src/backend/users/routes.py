from flask import Blueprint, g, request

from backend.auth.decorators import login_required, role_required
from backend.users.service import update_profile, review_author_request, delete_user, get_all_users

from backend.users.service import submit_author_request, get_author_requests

from backend.models import Role

from backend.users.avatar import save_avatar

from io import BytesIO
from flask import send_file
from backend.extensions import db
from backend.models import User
from backend.errors import ApiError

from backend.extensions import socketio 

from backend.users.service import get_author_profile
from backend.users.service import get_admin_stats

#blueprint groups all API routes related to users
users_bp = Blueprint("users", __name__)

#using PATCH for changing data within a profile
@users_bp.patch("/me")
@login_required
def update_me():
    #login_required checks JWT and sets g.current_user so we know whose account is set for changes
    user = g.current_user

    #data frontend sends in JSON format
    data = request.get_json(silent = True)

    #services check data and keeps the changes in the database
    user = update_profile(user, data)

    #to_dict() makes the user into readable data for frontend
    return {"user": user.to_dict()}, 200

@users_bp.post("/me/author-request")
@login_required
def request_author_role():
    user = g.current_user

    author_request = submit_author_request(user)
    socketio.emit("author_request_created", {"id": author_request.id, "user_id": user.id}, to="admins")
    return{"id": author_request.id, "status": author_request.status}, 200

admin_bp = Blueprint("admin", __name__)
@admin_bp.get("/author-requests")
@role_required(Role.ADMIN)
def list_author_requests():
    requests = get_author_requests()
    return {"requests": requests}, 200

@admin_bp.patch("/author-requests/<int:request_id>")
@role_required(Role.ADMIN)
def review_request(request_id):
    data = request.get_json(silent = True)
    author_request = review_author_request(request_id, data)
    return{"id": author_request.id, "status": author_request.status, "rejection_reason": author_request.rejection_reason,}, 200

@admin_bp.delete("/users/<int:user_id>")
@role_required(Role.ADMIN)
def remove_user(user_id):
    delete_user(user_id, g.current_user.id)
    return "", 204

@admin_bp.get("/users")
@role_required(Role.ADMIN)
def list_users():
    users = get_all_users()
    return{"users": users}, 200

@users_bp.post("/me/avatar")
@login_required
def upload_avatar():
    #get the logged in user
    user = g.current_user
    file = request.files.get("avatar")
    save_avatar(user, file)
    return{"message": "Slika je sačuvana!"}, 200

@users_bp.get("/<int:user_id>/avatar")
@login_required
def get_avatar(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        raise ApiError(404, "user_not_found", "Korisnik ne postoji!")
    if user.avatar is None:
        raise ApiError(404, "avatar_not_found", "Korisnik nema sliku!")

    return send_file(BytesIO(user.avatar), mimetype = user.avatar_mime)

@users_bp.get("/<int:user_id>/author-profile")
@login_required
def author_profile(user_id):
    return {"author": get_author_profile(user_id)}, 200

@admin_bp.get("/stats")
@role_required(Role.ADMIN)
def admin_stats():
    return {"stats": get_admin_stats()}, 200

