from backend.errors import ApiError
from backend.extensions import db
from backend.hiking.validation import validate_creation_data_or_throw, validate_rating_creation_data_or_throw, validate_rating_update_data_or_throw, validate_update_data_or_throw
from backend.models import User, HikingRoute
from backend.models.hiking_rating import HikingRating
from sqlalchemy.exc import IntegrityError



def create(user: User, data: dict):
    validate_creation_data_or_throw(user, data)
    hiking = HikingRoute(
        author_id = int(data["author_id"]),
        mountain = data["mountain"],
        track_kind = data["track_kind"],
        length = float(data["length"]),
        altitude = float(data["altitude"]),
        highest_point_latitude = float(data["highest_point_latitude"]),
        highest_point_longitude = float(data["highest_point_longitude"]),
        recommended_season = data["recommended_season"],
        recommended_daytime = data["recommended_daytime"],
        estimated_duration = int(data["estimated_duration"]),
        difficulty = data["difficulty"],
        recommended_team_size = data["recommended_team_size"],
        required_equipment = data["required_equipment"],
        description = data["description"],
        picture_url = data["picture_url"],
        additional_marks = data["additional_marks"],
    )

    try:
        db.session.add(hiking)
        db.session.commit()
    except IntegrityError as error:
        print(error)
        db.session.rollback()
        raise ApiError(409, "request_conflict", "Zahtev za dodavanje nije sacuvan")



def get_by_id(id: int):
    hiking = HikingRoute.query.filter_by(id = id).first()
    if hiking is None:
        raise ApiError(404, "not_found", "Planinska ruta ne postoji")
    return hiking.to_dto()



def get_all():
    hikings = HikingRoute.query.all()
    if hikings is None:
        raise ApiError(404, "not_found", "Planinske rute ne postoje")
    return [hiking.to_dto() for hiking in hikings]



def update(user: User, data: dict):
    validate_update_data_or_throw(user, data)
    
    id = int(data["id"])
    _hiking = HikingRoute.query.filter_by(id = id).first()
    if _hiking is None:
        raise ApiError(404, "not_found", "Planinska ruta ne postoji")
    hiking: HikingRoute = _hiking
        
    if user.id != int(data["author_id"]):
        raise ApiError(403, "unauthorized", "Niste autor ove rute")
        
    if "mountain" in data:
        hiking.mountain = data["mountain"],
    if "track_kind" in data:
        hiking.track_kind = data["track_kind"],
    if "length" in data:
        hiking.length = float(data["length"]),
    if "altitude" in data:
        hiking.altitude = float(data["altitude"]),
    if "highest_point_latitude" in data:
        hiking.highest_point_latitude = float(data["highest_point_latitude"]),
    if "highest_point_longitude" in data:
        hiking.highest_point_longitude = float(data["highest_point_longitude"]),
    if "recommended_season" in data:
        hiking.recommended_season = data["recommended_season"],
    if "recommended_daytime" in data:
        hiking.recommended_daytime = data["recommended_daytime"],
    if "estimated_duration" in data:
        hiking.estimated_duration = int(data["estimated_duration"]),
    if "difficulty" in data:
        hiking.difficulty = data["difficulty"],
    if "recommended_team_size" in data:
        hiking.recommended_team_size = data["recommended_team_size"],
    if "required_equipment" in data:
        hiking.required_equipment = data["required_equipment"],
    if "description" in data:
        hiking.description = data["description"],
    if "picture_url" in data:
        hiking.picture_url = data["picture_url"],
    if "additional_marks" in data:
        hiking.additional_marks = data["additional_marks"],

    try:
        db.session.commit()
    except IntegrityError as error:
        print(error)
        db.session.rollback()
        raise ApiError(409, "request_conflict", "Zahtev za azuriranje nije sacuvan")



def delete_by_id(user: User, id: int):
    hiking = HikingRoute.query.filter_by(id = id).first()
    if hiking is None:
        raise ApiError(404, "not_found", "Planinska ruta ne postoji")

    if user.id != hiking.author_id:
        raise ApiError(403, "unauthorized", "Nije vasa planinska ruta")

    try:
        db.session.delete(hiking)
        db.session.commit()
    except IntegrityError as error:
        print(error)
        db.session.rollback()
        raise ApiError(409, "request_conflict", "Zahtev za brisanje nije prosao")



# For ratings
def get_ratings_for_route_by_id(hiking_id: int):
    ratings = HikingRating.query.filter_by(hiking_id = hiking_id).all()
    if ratings is None:
        raise ApiError(404, "not_found", "Ocene za planinsku rutu ne postoje")
    return [rating.to_dto() for rating in ratings]



def add_rating(user: User, data: dict):
    validate_rating_creation_data_or_throw(user, data)
    rating = HikingRating(
        user_id = int(data["author_id"]),
        hiking_id = int(data["hiking_id"]),
        stars = int(data["stars"])
    )

    try:
        db.session.add(rating)
        db.session.commit()
    except IntegrityError as error:
        print(error)
        db.session.rollback()
        raise ApiError(409, "request_conflict", "Zahtev za dodavanje nije sacuvan")



def update_rating(user: User, data: dict):
    validate_rating_update_data_or_throw(user, data)
    
    id = int(data["id"])
    _hiking = HikingRoute.query.filter_by(id = id).first()
    if _hiking is None:
        raise ApiError(404, "not_found", "Planinska ruta ne postoji")
    hiking: HikingRoute = _hiking
        
    if user.id != int(data["author_id"]):
        raise ApiError(403, "unauthorized", "Niste autor ove rute")
        
    if "stars" in data:
        hiking.mountain = data["stars"],
    

    try:
        db.session.commit()
    except IntegrityError as error:
        print(error)
        db.session.rollback()
        raise ApiError(409, "request_conflict", "Zahtev za azuriranje nije sacuvan")



def delete_rating_by_id(user: User, id: int):
    rating = HikingRating.query.filter_by(id = id).first()
    if rating is None:
        raise ApiError(404, "not_found", "Ocena za planinsku rutu ne postoji")

    if user.id != rating.user_id:
        raise ApiError(403, "unauthorized", "Nije vasa ocena")
        
    try:
        db.session.delete(rating)
        db.session.commit()
    except IntegrityError as error:
        print(error)
        db.session.rollback()
        raise ApiError(409, "request_conflict", "Zahtev za brisanje nije prosao")
