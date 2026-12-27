from backend.hiking import service
from backend.hiking.validation import validate_creation_data_or_throw, validate_update_data_or_throw
from backend.models import Role
from flask import Blueprint, g, request
from backend.auth.decorators import role_required


hiking_bp = Blueprint("hiking", __name__)

@hiking_bp.post("/create")
@role_required(Role.AUTHOR)
def create_hiking():
    user = g.current_user
    raw_data = request.get_json()
    validate_creation_data_or_throw(user, raw_data)
    service.create(user, raw_data)
    return {"message": "Uspesno je napravljena planinskka ruta", "hikingRoute": raw_data}



@hiking_bp.get("/get_by_id/<int:hiking_id>")
@role_required(Role.AUTHOR, Role.HIKER)
def get_hiking_by_id(hiking_id: int):
    hiking = service.get_by_id(hiking_id)
    return {"message": "Uspesno je procitana planinskka ruta", "hikingRoute": hiking}



@hiking_bp.get("/get_all")
@role_required(Role.AUTHOR, Role.HIKER)
def get_all_hiking():
    hikings = service.get_all()
    return {"message": "Uspesno su procitane planinskke rute", "hikingRoutes": hikings}



@hiking_bp.post("/update")
@role_required(Role.AUTHOR)
def update_hiking():
    user = g.current_user
    raw_data = request.get_json()
    validate_update_data_or_throw(user, raw_data)
    service.create(user, raw_data)
    return {"message": "Uspesno je azurirana planinskka ruta", "hikingRoute": raw_data}



@hiking_bp.delete("/delete_by_id/<int:hiking_id>")
@role_required(Role.AUTHOR)
def delete_hiking_by_id(hiking_id: int):
    user = g.current_user
    service.delete_by_id(user, hiking_id)
    return {"message": "Uspesno je obrisana planinskka ruta"}



# For ratings

@hiking_bp.get("/get_ratings_for/<int:hiking_id>")
@role_required(Role.HIKER)
def get_ratings_for_hiking_by_id(hiking_id: int):
    ratings = service.get_ratings_for_route_by_id(hiking_id)
    return {"message": "Uspesno su uzete ocene za planinsku rutu", "ratings": ratings}



@hiking_bp.post("/create_rating")
@role_required(Role.HIKER)
def create_rating():
    user = g.current_user
    raw_data = request.get_json()
    service.add_rating(user, raw_data)
    return {"message": "Uspesno je dodata ocena za planinsku rutu", "rating": raw_data}



@hiking_bp.post("/update_rating")
@role_required(Role.HIKER)
def update_rating():
    user = g.current_user
    raw_data = request.get_json()
    validate_update_data_or_throw(user, raw_data)
    service.update_rating(user, raw_data)
    return {"message": "Uspesno je azurirana ocena za planinsku ruu", "hikingRoute": raw_data}



@hiking_bp.delete("/delete_rating_by_id/<int:rating_id>")
@role_required(Role.HIKER)
def delete_rating_by_id(rating_id: int):
    user = g.current_user
    service.delete_rating_by_id(user, rating_id)
    return {"message": "Uspesno je obrisana planinskka ruta"}
