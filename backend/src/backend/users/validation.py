from datetime import date
from email_validator import validate_email, EmailNotValidError
from backend.errors import ApiError
from backend.models import Gender

#fields the user can change; maximum number of chars for now
TEXT_FIELDS = {"first_name": 50, "last_name": 50, "country": 60, "street":100, "street_number": 10}
ALLOWED_FIELDS = ["first_name", "last_name", "country", "street", "street_number", "email", "birth_date", "gender"]

def validate_profile_update(data):
    if not isinstance(data, dict) or not data:
        raise ApiError(400, "invalid_json", "Posaljite podatke za izmenu.")

    #preventing the user to change fields they shouldn't
    for field in data:
        if field not in ALLOWED_FIELDS:
            raise ApiError(422, "unknown_fields", "Izmena ovog polja nije dozvoljena!")

    clean = {}

    for field, limit in TEXT_FIELDS.items():
        if field in data:
            value = data[field]
            if(not isinstance(value, str) or not value.strip() or len(value.strip()) > limit or not value.strip().isprintable()):
                raise ApiError(422, "validation_error", f"Neispravna vrednost za polje {field}")

            clean[field] = value.strip()

    if "email" in data:
        if not isinstance(data["email"], str):
            raise ApiError(422, "validation_error", "Neispravna email adresa!")

        try:
            result = validate_email(data["email"].strip(), check_deliverability=False,) 
            clean["email"] = result.normalized.lower() 
        except EmailNotValidError: 
            raise ApiError(422, "validation_error", "Neispravna email adresa!")

    if "birth_date" in data:
        try:
            birth_date = date.fromisoformat(data["birth_date"])
            if not date(1900, 1, 1) <= birth_date < date.today():
                raise ValueError

            clean["birth_date"] = birth_date 
        except(ValueError, TypeError):
            raise ApiError(422, "validation_error", "Neispravan datum rodjenja!")

    if "gender" in data:
        if data["gender"] not in [gender.value for gender in Gender]:
            raise ApiError(422, "validation_error", "Neispravna vrednost za pol!")
        clean["gender"] = data["gender"]

    return clean

    

            