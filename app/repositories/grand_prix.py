from app.db import get_db


SESSION_TYPE_MAP = {
    "fp1": "practice_1",
    "fp2": "practice_2",
    "fp3": "practice_3",
    "sprint_qualifying": "sprint_qualifying",
    "sprint": "sprint",
    "qualifying": "qualifying",
    "race": "race",
}


def list_2026():
    rows = get_db().execute(
        """
        SELECT CAST(races.id AS TEXT) AS id,
               races.year AS season,
               races.round,
               races.name_used AS name,
               circuits.name AS circuit_name,
               circuits.country,
               COALESCE(races.date_from, races.date_iso) AS start_date,
               COALESCE(races.date_to, races.date_iso) AS end_date
        FROM races
        LEFT JOIN circuits ON circuits.id = races.circuit_id
        WHERE races.year = 2026
        ORDER BY races.round
        """
    ).fetchall()
    return [dict(row) for row in rows]


def find_sessions(grand_prix_id):
    database = get_db()
    grand_prix = database.execute(
        "SELECT id FROM races WHERE CAST(id AS TEXT) = ? AND year = 2026",
        (str(grand_prix_id),),
    ).fetchone()
    if grand_prix is None:
        return None

    rows = database.execute(
        """
        SELECT CAST(id AS TEXT) AS id,
               CAST(race_id AS TEXT) AS grand_prix_id,
               kind,
               start_utc AS starts_at
        FROM sessions
        WHERE race_id = ?
        ORDER BY start_utc, kind
        """,
        (grand_prix["id"],),
    ).fetchall()
    return [
        {
            "id": row["id"],
            "grand_prix_id": row["grand_prix_id"],
            "session_type": SESSION_TYPE_MAP.get(row["kind"], row["kind"]),
            "starts_at": row["starts_at"],
        }
        for row in rows
    ]
