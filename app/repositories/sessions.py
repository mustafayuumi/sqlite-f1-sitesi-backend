from app.db import get_db


def find_results(session_id):
    database = get_db()
    session = database.execute(
        "SELECT id FROM sessions WHERE id = ?",
        (session_id,),
    ).fetchone()
    if session is None:
        return None

    rows = database.execute(
        """
        SELECT results.position, drivers.id AS driver_id, drivers.driver_number,
               drivers.code AS driver_code, drivers.name AS driver_name,
               results.team_name, results.points, results.status, results.time,
               results.gap, results.laps
        FROM results
        JOIN drivers ON drivers.id = results.driver_id
        WHERE session_id = ?
        ORDER BY results.position IS NULL, results.position
        """,
        (session_id,),
    ).fetchall()
    return [dict(row) for row in rows]
