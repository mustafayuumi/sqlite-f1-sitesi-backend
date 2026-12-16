from flask import Blueprint, jsonify

from app.repositories import grand_prix


grand_prix_blueprint = Blueprint("grand_prix", __name__)


@grand_prix_blueprint.get("/seasons/<int:season>/grand-prix")
def list_grand_prix(season):
    if season != 2025:
        return jsonify(
            {
                "error": {
                    "code": "season_not_found",
                    "message": "Only the 2025 season is available.",
                }
            }
        ), 404
    return jsonify({"data": grand_prix.list_2025()})


@grand_prix_blueprint.get("/grand-prix/<grand_prix_id>/sessions")
def list_grand_prix_sessions(grand_prix_id):
    sessions = grand_prix.find_sessions(grand_prix_id)
    if sessions is None:
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "Grand Prix was not found.",
                }
            }
        ), 404
    return jsonify({"data": sessions})
