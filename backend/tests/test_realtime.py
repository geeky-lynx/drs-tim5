import pytest
from sqlalchemy import select

from backend.extensions import db
from backend.models import Role, User
from backend.realtime import _origin_checker, get_socketio

socketio = get_socketio()

ADMIN_DATA = {
    "first_name": "Marko",
    "last_name": "Marković",
    "email": "admin@example.com",
    "password": "admin12345",
    "birth_date": "1990-01-01",
    "gender": "muski",
    "country": "Srbija",
    "street": "Druga",
    "street_number": "1",
}


def register_and_login(client, data, role=None, app=None):
    assert client.post("/api/auth/register", json=data).status_code == 201
    if role is not None:
        with app.app_context():
            user = db.session.scalar(select(User).where(User.email == data["email"]))
            user.role = role.value
            db.session.commit()
    response = client.post(
        "/api/auth/login", json={"email": data["email"], "password": data["password"]}
    )
    return response.json["token"]


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def events(socket_client, name):
    return [item["args"][0] for item in socket_client.get_received() if item["name"] == name]


@pytest.fixture
def hiker_token(app, client, user_data):
    return register_and_login(client, user_data)


@pytest.fixture
def admin_token(app, client):
    return register_and_login(client, ADMIN_DATA, Role.ADMIN, app)


def test_health_reports_database_and_redis(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok", "database": "ok", "redis": "ok"}


def test_cors_allows_only_configured_origin(client):
    allowed = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    other = client.get("/api/health", headers={"Origin": "http://evil.example"})
    assert allowed.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"
    assert "Access-Control-Allow-Origin" not in other.headers


@pytest.mark.parametrize("auth", [None, {}, {"token": "nije-token"}])
def test_socket_rejects_missing_or_bad_token(app, client, auth):
    socket_client = socketio.test_client(app, flask_test_client=client, auth=auth)
    assert not socket_client.is_connected()


def test_socket_rejects_revoked_token(app, client, hiker_token):
    assert client.post("/api/auth/logout", headers=bearer(hiker_token)).status_code == 204
    socket_client = socketio.test_client(
        app, flask_test_client=client, auth={"token": hiker_token}
    )
    assert not socket_client.is_connected()


def test_socket_accepts_valid_token(app, client, hiker_token):
    socket_client = socketio.test_client(
        app, flask_test_client=client, auth={"token": hiker_token}
    )
    assert socket_client.is_connected()


def test_logout_disconnects_socket_of_that_token(app, client, hiker_token):
    socket_client = socketio.test_client(
        app, flask_test_client=client, auth={"token": hiker_token}
    )
    assert socket_client.is_connected()

    assert client.post("/api/auth/logout", headers=bearer(hiker_token)).status_code == 204
    assert not socket_client.is_connected()


def test_user_is_notified_when_request_is_approved(app, client, hiker_token, admin_token):
    request_id = client.post(
        "/api/users/me/author-request", headers=bearer(hiker_token)
    ).json["id"]
    hiker_socket = socketio.test_client(
        app, flask_test_client=client, auth={"token": hiker_token}
    )
    hiker_socket.get_received()

    response = client.patch(
        f"/api/admin/author-requests/{request_id}",
        json={"decision": "approve"},
        headers=bearer(admin_token),
    )
    assert response.status_code == 200

    notification = events(hiker_socket, "notification")[0]
    assert notification["type"] == "author_request_reviewed"
    assert notification["data"]["status"] == "approved"
    assert notification["data"]["role"] == "autor"


def test_admin_sees_new_author_request_live(app, client, hiker_token, admin_token):
    admin_socket = socketio.test_client(
        app, flask_test_client=client, auth={"token": admin_token}
    )
    hiker_socket = socketio.test_client(
        app, flask_test_client=client, auth={"token": hiker_token}
    )
    admin_socket.get_received()
    hiker_socket.get_received()

    response = client.post("/api/users/me/author-request", headers=bearer(hiker_token))
    assert response.status_code == 200

    received = events(admin_socket, "admin_event")
    assert received[0]["type"] == "author_request_created"
    assert received[0]["data"]["email"] == "ana@example.com"
    # Obični korisnici ne dobijaju administratorske događaje
    assert events(hiker_socket, "admin_event") == []


def test_user_is_notified_when_request_is_rejected(app, client, hiker_token, admin_token):
    request_id = client.post(
        "/api/users/me/author-request", headers=bearer(hiker_token)
    ).json["id"]
    hiker_socket = socketio.test_client(
        app, flask_test_client=client, auth={"token": hiker_token}
    )
    hiker_socket.get_received()

    response = client.patch(
        f"/api/admin/author-requests/{request_id}",
        json={"decision": "reject", "reason": "Premalo iskustva."},
        headers=bearer(admin_token),
    )
    assert response.status_code == 200

    notification = events(hiker_socket, "notification")[0]
    assert notification["type"] == "author_request_reviewed"
    assert notification["data"]["status"] == "rejected"
    assert "Premalo iskustva." in notification["message"]



# Test klijent Flask-SocketIO preskače proveru adrese, pa proveravamo samu funkciju
@pytest.mark.parametrize(
    ("origin", "environ", "allowed"),
    [
        ("http://localhost:5173", {"HTTP_HOST": "localhost:5000"}, True),
        # aplikacija otvorena sa drugog računara preko nginx-a (ista adresa)
        ("http://192.168.1.10:8080", {"HTTP_HOST": "192.168.1.10:8080"}, True),
        ("http://192.168.1.10:8080", {"HTTP_HOST": "backend:5000",
                                      "HTTP_X_FORWARDED_HOST": "192.168.1.10:8080"}, True),
        ("http://evil.example", {"HTTP_HOST": "192.168.1.10:8080"}, False),
        ("http://evil.example", {}, False),
        (None, {"HTTP_HOST": "localhost:5000"}, False),
    ],
)
def test_socket_origin_check(origin, environ, allowed):
    check = _origin_checker(["http://localhost:5173"])
    assert check(origin, environ) is allowed
