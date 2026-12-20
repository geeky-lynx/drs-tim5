from enum import StrEnum
from sqlalchemy import CheckConstraint
from backend.extensions import db

class HikingDifficulty(StrEnum):
    EASY = "laka"
    INTERMEDIATE = "srednja"
    DEMANDING = "zahtevna"

# borrowed from ./user.py
def _one_of(column: str, values: type[StrEnum]) -> str:
    return f"{column} IN ({', '.join(repr(item.value) for item in values)})"

class HikingRoute(db.Model):
    __tablename__ = "hiking_routes"
    __table_args__ = (
        CheckConstraint(_one_of("difficulty", HikingDifficulty), name="ck_hiking_routes_difficulty"),
    )

    id =                      db.Column(db.Integer, primary_key = True)
    author_id =               db.Column(db.Integer, db.ForeignKey("users.id"), nullable = False)
    mountain =                db.Column(db.String(50),  nullable = False)
    track_kind =              db.Column(db.String(50),  nullable = False)
    length =                  db.Column(db.Float,       nullable = False)
    altitude =                db.Column(db.Float,       nullable = False) # nadmorska visina
    highest_point_latitude =  db.Column(db.Float,       nullable = False) # geografska visina
    highest_point_longitude = db.Column(db.Float,       nullable = False) # geografska sirina
    recommended_season =      db.Column(db.String(50),  nullable = False)
    recommended_daytime =     db.Column(db.String(20),  nullable = False)
    estimated_duration =      db.Column(db.Integer,     nullable = False)
    difficulty =              db.Column(db.String(20),  nullable = False)
    recommended_team_size =   db.Column(db.String(20),  nullable = False)
    required_equipment =      db.Column(db.String(100), nullable = False)
    description =             db.Column(db.String(100), nullable = False)
    picture_url =             db.Column(db.String(100), nullable = False)
    additional_marks =        db.Column(db.String(100), nullable = False)
    
    def to_dto(self) -> dict:
        return {
            "id":                      self.id,
            "author_id":               self.author_id,
            "kind":                    self.mountain,
            "length":                  self.length,
            "altitude":                self.altitude,
            "highest_point_latitude":  self.highest_point_latitude,
            "highest_point_longitude": self.highest_point_longitude,
            "recommended_season":      self.recommended_season,
            "recommended_daytime":     self.recommended_daytime,
            "estimated_duration":      self.estimated_duration,
            "difficulty":              self.difficulty,
            "recommended_team_size":   self.recommended_team_size,
            "required_equipment":      self.required_equipment,
            "description":             self.description,
            "picture_url":             self.picture_url,
            "additional_marks":        self.additional_marks,
        }
