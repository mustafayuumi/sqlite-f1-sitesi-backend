from flask import Blueprint, jsonify

from app.repositories import drivers


drivers_blueprint = Blueprint("drivers", __name__)


@drivers_blueprint.get("/drivers")
def list_drivers():
    return jsonify({"data": drivers.list_2026()})


@drivers_blueprint.get("/drivers/career-stats")
def list_driver_career_stats():
    return jsonify({"data": drivers.list_2026_career_stats()})


@drivers_blueprint.get("/drivers/<driver_id>/career-stats")
def get_driver_career_stats(driver_id):
    stats = drivers.find_2026_career_stats(driver_id)
    if stats is None:
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "Driver was not found in the 2026 season.",
                }
            }
        ), 404
    return jsonify({"data": stats})


@drivers_blueprint.get("/drivers/<driver_id>")
def get_driver(driver_id):
    profile = drivers.find_2026_profile(driver_id)
    if profile is None:
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "Driver was not found in the 2026 season.",
                }
            }
        ), 404
    return jsonify({"data": profile})
