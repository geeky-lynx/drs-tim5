from backend.extensions import db

class AuthorRequest(db.Model):
    __tablename__ = "author_requests"

    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable = False, unique = True)

    status = db.Column(db.String(20), default="pending", nullable = False)

    rejection_reason = db.Column(db.String(500), nullable = True)

    created_at = db.Column(db.DateTime(timezone = True), server_default = db.func.now())