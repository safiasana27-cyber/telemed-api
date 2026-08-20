from datetime import datetime, timedelta, timezone


def test_patient_can_book_available_slot(client, patient_token, future_slot, auth_headers):
    resp = client.post(
        "/api/v1/appointments",
        json={"slot_id": future_slot["id"], "reason": "Consultation générale"},
        headers=auth_headers(patient_token),
    )
    assert resp.status_code == 201
    assert resp.get_json()["status"] == "booked"


def test_double_booking_returns_409(client, patient_token, future_slot, auth_headers):
    client.post(
        "/api/v1/appointments",
        json={"slot_id": future_slot["id"]},
        headers=auth_headers(patient_token),
    )
    resp = client.post(
        "/api/v1/appointments",
        json={"slot_id": future_slot["id"]},
        headers=auth_headers(patient_token),
    )
    assert resp.status_code == 409


def test_doctor_cannot_book_appointment_403(client, doctor_token, future_slot, auth_headers):
    resp = client.post(
        "/api/v1/appointments",
        json={"slot_id": future_slot["id"]},
        headers=auth_headers(doctor_token),
    )
    assert resp.status_code == 403


def test_patient_only_sees_own_appointments(client, patient_token, future_slot, auth_headers):
    client.post(
        "/api/v1/appointments",
        json={"slot_id": future_slot["id"]},
        headers=auth_headers(patient_token),
    )
    resp = client.get("/api/v1/appointments", headers=auth_headers(patient_token))
    body = resp.get_json()
    assert body["meta"]["total"] == 1


def test_cancel_far_in_advance_succeeds(client, patient_token, future_slot, auth_headers):
    book = client.post(
        "/api/v1/appointments",
        json={"slot_id": future_slot["id"]},
        headers=auth_headers(patient_token),
    )
    appointment_id = book.get_json()["id"]
    resp = client.patch(
        f"/api/v1/appointments/{appointment_id}/cancel", headers=auth_headers(patient_token)
    )
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "cancelled"


def test_cancel_appointment_not_found_404(client, patient_token, auth_headers):
    resp = client.patch("/api/v1/appointments/9999/cancel", headers=auth_headers(patient_token))
    assert resp.status_code == 404


def test_cancel_requires_authentication_401(client, future_slot):
    resp = client.patch(f"/api/v1/appointments/1/cancel")
    assert resp.status_code == 401
