import os
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, jsonify, request

from app.api.comments import comments_blueprint
from app.api.drivers import drivers_blueprint
from app.api.grand_prix import grand_prix_blueprint
from app.api.sessions import sessions_blueprint
from app.api.teams import teams_blueprint
from app.db import init_db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    default_db_path = Path(__file__).resolve().parent / "repositories" / "f1.db"
    default_comments_db_path = Path(app.instance_path) / "comments.db"
    app.config.from_mapping(
        DATABASE_PATH=os.environ.get(
            "DATABASE_PATH",
            str(default_db_path),
        ),
        COMMENTS_DATABASE_PATH=os.environ.get(
            "COMMENTS_DATABASE_PATH",
            str(default_comments_db_path),
        ),
        CORS_ORIGINS=os.environ.get("CORS_ORIGINS", ""),
    )

    if test_config is not None:
        app.config.update(test_config)

    init_db(app)

    app.register_blueprint(grand_prix_blueprint, url_prefix="/api/v1")
    app.register_blueprint(drivers_blueprint, url_prefix="/api/v1")
    app.register_blueprint(sessions_blueprint, url_prefix="/api/v1")
    app.register_blueprint(teams_blueprint, url_prefix="/api/v1")
    app.register_blueprint(comments_blueprint, url_prefix="/api/v1")

    @app.get("/api/v1")
    def api_status():
        return jsonify({"status": "ok"})

    @app.after_request
    def add_cors_headers(response):
        origin = request.headers.get("Origin")
        if origin is None:
            return response

        response.vary.add("Origin")
        allowed_origins = {
            configured_origin.strip()
            for configured_origin in app.config["CORS_ORIGINS"].split(",")
            if configured_origin.strip()
        }
        parsed_origin = urlparse(origin)
        is_local_origin = (
            parsed_origin.scheme in {"http", "https"}
            and parsed_origin.hostname in {"localhost", "127.0.0.1", "::1"}
        )
        if origin in allowed_origins or is_local_origin:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = (
                "Content-Type, Authorization"
            )
        return response

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "The requested resource was not found.",
                }
            }
        ), 404

    return app
