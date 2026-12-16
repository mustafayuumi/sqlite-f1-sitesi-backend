from flask import Blueprint, jsonify

from app.repositories import drivers


drivers_blueprint = Blueprint("drivers", __name__)


@drivers_blueprint.get("/drivers")
def list_drivers():
    return jsonify({"data": drivers.list_2025()})


@drivers_blueprint.get("/drivers/<driver_id>")
def get_driver(driver_id):
    profile = drivers.find_2025_profile(driver_id)
    if profile is None:
        return jsonify(
            {
                "error": {
                    "code": "not_found",
                    "message": "Driver was not found in the 2025 season.",
                }
            }
        ), 404
    return jsonify({"data": profile})
