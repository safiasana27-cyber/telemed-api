from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.routes.decorators import role_required
from app.schemas.schemas import appointment_create_schema, appointment_schema, appointments_schema
from app.services import appointment_service
from app.models import User

appointments_bp = Blueprint("appointments", __name__, url_prefix="/api/v1/appointments")


@appointments_bp.route("", methods=["POST"])
@role_required("patient")
def book_appointment():
    data = appointment_create_schema.load(request.get_json(force=True) or {})
    user_id = int(get_jwt_identity())
    appointment = appointment_service.book_appointment(user_id, data)
    return jsonify(appointment_schema.dump(appointment)), 201


@appointments_bp.route("", methods=["GET"])
@jwt_required()
def list_appointments():
    user_id = int(get_jwt_identity())
    current_user = User.query.get_or_404(user_id)
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)

    pagination = appointment_service.list_appointments_for_user(
        current_user, page=page, per_page=per_page
    )
    return jsonify(
        {
            "data": appointments_schema.dump(pagination.items),
            "meta": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": pagination.pages,
            },
        }
    )


@appointments_bp.route("/<int:appointment_id>/cancel", methods=["PATCH"])
@jwt_required()
def cancel_appointment(appointment_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get_or_404(user_id)
    appointment = appointment_service.cancel_appointment(appointment_id, current_user)
    return jsonify(appointment_schema.dump(appointment))
