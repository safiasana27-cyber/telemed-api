from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.routes.decorators import role_required
from app.schemas.schemas import slot_schema, slots_schema, slot_create_schema
from app.services import slot_service

slots_bp = Blueprint("slots", __name__, url_prefix="/api/v1/slots")


@slots_bp.route("", methods=["POST"])
@role_required("doctor")
def create_slot():
    data = slot_create_schema.load(request.get_json(force=True) or {})
    user_id = int(get_jwt_identity())
    slot = slot_service.create_slot(user_id, data)
    return jsonify(slot_schema.dump(slot)), 201


@slots_bp.route("", methods=["GET"])
def list_slots():
    doctor_id = request.args.get("doctor_id", type=int)
    available_only = request.args.get("available", "false").lower() == "true"
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)

    pagination = slot_service.list_slots(
        doctor_id=doctor_id, available_only=available_only, page=page, per_page=per_page
    )
    return jsonify(
        {
            "data": slots_schema.dump(pagination.items),
            "meta": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": pagination.pages,
            },
        }
    )


@slots_bp.route("/<int:slot_id>", methods=["GET"])
def get_slot(slot_id):
    slot = slot_service.get_slot_or_404(slot_id)
    return jsonify(slot_schema.dump(slot))


@slots_bp.route("/<int:slot_id>", methods=["DELETE"])
@role_required("doctor")
def delete_slot(slot_id):
    user_id = int(get_jwt_identity())
    slot_service.delete_slot(slot_id, user_id)
    return "", 204
