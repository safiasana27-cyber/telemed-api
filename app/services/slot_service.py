from app.extensions import db
from app.models import Slot, Doctor
from app.errors import NotFoundError, ForbiddenError


def create_slot(doctor_user_id, data):
    doctor = Doctor.query.filter_by(user_id=doctor_user_id).first()
    if not doctor:
        raise NotFoundError("profil doctor introuvable")

    slot = Slot(
        doctor_id=doctor.id,
        start_time=data["start_time"],
        end_time=data["end_time"],
        is_available=True,
    )
    db.session.add(slot)
    db.session.commit()
    return slot


def list_slots(doctor_id=None, available_only=False, page=1, per_page=20):
    query = Slot.query
    if doctor_id is not None:
        query = query.filter_by(doctor_id=doctor_id)
    if available_only:
        query = query.filter_by(is_available=True)
    query = query.order_by(Slot.start_time.asc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def get_slot_or_404(slot_id):
    slot = Slot.query.get(slot_id)
    if not slot:
        raise NotFoundError("créneau introuvable")
    return slot


def delete_slot(slot_id, doctor_user_id):
    slot = get_slot_or_404(slot_id)
    doctor = Doctor.query.filter_by(user_id=doctor_user_id).first()
    if not doctor or slot.doctor_id != doctor.id:
        raise ForbiddenError("ce créneau n'appartient pas à ce médecin")
    db.session.delete(slot)
    db.session.commit()
