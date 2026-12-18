from flask import Blueprint, g, request

from backend.auth.decorators import login_required, role_required
from backend.users.service import update_profile, review_author_request, delete_user, get_all_users

from backend.users.service import submit_author_request, get_author_requests

from backend.models import Role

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