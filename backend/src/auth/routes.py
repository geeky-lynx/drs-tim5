from flask import Blueprint

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/login")
def login():
    return {"message": "IN PROGRESS"}
