from flask import Blueprint, jsonify, request

from app.repositories import comments


comments_blueprint = Blueprint("comments", __name__)

DEFAULT_SEASON = 2026
MAX_DISPLAY_NAME_LENGTH = 60
MAX_COMMENT_LENGTH = 1000


def _validation_error(message):
    return jsonify(
        {
            "error": {
                "code": "validation_error",
                "message": message,
            }
        }
    ), 400


@comments_blueprint.get("/comments")
def list_comments():
    """List all comments for the 2026 season."""
    return jsonify({"data": comments.list_by_season(DEFAULT_SEASON)})


@comments_blueprint.post("/comments")
def create_comment():
    """Create a new comment for the 2026 season without authentication."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _validation_error("Request body must be a JSON object.")

    raw_name = payload.get("display_name")
    raw_comment = payload.get("comment")
    if not isinstance(raw_name, str) or not isinstance(raw_comment, str):
        return _validation_error(
            "Both 'display_name' and 'comment' must be provided as strings."
        )

    display_name = raw_name.strip()
    comment_text = raw_comment.strip()

    if not display_name:
        return _validation_error("'display_name' cannot be empty.")
    if len(display_name) > MAX_DISPLAY_NAME_LENGTH:
        return _validation_error(
            f"'display_name' cannot exceed {MAX_DISPLAY_NAME_LENGTH} characters."
        )

    if not comment_text:
        return _validation_error("'comment' cannot be empty.")
    if len(comment_text) > MAX_COMMENT_LENGTH:
        return _validation_error(
            f"'comment' cannot exceed {MAX_COMMENT_LENGTH} characters."
        )

    created = comments.create_comment(DEFAULT_SEASON, display_name, comment_text)
    return jsonify({"data": created}), 201
