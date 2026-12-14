from datetime import date

from email_validator import EmailNotValidError, validate_email

from backend.errors import ApiError
from backend.models import Gender

TEXT_FIELDS = {
    "first_name": 50,
    "last_name": 50,
    "country": 60,
    "street": 100,
    "street_number": 10,
}
PASSWORD_MIN = 8
PASSWORD_MAX = 128
REQUIRED = "Polje je obavezno."


def _require_object(data: object) -> dict:
    if not isinstance(data, dict):
        raise ApiError(400, "invalid_json", "Telo zahteva mora biti JSON objekat.")
    return data


def _raise_if_any(errors: dict[str, str]) -> None:
    if errors:
        raise ApiError(422, "validation_error", "Podaci nisu ispravni.", errors)


def _text(data: dict, field: str, limit: int, errors: dict[str, str]) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        errors[field] = REQUIRED
        return ""
    value = value.strip()
    if len(value) > limit:
        errors[field] = f"Najviše {limit} karaktera."
    elif not value.isprintable():
        errors[field] = "Polje sadrži nedozvoljene karaktere."
    return value


def _email(data: dict, errors: dict[str, str]) -> str:
    value = data.get("email")
    if not isinstance(value, str) or not value.strip():
        errors["email"] = REQUIRED
        return ""
    try:
        result = validate_email(value.strip(), check_deliverability=False)
    except EmailNotValidError:
        errors["email"] = "Email adresa nije ispravna."
        return ""
    return result.normalized.lower()


def _birth_date(data: dict, errors: dict[str, str]) -> date | None:
    value = data.get("birth_date")
    if not isinstance(value, str) or not value:
        errors["birth_date"] = REQUIRED
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        errors["birth_date"] = "Datum mora biti u formatu GGGG-MM-DD."
        return None
    if not date(1900, 1, 1) <= parsed < date.today():
        errors["birth_date"] = "Datum rođenja nije ispravan."
    return parsed


def validate_registration(payload: object) -> dict:
    data = _require_object(payload)
    errors: dict[str, str] = {}

    clean = {
        field: _text(data, field, limit, errors) for field, limit in TEXT_FIELDS.items()
    }
    clean["email"] = _email(data, errors)
    clean["birth_date"] = _birth_date(data, errors)

    gender = data.get("gender")
    if gender not in [item.value for item in Gender]:
        errors["gender"] = "Izaberite jednu od ponuđenih vrednosti."
    clean["gender"] = gender

    password = data.get("password")
    if not isinstance(password, str) or not password:
        errors["password"] = REQUIRED
    elif not PASSWORD_MIN <= len(password) <= PASSWORD_MAX:
        errors["password"] = f"Lozinka mora imati od {PASSWORD_MIN} do {PASSWORD_MAX} karaktera."
    clean["password"] = password

    _raise_if_any(errors)
    return clean


def validate_login(payload: object) -> tuple[str, str]:
    data = _require_object(payload)
    errors: dict[str, str] = {}
    email = _email(data, errors)
    password = data.get("password")
    if not isinstance(password, str) or not password:
        errors["password"] = REQUIRED
    elif len(password) > PASSWORD_MAX:
        errors["password"] = f"Najviše {PASSWORD_MAX} karaktera."
    _raise_if_any(errors)
    return email, password
