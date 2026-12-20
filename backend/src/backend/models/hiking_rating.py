from enum import StrEnum
from sqlalchemy import CheckConstraint
from backend.extensions import db



def _in_range(column: str) -> str:
    return f"{column} BETWEEN 1 AND 5"



class HikingRating(db.Model):
    __tablename__ = "hiking_ratings"
    __table_args__ = (
        CheckConstraint(_in_range("stars"), name="ck_hiking_ratings_stars"),
    )

    id =        db.Column(db.Integer, primary_key = True)
    user_id =   db.Column(db.Integer, db.ForeignKey("users.id"), nullable = False)
    hiking_id = db.Column(db.Integer, db.ForeignKey("hiking_routes.id"), nullable = False)
    stars =     db.Column(db.Integer, nullable = False)
    
    def to_dto(self) -> dict:
        return {
            "id":        self.id,
            "user_id":   self.user_id,
            "hiking_id": self.hiking_id,
            "stars":     self.stars,
        }
