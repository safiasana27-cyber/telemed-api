def test_register_patient_success(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "new@example.com",
            "password": "password123",
            "role": "patient",
            "name": "Fatou Sow",
        },
    )
    assert resp.status_code == 201
    assert resp.get_json()["role"] == "patient"


def test_register_doctor_requires_specialty(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "doc2@example.com", "password": "password123", "role": "doctor", "name": "Dr X"},
    )
    assert resp.status_code == 422


def test_register_duplicate_email_conflict(client):
    payload = {
        "email": "dup@example.com",
        "password": "password123",
        "role": "patient",
        "name": "Dup User",
    }
    client.post("/api/v1/auth/register", json=payload)
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


def test_login_success(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "password": "password123", "role": "patient", "name": "L"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "login@example.com", "password": "password123"}
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert "access_token" in body and "refresh_token" in body


def test_login_wrong_password_returns_401(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "wrong@example.com", "password": "password123", "role": "patient", "name": "W"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "wrong@example.com", "password": "badpassword"}
    )
    assert resp.status_code == 401


def test_me_requires_token(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_returns_profile(client, patient_token, auth_headers):
    resp = client.get("/api/v1/auth/me", headers=auth_headers(patient_token))
    assert resp.status_code == 200
    assert resp.get_json()["role"] == "patient"
