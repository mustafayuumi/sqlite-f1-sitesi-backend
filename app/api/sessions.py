from flask import Blueprint, jsonify

from app.repositories import sessions


sessions_blueprint = Blueprint("sessions", __name__)


@sessions_blueprint.get("/sessions/<session_id>/results")
def list_session_results(session_id):
    results = sessions.find_results(session_id)
    if results is None:
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "Session was not found.",
                }
            }
        ), 404
    return jsonify({"data": results})
