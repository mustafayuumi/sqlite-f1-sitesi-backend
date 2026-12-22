from app.db import get_db


_SESSION_ORDER = """
    CASE session_type
        WHEN 'practice_1' THEN 1
        WHEN 'practice_2' THEN 2
        WHEN 'practice_3' THEN 3
        WHEN 'sprint_qualifying' THEN 4
        WHEN 'sprint' THEN 5
        WHEN 'qualifying' THEN 6
        WHEN 'race' THEN 7
    END
"""


_PARTICIPATING_DRIVERS_CTE = """
    WITH drivers_2026 AS (
        SELECT re.driver_id FROM race_entries re JOIN races r ON r.id = re.race_id WHERE r.year = 2026
        UNION
        SELECT q.driver_id FROM qualifying q JOIN races r ON r.id = q.race_id WHERE r.year = 2026
        UNION
        SELECT p.driver_id FROM practice p JOIN races r ON r.id = p.race_id WHERE r.year = 2026
        UNION
        SELECT sq.driver_id FROM sprint_qualifying sq JOIN races r ON r.id = sq.race_id WHERE r.year = 2026
        UNION
        SELECT sr.driver_id FROM sprint_results sr JOIN races r ON r.id = sr.race_id WHERE r.year = 2026
    )
"""


def list_2026():
    rows = get_db().execute(
        f"""
        {_PARTICIPATING_DRIVERS_CTE}
        SELECT drivers.id,
               drivers.permanent_number AS driver_number,
               drivers.abbreviation AS code,
               drivers.full_name AS name,
               drivers.nationality
        FROM drivers
        JOIN drivers_2026 ON drivers_2026.driver_id = drivers.id
        ORDER BY drivers.full_name
        """
    ).fetchall()
    return [dict(row) for row in rows]


def list_2026_career_stats():
    rows = get_db().execute(
        f"""
        {_PARTICIPATING_DRIVERS_CTE}
        SELECT drivers.id,
               drivers.permanent_number AS driver_number,
               drivers.abbreviation AS code,
               drivers.full_name AS name,
               drivers.nationality,
               drivers.poles,
               drivers.podiums,
               drivers.titles
        FROM drivers
        JOIN drivers_2026 ON drivers_2026.driver_id = drivers.id
        ORDER BY drivers.titles DESC,
                 drivers.podiums DESC,
                 drivers.poles DESC,
                 drivers.full_name
        """
    ).fetchall()
    return [dict(row) for row in rows]


def find_2026_career_stats(driver_id):
    row = get_db().execute(
        f"""
        {_PARTICIPATING_DRIVERS_CTE}
        SELECT drivers.id,
               drivers.permanent_number AS driver_number,
               drivers.abbreviation AS code,
               drivers.full_name AS name,
               drivers.nationality,
               drivers.poles,
               drivers.podiums,
               drivers.titles
        FROM drivers
        JOIN drivers_2026 ON drivers_2026.driver_id = drivers.id
        WHERE drivers.id = ?
        """,
        (driver_id,),
    ).fetchone()
    if row is None:
        return None
    return dict(row)


