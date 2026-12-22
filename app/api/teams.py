from flask import Blueprint, jsonify

from app.repositories import teams


teams_blueprint = Blueprint("teams", __name__)


@teams_blueprint.get("/teams")
def list_teams():
    return jsonify({"data": teams.list_2026()})


@teams_blueprint.get("/teams/<team_id>")
def get_team(team_id):
    team = teams.find_2026_team(team_id)
    if team is None:
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "Team was not found in the 2026 season.",
                }
            }
        ), 404
    return jsonify({"data": team})


@teams_blueprint.get("/teams/<team_id>/championships")
def get_team_championships(team_id):
    championships = teams.find_2026_team_championships(team_id)
    if championships is None:
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "Team was not found in the 2026 season.",
                }
            }
        ), 404
    return jsonify({"data": championships})
