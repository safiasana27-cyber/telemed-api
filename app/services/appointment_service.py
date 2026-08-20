from datetime import datetime, timezone, timedelta
from app.extensions import db
from app.models import Appointment, Slot, Patient, Doctor
from app.errors import NotFoundError, ConflictError, ForbiddenError

CANCELLATION_WINDOW = timedelta(hours=24)


def book_appointment(patient_user_id, data):
    patient = Patient.query.filter_by(user_id=patient_user_id).first()
    if not patient:
        raise NotFoundError("profil patient introuvable")

    slot = Slot.query.get(data["slot_id"])
    if not slot:
        raise NotFoundError("créneau introuvable")

    # Règle : un créneau déjà réservé ne peut pas l'être une seconde fois
    if not slot.is_available:
        raise ConflictError("ce créneau n'est plus disponible")

    appointment = Appointment(
        patient_id=patient.id,
        slot_id=slot.id,
        reason=data.get("reason"),
        status="booked",
    )
    slot.is_available = False
    db.session.add(appointment)
    db.session.commit()
    return appointment


def cancel_appointment(appointment_id, current_user):
    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        raise NotFoundError("rendez-vous introuvable")

    _assert_can_view_appointment(appointment, current_user)

    # Règle : annulation possible jusqu'à 24h avant le rendez-vous
    now = datetime.now(timezone.utc)
    start = appointment.slot.start_time
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    if start - now < CANCELLATION_WINDOW:
        raise ConflictError("annulation impossible à moins de 24h du rendez-vous")

    appointment.status = "cancelled"
    appointment.slot.is_available = True
    db.session.commit()
    return appointment


def list_appointments_for_user(current_user, page=1, per_page=20):
    if current_user.role == "patient":
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        query = Appointment.query.filter_by(patient_id=patient.id if patient else -1)
    elif current_user.role == "doctor":
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        doctor_id = doctor.id if doctor else -1
        query = Appointment.query.join(Slot).filter(Slot.doctor_id == doctor_id)
    else:
        query = Appointment.query

    query = query.order_by(Appointment.created_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def _assert_can_view_appointment(appointment, current_user):
    if current_user.role == "patient":
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient or appointment.patient_id != patient.id:
            raise ForbiddenError("vous ne pouvez pas accéder à ce rendez-vous")
    elif current_user.role == "doctor":
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if not doctor or appointment.slot.doctor_id != doctor.id:
            raise ForbiddenError("vous ne pouvez pas accéder à ce rendez-vous")
