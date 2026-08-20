import pytest
from datetime import datetime, timedelta, timezone
from app import create_app
from app.extensions import db as _db


@pytest.fixture
def app():
    application = create_app("testing")
    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    return _db


def _register(client, email, password, role, name, specialty=None):
    payload = {"email": email, "password": password, "role": role, "name": name}
    if specialty:
        payload["specialty"] = specialty
    return client.post("/api/v1/auth/register", json=payload)


def _login(client, email, password):
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return resp.get_json()["access_token"]


@pytest.fixture
def doctor_token(client):
    _register(client, "doc@example.com", "password123", "doctor", "Dr Ndiaye", specialty="Cardiologie")
    return _login(client, "doc@example.com", "password123")


@pytest.fixture
def patient_token(client):
    _register(client, "patient@example.com", "password123", "patient", "Amadou Diallo")
    return _login(client, "patient@example.com", "password123")


@pytest.fixture
def auth_headers():
    def _make(token):
        return {"Authorization": f"Bearer {token}"}

    return _make


@pytest.fixture
def future_slot(client, doctor_token, auth_headers):
    start = datetime.now(timezone.utc) + timedelta(days=3)
    end = start + timedelta(minutes=30)
    resp = client.post(
        "/api/v1/slots",
        json={"start_time": start.isoformat(), "end_time": end.isoformat()},
        headers=auth_headers(doctor_token),
    )
    return resp.get_json()
