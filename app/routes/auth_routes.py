from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)
from app.extensions import limiter
from app.schemas.schemas import register_schema, login_schema
from app.services.auth_service import register_user, authenticate
from app.models import User, Doctor, Patient

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = register_schema.load(request.get_json(force=True) or {})
    user = register_user(data)
    return jsonify({"id": user.id, "email": user.email, "role": user.role}), 201


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    data = login_schema.load(request.get_json(force=True) or {})
    user = authenticate(data["email"], data["password"])
    extra_claims = {"role": user.role}
    access_token = create_access_token(identity=str(user.id), additional_claims=extra_claims)
    refresh_token = create_refresh_token(identity=str(user.id), additional_claims=extra_claims)
    return jsonify(access_token=access_token, refresh_token=refresh_token)


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    claims = get_jwt()
    access_token = create_access_token(
        identity=identity, additional_claims={"role": claims.get("role")}
    )
    return jsonify(access_token=access_token)


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    body = {"id": user.id, "email": user.email, "role": user.role}
    if user.role == "doctor" and user.doctor_profile:
        body["profile"] = {
            "name": user.doctor_profile.name,
            "specialty": user.doctor_profile.specialty,
        }
    elif user.role == "patient" and user.patient_profile:
        body["profile"] = {"name": user.patient_profile.name}
    return jsonify(body)
