from fastapi.testclient import TestClient

from podcast_agent.api.constants import MAX_SIGNUPS_PER_DAY
from podcast_agent.api.main import app
from tests.api.conftest import PASSWORD


def test_signup_signs_in(new_user):
    client = new_user("a@example.com")
    assert client.get("/auth/me").json()["email"] == "a@example.com"


def test_signed_out_is_401(db):
    assert TestClient(app).get("/briefings").status_code == 401


def test_duplicate_email_is_409(new_user):
    new_user("a@example.com")
    response = TestClient(app).post(
        "/auth/signup", json={"email": "A@example.com", "password": PASSWORD}
    )
    assert response.status_code == 409


def test_login_and_wrong_password(new_user):
    new_user("a@example.com")
    client = TestClient(app)
    wrong = client.post("/auth/login", json={"email": "a@example.com", "password": "wrong-pass"})
    assert wrong.status_code == 401
    right = client.post("/auth/login", json={"email": "a@example.com", "password": PASSWORD})
    assert right.status_code == 200
    assert client.get("/auth/me").status_code == 200


def test_logout_signs_out(new_user):
    client = new_user("a@example.com")
    client.post("/auth/logout")
    assert client.get("/auth/me").status_code == 401


def test_signups_capped_per_day(new_user):
    for i in range(MAX_SIGNUPS_PER_DAY):
        new_user(f"user{i}@example.com")
    response = TestClient(app).post(
        "/auth/signup", json={"email": "one-more@example.com", "password": PASSWORD}
    )
    assert response.status_code == 429
