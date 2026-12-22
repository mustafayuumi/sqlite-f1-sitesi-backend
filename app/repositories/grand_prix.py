from app.db import get_db


def list_2026():
    rows = get_db().execute(
        """
        SELECT id, season, round, name, circuit_name, country, start_date, end_date
        FROM grand_prix
        WHERE season = 2026
        ORDER BY round
        """
    ).fetchall()
    return [dict(row) for row in rows]


def find_sessions(grand_prix_id):
    database = get_db()
    grand_prix = database.execute(
        "SELECT id FROM grand_prix WHERE id = ?",
        (grand_prix_id,),
    ).fetchone()
    if grand_prix is None:
        return None

    rows = database.execute(
        """
        SELECT id, grand_prix_id, session_type, starts_at
        FROM sessions
        WHERE grand_prix_id = ?
        ORDER BY starts_at, session_type
        """,
        (grand_prix_id,),
    ).fetchall()
    return [dict(row) for row in rows]
