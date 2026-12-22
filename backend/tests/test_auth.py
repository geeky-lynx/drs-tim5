import time

import jwt
import pytest
from sqlalchemy import select

from backend.auth.decorators import role_required
from backend.errors import ApiError
from backend.extensions import db, redis_client
from backend.models import Role, User


def login(client, email="ana@example.com", password="planina123"):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def registered(client, user_data):
    assert client.post("/api/auth/register", json=user_data).status_code == 201


@pytest.fixture
def token(client, registered):
    return login(client).json["token"]


def test_register_hashes_password_and_assigns_hiker_role(app, client, user_data):
    response = client.post("/api/auth/register", json=user_data | {"role": "administrator"})
    assert response.status_code == 201
    assert response.json["user"]["role"] == "planinar"
    assert "password" not in response.text
    with app.app_context():
        user = db.session.scalar(select(User))
        assert user.password_hash != user_data["password"]
        assert user.check_password(user_data["password"])


def test_register_rejects_duplicate_email_in_other_case(client, registered, user_data):
    response = client.post("/api/auth/register", json=user_data | {"email": "ANA@Example.com"})
    assert response.status_code == 409


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("first_name", "   "),
        ("last_name", "x" * 51),
        ("street", "a\x00b"),
        ("email", "nije-email"),
        ("password", "kratka"),
        ("birth_date", "14.05.2002."),
        ("birth_date", "2999-01-01"),
        ("gender", "nepoznato"),
        ("gender", []),
        ("country", None),
    ],
)
def test_register_validates_fields(client, user_data, field, value):
    response = client.post("/api/auth/register", json=user_data | {field: value})
    assert response.status_code == 422
    assert list(response.json["error"]["fields"]) == [field]


@pytest.mark.parametrize("body", ["nije json", "[]", ""])
def test_register_rejects_bad_body(client, body):
    response = client.post("/api/auth/register", data=body, content_type="application/json")
    assert response.status_code == 400


def test_login_returns_working_token(client, token):
    response = client.get("/api/auth/me", headers=bearer(token))
    assert response.status_code == 200
    assert response.json["user"]["email"] == "ana@example.com"


def test_wrong_email_and_wrong_password_look_the_same(client, registered):
    wrong_password = login(client, password="pogresna1")
    wrong_email = login(client, email="niko@example.com")
    assert wrong_password.status_code == wrong_email.status_code == 401
    assert wrong_password.json == wrong_email.json


@pytest.mark.parametrize("email", ["ana@example.com", "niko@example.com"])
def test_third_failure_blocks_login(app, client, registered, email):
    responses = [login(client, email, "pogresna1") for _ in range(3)]
    assert [response.status_code for response in responses] == [401, 401, 401]
    assert "zaključan" not in responses[1].json["error"]["message"]
    assert "zaključan na 15 min" in responses[2].json["error"]["message"]

    response = login(client, email)
    assert response.status_code == 429
    assert 0 < int(response.headers["Retry-After"]) <= 900
    with app.app_context():
        assert 0 < redis_client.client.ttl(f"login:block:{email}") <= 900


def test_block_expires(app, client, registered):
    for _ in range(3):
        login(client, password="pogresna1")
    with app.app_context():
        redis_client.client.pexpire("login:block:ana@example.com", 50)
    time.sleep(0.2)
    assert login(client).status_code == 200


def test_success_resets_failure_count(client, registered):
    for _ in range(2):
        login(client, password="pogresna1")
    assert login(client).status_code == 200
    assert login(client, password="pogresna1").status_code == 401


def test_logout_revokes_only_that_token(app, client, token):
    other = login(client).json["token"]
    assert client.post("/api/auth/logout", headers=bearer(token)).status_code == 204

    response = client.get("/api/auth/me", headers=bearer(token))
    assert response.status_code == 401
    assert response.json["error"]["code"] == "token_revoked"
    assert client.get("/api/auth/me", headers=bearer(other)).status_code == 200

    with app.app_context():
        keys = redis_client.client.keys("jwt:blacklist:*")
        assert len(keys) == 1
        assert 0 < redis_client.client.ttl(keys[0]) <= 3601


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Basic abc"}, bearer("nije.pravi.token")])
def test_protected_route_requires_valid_token(client, headers):
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_expired_and_forged_tokens_are_rejected(app, client, token):
    payload = jwt.decode(token, options={"verify_signature": False})
    secret = app.config["JWT_SECRET"]
    expired = jwt.encode(payload | {"exp": int(time.time()) - 1}, secret, algorithm="HS256")
    forged = jwt.encode(payload, "x" * 64, algorithm="HS256")

    response = client.get("/api/auth/me", headers=bearer(expired))
    assert response.json["error"]["code"] == "token_expired"
    response = client.get("/api/auth/me", headers=bearer(forged))
    assert response.json["error"]["code"] == "invalid_token"


def test_token_of_deleted_user_is_rejected(app, client, token):
    with app.app_context():
        db.session.delete(db.session.scalar(select(User)))
        db.session.commit()
    assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401


def test_role_change_applies_to_existing_token(app, client, token):
    @role_required(Role.AUTHOR)
    def view():
        return "ok"

    def status():
        with app.test_request_context(headers=bearer(token)):
            return app.make_response(view()).status_code

    with pytest.raises(ApiError) as denied:
        status()
    assert denied.value.status == 403

    with app.app_context():
        db.session.scalar(select(User)).role = Role.AUTHOR.value
        db.session.commit()
    assert status() == 200
