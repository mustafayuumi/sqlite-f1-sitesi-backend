from app.db import get_db


def _race_results(database, race_id, table_name):
    return database.execute(
        f"""
        SELECT entries.finish_position AS position,
               drivers.id AS driver_id,
               drivers.permanent_number AS driver_number,
               drivers.abbreviation AS driver_code,
               drivers.full_name AS driver_name,
               constructors.name AS team_name,
               entries.points,
               COALESCE(
                   entries.status,
                   CASE
                       WHEN entries.finish_position IS NOT NULL THEN 'Finished'
                       ELSE entries.position_text
                   END
               ) AS status,
               entries.time,
               entries.gap,
               entries.laps_completed AS laps
        FROM {table_name} AS entries
        JOIN drivers ON drivers.id = entries.driver_id
        LEFT JOIN constructors ON constructors.id = entries.constructor_id
        WHERE entries.race_id = ?
        ORDER BY entries.finish_position IS NULL,
                 entries.finish_position,
                 drivers.full_name
        """,
        (race_id,),
    ).fetchall()


def _qualifying_results(database, race_id, table_name, time_expr):
    return database.execute(
        f"""
        SELECT entries.position,
               drivers.id AS driver_id,
               COALESCE(entries.driver_number, drivers.permanent_number) AS driver_number,
               drivers.abbreviation AS driver_code,
               drivers.full_name AS driver_name,
               constructors.name AS team_name,
               NULL AS points,
               CASE
                   WHEN entries.position IS NOT NULL THEN 'Finished'
                   ELSE entries.position_text
               END AS status,
               {time_expr} AS time,
               entries.gap,
               entries.laps
        FROM {table_name} AS entries
        JOIN drivers ON drivers.id = entries.driver_id
        LEFT JOIN constructors ON constructors.id = entries.constructor_id
        WHERE entries.race_id = ?
        ORDER BY entries.position IS NULL,
                 entries.position,
                 drivers.full_name
        """,
        (race_id,),
    ).fetchall()


def _practice_results(database, race_id, practice_session):
    return database.execute(
        """
        SELECT entries.position,
               drivers.id AS driver_id,
               COALESCE(entries.driver_number, drivers.permanent_number) AS driver_number,
               drivers.abbreviation AS driver_code,
               drivers.full_name AS driver_name,
               constructors.name AS team_name,
               NULL AS points,
               CASE
                   WHEN entries.position IS NOT NULL THEN 'Finished'
                   ELSE entries.position_text
               END AS status,
               entries.time,
               entries.gap,
               entries.laps
        FROM practice AS entries
        JOIN drivers ON drivers.id = entries.driver_id
        LEFT JOIN constructors ON constructors.id = entries.constructor_id
        WHERE entries.race_id = ? AND entries.session = ?
        ORDER BY entries.position IS NULL,
                 entries.position,
                 drivers.full_name
        """,
        (race_id, practice_session),
    ).fetchall()


def find_results(session_id):
    database = get_db()
    session = database.execute(
        """
        SELECT sessions.id, sessions.race_id, sessions.kind
        FROM sessions
        JOIN races ON races.id = sessions.race_id
        WHERE CAST(sessions.id AS TEXT) = ? AND races.year = 2026
        """,
        (str(session_id),),
    ).fetchone()
    if session is None:
        return None

    kind = session["kind"]
    race_id = session["race_id"]

    if kind == "race":
        rows = _race_results(database, race_id, "race_entries")
    elif kind == "sprint":
        rows = _race_results(database, race_id, "sprint_results")
    elif kind == "qualifying":
        rows = _qualifying_results(
            database,
            race_id,
            "qualifying",
            "COALESCE(entries.time, entries.q3, entries.q2, entries.q1)",
        )
    elif kind == "sprint_qualifying":
        rows = _qualifying_results(
            database,
            race_id,
            "sprint_qualifying",
            "COALESCE(entries.q3, entries.q2, entries.q1)",
        )
    elif kind in {"fp1", "fp2", "fp3"}:
        rows = _practice_results(database, race_id, kind)
    else:
        rows = []

    return [dict(row) for row in rows]
