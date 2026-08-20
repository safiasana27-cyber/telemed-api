from datetime import datetime, timedelta, timezone


def test_doctor_can_create_slot(client, doctor_token, auth_headers):
    start = datetime.now(timezone.utc) + timedelta(days=1)
    end = start + timedelta(minutes=30)
    resp = client.post(
        "/api/v1/slots",
        json={"start_time": start.isoformat(), "end_time": end.isoformat()},
        headers=auth_headers(doctor_token),
    )
    assert resp.status_code == 201
    assert resp.get_json()["is_available"] is True


def test_patient_cannot_create_slot_403(client, patient_token, auth_headers):
    start = datetime.now(timezone.utc) + timedelta(days=1)
    end = start + timedelta(minutes=30)
    resp = client.post(
        "/api/v1/slots",
        json={"start_time": start.isoformat(), "end_time": end.isoformat()},
        headers=auth_headers(patient_token),
    )
    assert resp.status_code == 403


def test_slot_duration_must_be_between_15_and_120_minutes(client, doctor_token, auth_headers):
    start = datetime.now(timezone.utc) + timedelta(days=1)
    end = start + timedelta(minutes=5)  # trop court
    resp = client.post(
        "/api/v1/slots",
        json={"start_time": start.isoformat(), "end_time": end.isoformat()},
        headers=auth_headers(doctor_token),
    )
    assert resp.status_code == 422


def test_slot_start_must_be_before_end(client, doctor_token, auth_headers):
    start = datetime.now(timezone.utc) + timedelta(days=1)
    end = start - timedelta(minutes=10)
    resp = client.post(
        "/api/v1/slots",
        json={"start_time": start.isoformat(), "end_time": end.isoformat()},
        headers=auth_headers(doctor_token),
    )
    assert resp.status_code == 422


def test_list_slots_paginated(client, future_slot):
    resp = client.get("/api/v1/slots?page=1&per_page=10")
    assert resp.status_code == 200
    body = resp.get_json()
    assert "data" in body and "meta" in body
    assert body["meta"]["total"] >= 1
