import os

from flask import Flask, jsonify

from app.api.grand_prix import grand_prix_blueprint
from app.api.drivers import drivers_blueprint
from app.api.sessions import sessions_blueprint
from app.db import init_db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE_PATH=os.environ.get(
            "DATABASE_PATH",
            f"{app.instance_path}/f1_2025.sqlite",
        ),
    )

    if test_config is not None:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    init_db(app)

    app.register_blueprint(grand_prix_blueprint, url_prefix="/api/v1")
    app.register_blueprint(drivers_blueprint, url_prefix="/api/v1")
    app.register_blueprint(sessions_blueprint, url_prefix="/api/v1")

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
