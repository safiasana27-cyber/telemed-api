from app.extensions import db
from app.models import User, Doctor, Patient
from app.errors import ConflictError, UnauthorizedError


def register_user(data):
    if User.query.filter_by(email=data["email"]).first():
        raise ConflictError("un compte existe déjà avec cet email")

    user = User(email=data["email"], role=data["role"])
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()  # récupère user.id avant commit

    if data["role"] == "doctor":
        profile = Doctor(
            user_id=user.id,
            name=data["name"],
            specialty=data["specialty"],
            email=data["email"],
        )
    else:
        profile = Patient(
            user_id=user.id,
            name=data["name"],
            email=data["email"],
            date_of_birth=data.get("date_of_birth"),
        )

    db.session.add(profile)
    db.session.commit()
    return user


def authenticate(email, password):
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise UnauthorizedError("email ou mot de passe incorrect")
    return user
