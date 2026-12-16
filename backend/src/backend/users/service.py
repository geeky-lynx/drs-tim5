from sqlalchemy.exc import IntegrityError

from backend.errors import ApiError
from backend.extensions import db
from backend.models import User, AuthorRequest, Role
from backend.users.validation import validate_profile_update

def update_profile(user, data):
    #checking sent data before writing them into the database
    changes = validate_profile_update(data)

    #if the user is changing their email, checking if it's already in use
    if "email" in changes:
        existing = User.query.filter_by(email=changes["email"]).first()

        if existing and existing.id != user.id:
            raise ApiError(409, "email_taken", "Email address already taken!")

    #going through fields that need changing
    if "first_name" in changes:
        user.first_name = changes["first_name"]

    if "last_name" in changes:
        user.last_name = changes["last_name"]

    if "email" in changes:
        user.email = changes["email"]

    if "birth_date" in changes:
        user.birth_date = changes["birth_date"]

    if "gender" in changes:
        user.gender = changes["gender"]

    if "country" in changes:
        user.country = changes["gender"]

    if "street" in changes:
        user.street = changes["street"]

    if "street_number" in changes:
        user.street_number = changes["street_number"]

    try:
        #saving changes in the database
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ApiError(409, "data_conflict", "Changes could not be saved.")

def submit_author_request(user):
    if user.role != Role.HIKER.value:
        raise ApiError(403, "forbidden", "Unauthorized action!")

    author_request = AuthorRequest.query.filter_by(user_id = user.id).first()
    if author_request and author_request.status == "pending":
        raise ApiError(409, "request_pending", "Request is waiting on approval!")

    if author_request is None:
        author_request = AuthorRequest(user_id = user.id)
        db.session.add(author_request)
    else:
        author_request.status = "pending"
        author_request.rejection_reason = None

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ApiError(409, "request_conflict", "Request not saved.")

    #returning the changed user 
    return user