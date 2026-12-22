from app.db import get_db


_SESSION_ORDER = """
    CASE sessions.session_type
        WHEN 'practice_1' THEN 1
        WHEN 'practice_2' THEN 2
        WHEN 'practice_3' THEN 3
        WHEN 'sprint_qualifying' THEN 4
        WHEN 'sprint' THEN 5
        WHEN 'qualifying' THEN 6
        WHEN 'race' THEN 7
    END
"""


def list_2026():
    rows = get_db().execute(
        """
        SELECT DISTINCT drivers.id, drivers.driver_number, drivers.code,
               drivers.name, drivers.nationality
        FROM drivers
        JOIN results ON results.driver_id = drivers.id
        JOIN sessions ON sessions.id = results.session_id
        JOIN grand_prix ON grand_prix.id = sessions.grand_prix_id
        WHERE grand_prix.season = 2026
        ORDER BY drivers.name
        """
    ).fetchall()
    return [dict(row) for row in rows]


def find_2026_profile(driver_id):
    database = get_db()
    driver = database.execute(
        """
        SELECT DISTINCT drivers.id, drivers.driver_number, drivers.code,
               drivers.name, drivers.nationality
        FROM drivers
        JOIN results ON results.driver_id = drivers.id
        JOIN sessions ON sessions.id = results.session_id
        JOIN grand_prix ON grand_prix.id = sessions.grand_prix_id
        WHERE drivers.id = ? AND grand_prix.season = 2026
        """,
        (driver_id,),
    ).fetchone()
    if driver is None:
        return None

    rows = database.execute(
        f"""
        SELECT grand_prix.id AS grand_prix_id, grand_prix.name AS grand_prix_name,
               grand_prix.round, sessions.id AS session_id, sessions.session_type,
               sessions.starts_at, results.position, results.team_name,
               results.points, results.status, results.time, results.gap, results.laps
        FROM results
        JOIN sessions ON sessions.id = results.session_id
        JOIN grand_prix ON grand_prix.id = sessions.grand_prix_id
        WHERE results.driver_id = ? AND grand_prix.season = 2026
        ORDER BY grand_prix.round, {_SESSION_ORDER}
        """,
        (driver_id,),
    ).fetchall()
    return {"driver": dict(driver), "results": [dict(row) for row in rows]}
