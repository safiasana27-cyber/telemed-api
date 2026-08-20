import os
from flask import Flask, jsonify
from marshmallow import ValidationError
from config import config_by_name
from app.extensions import db, migrate, ma, jwt, cors, limiter
from app.errors import APIError


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    ma.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": os.environ.get("CORS_ORIGINS", "*")}})
    limiter.init_app(app)

    register_blueprints(app)
    register_error_handlers(app)

    if app.config["DEBUG"]:
        register_swagger(app)

    return app


def register_blueprints(app):
    from app.routes.auth_routes import auth_bp
    from app.routes.slot_routes import slots_bp
    from app.routes.appointment_routes import appointments_bp
    from app.routes.misc_routes import health_bp, doctors_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(slots_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(doctors_bp)
    app.register_blueprint(health_bp)


def register_error_handlers(app):
    @app.errorhandler(APIError)
    def handle_api_error(err):
        return jsonify(err.to_dict()), err.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(err):
        return jsonify({"error": {"message": "données invalides", "status": 422, "details": err.messages}}), 422

    @app.errorhandler(404)
    def handle_404(err):
        return jsonify({"error": {"message": "ressource introuvable", "status": 404}}), 404

    @app.errorhandler(405)
    def handle_405(err):
        return jsonify({"error": {"message": "méthode non autorisée", "status": 405}}), 405

    @app.errorhandler(500)
    def handle_500(err):
        return jsonify({"error": {"message": "erreur interne", "status": 500}}), 500


def register_swagger(app):
    from flasgger import Swagger

    app.config["SWAGGER"] = {
        "title": "Téléconsultation API",
        "uiversion": 3,
        "specs_route": "/docs/",
    }
    Swagger(app, template={
        "info": {
            "title": "API de téléconsultation",
            "description": "Prise de rendez-vous médicaux — projet final",
            "version": "1.0.0",
        }
    })
