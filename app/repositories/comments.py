from datetime import datetime, timezone

from app.db import get_comments_db


def _serialize_comment(row):
    return {
        "id": row["id"],
        "season": row["season"],
        "display_name": row["display_name"],
        "comment": row["comment"],
        "created_at": row["created_at"],
    }


def list_by_season(season=2026):
    """Return season comments ordered from newest to oldest."""
    db = get_comments_db()
    rows = db.execute(
        """
        SELECT id, season, display_name, comment, created_at
        FROM season_comments
        WHERE season = ?
        ORDER BY id DESC
        """,
        (season,),
    ).fetchall()
    return [_serialize_comment(row) for row in rows]


def create_comment(season, display_name, comment):
    """Persist a new anonymous comment for the given season."""
    db = get_comments_db()
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cursor = db.execute(
        """
        INSERT INTO season_comments (season, display_name, comment, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (season, display_name, comment, created_at),
    )
    db.commit()
    row = db.execute(
        """
        SELECT id, season, display_name, comment, created_at
        FROM season_comments
        WHERE id = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()
    return _serialize_comment(row)
