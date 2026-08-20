from flask import Blueprint, jsonify
from sqlalchemy import text
from app.extensions import db
from app.models import Doctor
from app.schemas.schemas import doctors_schema

health_bp = Blueprint("health", __name__)
doctors_bp = Blueprint("doctors", __name__, url_prefix="/api/v1/doctors")


@health_bp.route("/health", methods=["GET"])
def health():
    try:
        db.session.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "error"
    status_code = 200 if db_status == "ok" else 503
    return jsonify({"status": "ok" if db_status == "ok" else "error", "database": db_status}), status_code


@doctors_bp.route("", methods=["GET"])
def list_doctors():
    doctors = Doctor.query.all()
    return jsonify(doctors_schema.dump(doctors))
