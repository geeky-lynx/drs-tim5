from datetime import date, datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash

from backend.extensions import db

from sqlalchemy import CheckConstraint, DateTime, String, LargeBinary, func


class Role(StrEnum):
    HIKER = "planinar"
    AUTHOR = "autor"
    ADMIN = "administrator"


class Gender(StrEnum):
    MALE = "muski"
    FEMALE = "zenski"
    OTHER = "drugo"


def _one_of(column: str, values: type[StrEnum]) -> str:
    return f"{column} IN ({', '.join(repr(item.value) for item in values)})"


class User(db.Model):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(_one_of("role", Role), name="ck_users_role"),
        CheckConstraint(_one_of("gender", Gender), name="ck_users_gender"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    birth_date: Mapped[date]
    gender: Mapped[str] = mapped_column(String(20))
    country: Mapped[str] = mapped_column(String(60))
    street: Mapped[str] = mapped_column(String(100))
    street_number: Mapped[str] = mapped_column(String(10))
    role: Mapped[str] = mapped_column(String(20), default=Role.HIKER.value)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "birth_date": self.birth_date.isoformat(),
            "gender": self.gender,
            "country": self.country,
            "street": self.street,
            "street_number": self.street_number,
            "role": self.role,
            "created_at": self.created_at.isoformat(),
        }

    #the profile picture isn't stored in the database as bytes
    avatar: Mapped[bytes | None] = mapped_column(LargeBinary, nullable = True)

    #we also store the image type so the browser knows how to display it
    avatar_mime: Mapped[str | None] = mapped_column(String(30), nullable = True)
