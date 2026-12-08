import pytest
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY

from podcast_agent.api.errors import FAILED_REQUESTS
from podcast_agent.api.main import app
from podcast_agent.common.db.repositories import BriefingRepository


@pytest.fixture
def failures():
    """failures("GET", "/briefings", 500) -> how many of those were counted."""
    FAILED_REQUESTS.clear()  # it lives as long as the process: forget the other tests' failures

    def count(method: str, path: str, status: int) -> float:
        labels = {"method": method, "path": path, "status": str(status)}
        return REGISTRY.get_sample_value("podcast_failed_requests_total", labels) or 0

    return count


def test_crash_is_a_friendly_500_and_counted(new_user, failures, monkeypatch):
    def crash(self, user_id):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(BriefingRepository, "list_for_user", crash)
    user = new_user("a@example.com")
    # By default TestClient raises the app's exceptions instead of answering 500
    client = TestClient(app, raise_server_exceptions=False, cookies=user.cookies)
    response = client.get("/briefings")
    assert response.status_code == 500
    assert response.json() == {"detail": "Something went wrong on our side. Please try again."}
    assert failures("GET", "/briefings", 500) == 1


def test_rejected_input_is_counted_and_logged_without_the_value(db, failures, caplog):
    body = {"email": "a@example.com", "password": "hunter2"}  # too short
    assert TestClient(app).post("/auth/signup", json=body).status_code == 422
    assert failures("POST", "/auth/signup", 422) == 1
    assert "password" in caplog.text
    assert "hunter2" not in caplog.text


def test_wrong_password_is_counted(db, failures):
    body = {"email": "nobody@example.com", "password": "password123"}
    assert TestClient(app).post("/auth/login", json=body).status_code == 401
    assert failures("POST", "/auth/login", 401) == 1


def test_not_signed_in_is_not_counted(db, failures):
    assert TestClient(app).get("/auth/me").status_code == 401
    assert failures("GET", "/auth/me", 401) == 0


def test_path_is_the_route_not_the_url(new_user, failures):
    assert new_user("a@example.com").get("/briefings/12345").status_code == 404
    assert failures("GET", "/briefings/{briefing_id}", 404) == 1
