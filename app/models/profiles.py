from app.extensions import db


class Doctor(db.Model):
    __tablename__ = "doctors"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    specialty = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)

    slots = db.relationship("Slot", backref="doctor", lazy="select", cascade="all, delete-orphan")


class Patient(db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=True)

    appointments = db.relationship(
        "Appointment", backref="patient", lazy="select", cascade="all, delete-orphan"
    )
