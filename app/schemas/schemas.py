from marshmallow import fields, validate, validates_schema, ValidationError
from app.extensions import ma
from app.models import Doctor, Patient, Slot, Appointment


class RegisterSchema(ma.Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=8))
    role = fields.String(required=True, validate=validate.OneOf(["doctor", "patient"]))
    name = fields.String(required=True, validate=validate.Length(min=1, max=120))
    specialty = fields.String(required=False, allow_none=True)  # requis si role=doctor
    date_of_birth = fields.Date(required=False, allow_none=True)

    @validates_schema
    def validate_doctor_fields(self, data, **kwargs):
        if data.get("role") == "doctor" and not data.get("specialty"):
            raise ValidationError("specialty est requis pour un compte doctor", field_name="specialty")


class LoginSchema(ma.Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True)


class DoctorSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Doctor
        load_instance = False
        include_fk = True


class PatientSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Patient
        load_instance = False
        include_fk = True


class SlotCreateSchema(ma.Schema):
    """Schéma d'entrée : doctor_id est déduit du token JWT, jamais fourni par le client."""

    start_time = fields.DateTime(required=True)
    end_time = fields.DateTime(required=True)

    @validates_schema
    def validate_times(self, data, **kwargs):
        start = data.get("start_time")
        end = data.get("end_time")
        if start and end:
            if start >= end:
                raise ValidationError("start_time doit être antérieur à end_time", field_name="start_time")
            duration_minutes = (end - start).total_seconds() / 60
            if not (15 <= duration_minutes <= 120):
                raise ValidationError(
                    "la durée du créneau doit être comprise entre 15 et 120 minutes",
                    field_name="end_time",
                )


class SlotSchema(ma.SQLAlchemyAutoSchema):
    """Schéma de sortie (dump), inclut doctor_id."""

    class Meta:
        model = Slot
        load_instance = False
        include_fk = True


class AppointmentCreateSchema(ma.Schema):
    slot_id = fields.Integer(required=True)
    reason = fields.String(required=False, allow_none=True, validate=validate.Length(max=255))


class AppointmentSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Appointment
        load_instance = False
        include_fk = True


register_schema = RegisterSchema()
login_schema = LoginSchema()
doctor_schema = DoctorSchema()
doctors_schema = DoctorSchema(many=True)
patient_schema = PatientSchema()
slot_create_schema = SlotCreateSchema()
slot_schema = SlotSchema()
slots_schema = SlotSchema(many=True)
appointment_create_schema = AppointmentCreateSchema()
appointment_schema = AppointmentSchema()
appointments_schema = AppointmentSchema(many=True)
