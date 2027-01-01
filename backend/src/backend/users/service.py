from sqlalchemy.exc import IntegrityError

from backend.errors import ApiError
from backend.extensions import db
from backend.models import User, AuthorRequest, Role
from backend.users.validation import validate_profile_update
from backend.realtime import notify_admins, notify_user

from backend.email_service import send_email_in_process

from sqlalchemy import select, func
from backend.models import HikingRoute, HikingRating

def update_profile(user, data):
    #checking sent data before writing them into the database
    changes = validate_profile_update(data)

    #if the user is changing their email, checking if it's already in use
    if "email" in changes:
        existing = User.query.filter_by(email=changes["email"]).first()

        if existing and existing.id != user.id:
            raise ApiError(409, "email_taken", "Email adresa vec u upotrebi!")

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
        user.country = changes["country"]

    if "street" in changes:
        user.street = changes["street"]

    if "street_number" in changes:
        user.street_number = changes["street_number"]

    try:
        #saving changes in the database
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ApiError(409, "data_conflict", "Promene nisu sačuvane.")

    return user

def submit_author_request(user):
    if user.role != Role.HIKER.value:
        raise ApiError(403, "forbidden", "Nedozvoljena radnja!")

    author_request = AuthorRequest.query.filter_by(user_id = user.id).first()
    if author_request and author_request.status == "pending":
        raise ApiError(409, "request_pending", "Zahtev čeka na odobrenje!")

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
        raise ApiError(409, "request_conflict", "Zahtev nije sačuvan.")

    #live event so admins see the new request without refreshing (WebSocket)
    notify_admins("author_request_created", {"id": author_request.id, "user_id": user.id, "first_name": user.first_name, "last_name": user.last_name, "email": user.email, "status": author_request.status, "rejection_reason": None,})

    return author_request

def get_author_requests():
    requests = AuthorRequest.query.all()
    result = []

    for author_request in requests:
        user = User.query.filter_by(id = author_request.user_id).first()

        if user is None:
            continue

        result.append({"id": author_request.id, "user_id": author_request.user_id, "first_name": user.first_name, "last_name": user.last_name, "email": user.email, "status": author_request.status, "rejection_reason": author_request.rejection_reason,})
    
    return result

def review_author_request(request_id, data):
    if not isinstance(data, dict):
        raise ApiError(400, "invalid_json", "Pošalji podatke.")

    decision = data.get("decision")

    if decision not in["approve", "reject"]:
        raise ApiError(422, "invalid_decision", "Neispravna odluka.")

    author_request = AuthorRequest.query.filter_by(id = request_id).first()

    if author_request is None:
        raise ApiError(404, "request_not_found", "Zahtev ne postoji")

    if author_request.status != "pending":
        raise ApiError(409, "already_reviewed", "Zahtev je vec obrađen!")

    user = User.query.filter_by(id = author_request.user_id).first()

    if user is None:
        raise ApiError(404, "user_not_found", "Korisnik ne postoji!")

    if decision == "approve":
        user.role = Role.AUTHOR.value
        author_request.status = "approved"
        author_request.rejection_reason = None

    if decision == "reject":
        reason = data.get("reason")

        if not isinstance(reason, str) or not reason.strip():
            raise ApiError(422, "missing_reason", "Razlog je obavezan.")

        if len(reason.strip()) > 500:
            raise ApiError(422, "invalid_reason", "Razlog može imati do 500 karaktera.")

        author_request.status = "rejected"
        author_request.rejection_reason = reason.strip()

    db.session.commit()

    # live notification for the user who sent the request (WebSocket)
    # and sending an email (SMTP)
    message = ""
    subject = ""
    text    = ""
    if author_request.status == "approved":
        message = "Vaš zahtev za ulogu autora je odobren."
        subject = "Zahtev za ulogu autora"
        text = "Tvoj zahtev je odobren. Sada si autor"
    else:
        message = f"Vaš zahtev za ulogu autora je odbijen. Razlog: {author_request.rejection_reason}"
        subject = "Zahtev za ulogu autora"
        text = f"Tvoj zahtev je odbijen. Razlog: {author_request.rejection_reason}"
        
    notify_user(user.id, "author_request_reviewed", message, {"id": author_request.id, "status": author_request.status, "role": user.role, "rejection_reason": author_request.rejection_reason,})
    notify_admins("author_request_reviewed", {"id": author_request.id, "status": author_request.status})
    send_email_in_process(user.email, subject, text)
    
    return author_request

def delete_user(user_id, admin_id):
    if user_id == admin_id:
        raise ApiError(403, "forbidden", "Ne možeš obrisati svoj nalog.")

    user = User.query.filter_by(id = user_id).first()

    if user is None:
        raise ApiError(404, "user_not_found", "Korisnik ne postoji!")

    author_request = AuthorRequest.query.filter_by(user_id = user_id).first()

    try:
        if author_request is not None:
            db.session.delete(author_request)
            db.session.flush()

        db.session.delete(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ApiError(409, "user_in_use", "Korisnik ima povezane podatke.")

    notify_user(
        user_id,
        "account_deleted",
        "Tvoj nalog je obrisan.",
    )


def get_all_users():
    users = User.query.all()
    result = []

    for user in users:
        result.append({"id": user.id, "first_name": user.first_name, "last_name": user.last_name, "email": user.email, "role": user.role,})

    return result

def get_author_profile(user_id):
    author = db.session.get(User, user_id)

    if author is None or author.role != Role.AUTHOR.value:
        raise ApiError(404, "author_not_found", "Autor ne postoji.")

    trails = db.session.scalars(select(HikingRoute).where(HikingRoute.author_id == user_id)).all()

    average_rating = db.session.scalar(select(func.avg(HikingRating.stars)).join(HikingRoute, HikingRating.hiking_id == HikingRoute.id).where(HikingRoute.author_id == user_id))

    return{
        "id": author.id,
        "fist_name": author.first_name,
        "last_name": author.last_name,
        "country": author.country,
        "created_at": author.created_at.isoformat(),
        "trail_count": len(trails),
        "average_rating": (round(float(average_rating), 2) if average_rating is not None else None),
        "trails": [trail.to_dto() for trail in trails],
    }

def get_admin_stats():
    hikers_count = db.session.scalar(
        select(func.count(User.id))
        .where(User.role == Role.HIKER.value)
    )

    authors_count = db.session.scalar(
        select(func.count(User.id))
        .where(User.role == Role.AUTHOR.value)
    )

    trail_count = db.session.scalar(
        select(func.count(HikingRoute.id))
    )

    return {
        "hikers_count": hikers_count,
        "authors_count": authors_count,
        "total_users": hikers_count + authors_count,
        "trail_count": trail_count,
    }