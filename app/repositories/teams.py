from app.db import get_db


_TEAM_NAME_ALIASES = {
    "alpine": {"alpine"},
    "aston-martin": {"aston martin"},
    "audi": {"audi"},
    "cadillac": {"cadillac"},
    "ferrari": {"ferrari"},
    "haas": {"haas", "haas f1 team"},
    "mclaren": {"mclaren"},
    "mercedes": {"mercedes"},
    "racing-bulls": {"racing bulls"},
    "red-bull": {"red bull", "red bull racing"},
    "williams": {"williams"},
}


def _parse_title_years(raw_years):
    if not raw_years:
        return []
    return [int(year.strip()) for year in raw_years.split(",") if year.strip().isdigit()]


def _team_drivers_map(database):
    rows = database.execute(
        """
        SELECT re.constructor_id,
               d.id,
               d.permanent_number AS driver_number,
               d.abbreviation AS code,
               d.full_name AS name,
               d.nationality,
               COUNT(*) AS races
        FROM race_entries re
        JOIN races r ON r.id = re.race_id
        JOIN drivers d ON d.id = re.driver_id
        WHERE r.year = 2026 AND re.constructor_id IS NOT NULL
        GROUP BY re.constructor_id, d.id
        ORDER BY races DESC, d.full_name
        """
    ).fetchall()
    drivers_by_team = {}
    for row in rows:
        drivers_by_team.setdefault(row["constructor_id"], []).append(
            {
                "id": row["id"],
                "driver_number": row["driver_number"],
                "code": row["code"],
                "name": row["name"],
                "nationality": row["nationality"],
                "races": row["races"],
            }
        )
    return drivers_by_team


def _team_managers_map(database):
    rows = database.execute(
        """
        SELECT id, full_name, role, nationality, active_from, associated_with
        FROM personnel
        WHERE active_to IS NULL AND associated_with IS NOT NULL
        ORDER BY CASE WHEN role LIKE '%team principal%' THEN 0 ELSE 1 END,
                 full_name
        """
    ).fetchall()
    managers_by_team = {}
    for row in rows:
        associated = [part.strip().lower() for part in row["associated_with"].split(",")]
        latest_team = associated[-1] if associated else ""
        for team_id, aliases in _TEAM_NAME_ALIASES.items():
            if latest_team in aliases:
                managers_by_team.setdefault(team_id, []).append(
                    {
                        "id": row["id"],
                        "full_name": row["full_name"],
                        "role": row["role"],
                        "nationality": row["nationality"],
                        "active_from": row["active_from"],
                    }
                )
    return managers_by_team


def _championship_history(database, team_id):
    rows = database.execute(
        """
        SELECT year, position, position_text, points
        FROM standings
        WHERE table_type = 'constructors'
          AND basis = 'final'
          AND constructor_id = ?
        ORDER BY year DESC
        """,
        (team_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def _serialize_team(row, drivers_by_team, managers_by_team):
    team_id = row["id"]
    return {
        "id": team_id,
        "name": row["name"],
        "full_name": row["full_name"],
        "country": row["country"],
        "base": row["base"],
        "first_entry": row["first_entry"],
        "wins": row["wins"],
        "poles": row["poles"],
        "constructors_titles": row["constructors_titles"],
        "drivers_titles": row["drivers_titles"],
        "title_years": _parse_title_years(row["title_years"]),
        "managers": managers_by_team.get(team_id, []),
        "drivers": drivers_by_team.get(team_id, []),
    }


def list_2026():
    database = get_db()
    rows = database.execute(
        """
        SELECT DISTINCT c.id, c.name, c.full_name, c.country, c.base,
               c.first_entry, c.wins, c.poles,
               c.constructors_titles, c.drivers_titles, c.title_years
        FROM constructors c
        JOIN race_entries re ON re.constructor_id = c.id
        JOIN races r ON r.id = re.race_id
        WHERE r.year = 2026
        ORDER BY c.name
        """
    ).fetchall()
    drivers_by_team = _team_drivers_map(database)
    managers_by_team = _team_managers_map(database)
    return [
        _serialize_team(row, drivers_by_team, managers_by_team)
        for row in rows
    ]


def find_2026_team(team_id):
    database = get_db()
    row = database.execute(
        """
        SELECT DISTINCT c.id, c.name, c.full_name, c.country, c.base,
               c.first_entry, c.wins, c.poles,
               c.constructors_titles, c.drivers_titles, c.title_years
        FROM constructors c
        JOIN race_entries re ON re.constructor_id = c.id
        JOIN races r ON r.id = re.race_id
        WHERE r.year = 2026 AND c.id = ?
        """,
        (team_id,),
    ).fetchone()
    if row is None:
        return None

    drivers_by_team = _team_drivers_map(database)
    managers_by_team = _team_managers_map(database)
    team = _serialize_team(row, drivers_by_team, managers_by_team)
    team["championship_history"] = _championship_history(database, team_id)
    return team


def find_2026_team_championships(team_id):
    database = get_db()
    row = database.execute(
        """
        SELECT DISTINCT c.id, c.name, c.constructors_titles,
               c.drivers_titles, c.title_years
        FROM constructors c
        JOIN race_entries re ON re.constructor_id = c.id
        JOIN races r ON r.id = re.race_id
        WHERE r.year = 2026 AND c.id = ?
        """,
        (team_id,),
    ).fetchone()
    if row is None:
        return None

    return {
        "team_id": row["id"],
        "team_name": row["name"],
        "constructors_titles": row["constructors_titles"],
        "drivers_titles": row["drivers_titles"],
        "title_years": _parse_title_years(row["title_years"]),
        "history": _championship_history(database, team_id),
    }
