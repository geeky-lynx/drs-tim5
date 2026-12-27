from backend.errors import ApiError
from backend.models import Role, User



MAX_ALTITUDE = 10_000_000.0

ALLOWED_FIELDS_FOR_SUBMIT = [
    "author_id",
    "mountain",
    "track_kind",
    "length",
    "altitude",
    "highest_point_latitude",
    "highest_point_longitude",
    "recommended_season",
    "recommended_daytime",
    "estimated_duration",
    "difficulty",
    "recommended_team_size",
    "required_equipment",
    "description",
    "picture_url",
    "additional_marks",
]

ALLOWED_FIELDS_FOR_UPDATE = [
    "id",
    "author_id",
    "mountain",
    "track_kind",
    "length",
    "altitude",
    "highest_point_latitude",
    "highest_point_longitude",
    "recommended_season",
    "recommended_daytime",
    "estimated_duration",
    "difficulty",
    "recommended_team_size",
    "required_equipment",
    "description",
    "picture_url",
    "additional_marks",
]

ALLOWED_FIELDS_FOR_RATING_SUBMIT = [
    "user_id",
    "hiking_id",
    "stars",
]

ALLOWED_FIELDS_FOR_RATING_UPDATE = [
    "id",
    "user_id",
    "hiking_id",
    "stars",
]



def _is_coordinates_in_range(latitude: float, longitude: float) -> bool:
    return (-90.0 <= latitude <= 90.0) or (-90.0 <= longitude <= 90.0)



def _is_altitude_in_range(altitude: float) -> bool:
    return 0.0 <= altitude <= MAX_ALTITUDE



def _is_data_format_valid(data: dict, is_id_included: bool) -> bool:
    # Assume fields are already there
    if is_id_included and type(data["id"]) is not int:
        return False
    if type(data["author_id"]) is not int:
        return False
    if isinstance(data["mountain"], str):
        return False
    if isinstance(data["track_kind"], str):
        return False
    if type(data["length"]) is not float:
        return False
    if type(data["altitude"]) is not float:
        return False
    if type(data["highest_point_latitude"]) is not float:
        return False
    if type(data["highest_point_longitude"]) is not float:
        return False
    if isinstance(data["recommended_season"], str):
        return False
    if isinstance(data["recommended_daytime"], str):
        return False
    if type(data["estimated_duration"]) is not int:
        return False
    if isinstance(data["difficulty"], str):
        return False
    if type(data["recommended_team_size"]) is not int:
        return False
    if isinstance(data["required_equipment"], str):
        return False
    if isinstance(data["description"], str):
        return False
    if isinstance(data["picture_url"], str):
        return False
    if isinstance(data["additional_marks"], str):
        return False
    return True



def _is_data_format_valid_or_throw(data: dict, allowed_fields: list[str], is_id_included: bool) -> bool:
    if not isinstance(data, dict) or not data:
        raise ApiError(400, "invalid_json", "Poslati zahtev je pogresnog formata")
    for field in data:
        if field not in allowed_fields:
            raise ApiError(422, "unknown_fields", "Nedozvoljena polja se nalaze u zahtevu")
    if _is_data_format_valid(data, is_id_included):
        raise ApiError(400, "invalid_json", "Polja su neodgovarajuceg formata")

    conditions: list[bool] = [
       _is_coordinates_in_range(float(data["highest_point_latitude"]), float(data["highest_point_longitude"])),
       _is_altitude_in_range(float(data["altitude"])),
    ]
    if False in conditions:
        raise ApiError(400, "invalid_json", "Neka polja su van opsega ili nisu dobro uneti")
        
    return True



def validate_creation_data_or_throw(user: User, data: dict):
    if user.role != Role.AUTHOR.value:
        raise ApiError(401, "unauthorized", "Nemate dozvolu da napravite novu planinarsku rutu") 
    _ = _is_data_format_valid_or_throw(data, ALLOWED_FIELDS_FOR_SUBMIT, False)



def validate_update_data_or_throw(user: User, data: dict):
    if user.role != Role.AUTHOR.value:
        raise ApiError(401, "unauthorized", "Nemate dozvolu da izmenite ovu planinarsku rutu") 
    _ = _is_data_format_valid_or_throw(data, ALLOWED_FIELDS_FOR_UPDATE, True)
    if int(data["user_id"]) != user.id:
        raise ApiError(401, "unauthorized", "Niste autor ove planinske rute") 



# For ratings

def _is_rating_in_range(stars: int):
    return 1 <= stars <= 5



def _is_rating_data_format_valid(data: dict, is_id_included: bool) -> bool:
    # Assume fields are already there
    if is_id_included and type(data["id"]) is not int:
        return False
    if type(data["user_id"]) is not int:
        return False
    if isinstance(data["hiking_id"], str):
        return False
    if isinstance(data["stars"], str):
        return False
    return True



def _is_rating_data_format_valid_or_throw(data: dict, allowed_fields: list[str], is_id_included: bool) -> bool:
    if not isinstance(data, dict) or not data:
        raise ApiError(400, "invalid_json", "Poslati zahtev je pogresnog formata")
    for field in data:
        if field not in allowed_fields:
            raise ApiError(422, "unknown_fields", "Nedozvoljena polja se nalaze u zahtevu")
    if _is_data_format_valid(data, is_id_included):
        raise ApiError(400, "invalid_json", "Polja su neodgovarajuceg formata")

    conditions: list[bool] = [
        _is_rating_in_range(int(data["stars"]))
    ]
    if False in conditions:
        raise ApiError(400, "invalid_json", "Neka polja su van opsega ili nisu dobro uneti")
        
    return True



def validate_rating_creation_data_or_throw(user: User, data: dict):
    if user.role != Role.HIKER.value:
        raise ApiError(401, "unauthorized", "Nemate dozvolu da napravite novu planinarsku rutu") 
    _ = _is_rating_data_format_valid_or_throw(data, ALLOWED_FIELDS_FOR_RATING_SUBMIT, False)



def validate_rating_update_data_or_throw(user: User, data: dict):
    if user.role != Role.HIKER.value:
        raise ApiError(401, "unauthorized", "Nemate dozvolu da izmenite ovu planinarsku rutu") 
    _ = _is_data_format_valid_or_throw(data, ALLOWED_FIELDS_FOR_RATING_UPDATE, True)
    if int(data["user_id"]) != user.id:
        raise ApiError(401, "unauthorized", "Niste autor ove planinske rute") 