def find_2026_profile(driver_id):
    database = get_db()
    driver = database.execute(
        f"""
        {_PARTICIPATING_DRIVERS_CTE}
        SELECT drivers.id,
               drivers.permanent_number AS driver_number,
               drivers.abbreviation AS code,
               drivers.full_name AS name,
               drivers.nationality
        FROM drivers
        JOIN drivers_2026 ON drivers_2026.driver_id = drivers.id
        WHERE drivers.id = ?
        """,
        (driver_id,),
    ).fetchone()
    if driver is None:
        return None

    rows = database.execute(
        f"""
        SELECT * FROM (
            SELECT CAST(races.id AS TEXT) AS grand_prix_id,
                   races.name_used AS grand_prix_name,
                   races.round,
                   CAST(sessions.id AS TEXT) AS session_id,
                   CASE practice.session
                       WHEN 'fp1' THEN 'practice_1'
                       WHEN 'fp2' THEN 'practice_2'
                       WHEN 'fp3' THEN 'practice_3'
                   END AS session_type,
                   sessions.start_utc AS starts_at,
                   practice.position,
                   constructors.name AS team_name,
                   NULL AS points,
                   CASE
                       WHEN practice.position IS NOT NULL THEN 'Finished'
                       ELSE practice.position_text
                   END AS status,
                   practice.time,
                   practice.gap,
                   practice.laps
            FROM practice
            JOIN races ON races.id = practice.race_id
            LEFT JOIN sessions ON sessions.race_id = practice.race_id AND sessions.kind = practice.session
            LEFT JOIN constructors ON constructors.id = practice.constructor_id
            WHERE practice.driver_id = ? AND races.year = 2026

            UNION ALL

            SELECT CAST(races.id AS TEXT) AS grand_prix_id,
                   races.name_used AS grand_prix_name,
                   races.round,
                   CAST(sessions.id AS TEXT) AS session_id,
                   'sprint_qualifying' AS session_type,
                   sessions.start_utc AS starts_at,
                   sprint_qualifying.position,
                   constructors.name AS team_name,
                   NULL AS points,
                   CASE
                       WHEN sprint_qualifying.position IS NOT NULL THEN 'Finished'
                       ELSE sprint_qualifying.position_text
                   END AS status,
                   COALESCE(sprint_qualifying.q3, sprint_qualifying.q2, sprint_qualifying.q1) AS time,
                   sprint_qualifying.gap,
                   sprint_qualifying.laps
            FROM sprint_qualifying
            JOIN races ON races.id = sprint_qualifying.race_id
            LEFT JOIN sessions ON sessions.race_id = sprint_qualifying.race_id AND sessions.kind = 'sprint_qualifying'
            LEFT JOIN constructors ON constructors.id = sprint_qualifying.constructor_id
            WHERE sprint_qualifying.driver_id = ? AND races.year = 2026

            UNION ALL

            SELECT CAST(races.id AS TEXT) AS grand_prix_id,
                   races.name_used AS grand_prix_name,
                   races.round,
                   CAST(sessions.id AS TEXT) AS session_id,
                   'sprint' AS session_type,
                   sessions.start_utc AS starts_at,
                   sprint_results.finish_position AS position,
                   constructors.name AS team_name,
                   sprint_results.points,
                   COALESCE(
                       sprint_results.status,
                       CASE
                           WHEN sprint_results.finish_position IS NOT NULL THEN 'Finished'
                           ELSE sprint_results.position_text
                       END
                   ) AS status,
                   sprint_results.time,
                   sprint_results.gap,
                   sprint_results.laps_completed AS laps
            FROM sprint_results
            JOIN races ON races.id = sprint_results.race_id
            LEFT JOIN sessions ON sessions.race_id = sprint_results.race_id AND sessions.kind = 'sprint'
            LEFT JOIN constructors ON constructors.id = sprint_results.constructor_id
            WHERE sprint_results.driver_id = ? AND races.year = 2026

            UNION ALL

            SELECT CAST(races.id AS TEXT) AS grand_prix_id,
                   races.name_used AS grand_prix_name,
                   races.round,
                   CAST(sessions.id AS TEXT) AS session_id,
                   'qualifying' AS session_type,
                   sessions.start_utc AS starts_at,
                   qualifying.position,
                   constructors.name AS team_name,
                   NULL AS points,
                   CASE
                       WHEN qualifying.position IS NOT NULL THEN 'Finished'
                       ELSE qualifying.position_text
                   END AS status,
                   COALESCE(qualifying.time, qualifying.q3, qualifying.q2, qualifying.q1) AS time,
                   qualifying.gap,
                   qualifying.laps
            FROM qualifying
            JOIN races ON races.id = qualifying.race_id
            LEFT JOIN sessions ON sessions.race_id = qualifying.race_id AND sessions.kind = 'qualifying'
            LEFT JOIN constructors ON constructors.id = qualifying.constructor_id
            WHERE qualifying.driver_id = ? AND races.year = 2026

            UNION ALL

            SELECT CAST(races.id AS TEXT) AS grand_prix_id,
                   races.name_used AS grand_prix_name,
                   races.round,
                   CAST(sessions.id AS TEXT) AS session_id,
                   'race' AS session_type,
                   sessions.start_utc AS starts_at,
                   race_entries.finish_position AS position,
                   constructors.name AS team_name,
                   race_entries.points,
                   COALESCE(
                       race_entries.status,
                       CASE
                           WHEN race_entries.finish_position IS NOT NULL THEN 'Finished'
                           ELSE race_entries.position_text
                       END
                   ) AS status,
                   race_entries.time,
                   race_entries.gap,
                   race_entries.laps_completed AS laps
            FROM race_entries
            JOIN races ON races.id = race_entries.race_id
            LEFT JOIN sessions ON sessions.race_id = race_entries.race_id AND sessions.kind = 'race'
            LEFT JOIN constructors ON constructors.id = race_entries.constructor_id
            WHERE race_entries.driver_id = ? AND races.year = 2026
        ) AS combined
        ORDER BY round, {_SESSION_ORDER}
        """,
        (driver_id, driver_id, driver_id, driver_id, driver_id),
    ).fetchall()
    return {"driver": dict(driver), "results": [dict(row) for row in rows]}
