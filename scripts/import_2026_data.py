import argparse
import json
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app import create_app
from app.db import get_db


_API_URL = "https://api.openf1.org/v1"
_SESSION_TYPE_MAP = {
    ("practice", "practice 1"): "practice_1",
    ("practice", "practice 2"): "practice_2",
    ("practice", "practice 3"): "practice_3",
    ("qualifying", "qualifying"): "qualifying",
    ("qualifying", "sprint qualifying"): "sprint_qualifying",
    ("race", "race"): "race",
    ("race", "sprint"): "sprint",
}


def _fetch_json(endpoint, params, request_delay, not_found_is_empty=False):
    query = urlencode(params)
    request = Request(
        f"{_API_URL}/{endpoint}?{query}",
        headers={"User-Agent": "sqlite-f1-sitesi/2026-data-importer"},
    )
    time.sleep(request_delay)
    for attempt in range(5):
        try:
            with urlopen(request, timeout=30) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code == 404 and not_found_is_empty:
                return []
            if error.code != 429 or attempt == 4:
                raise RuntimeError(
                    f"OpenF1 request failed: {endpoint} ({error.code})"
                ) from error
            retry_after = error.headers.get("Retry-After")
            wait_seconds = float(retry_after) if retry_after else 2 ** (attempt + 1)
            time.sleep(wait_seconds)
    raise RuntimeError(f"OpenF1 request failed after retries: {endpoint}")


def _session_type(session):
    return _SESSION_TYPE_MAP.get(
        (session["session_type"].lower(), session["session_name"].lower())
    )


def _last_segment(value):
    if isinstance(value, list):
        value = next((item for item in reversed(value) if item is not None), None)
    if value is None:
        return None
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def _classification_position(value):
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


def _driver_id(driver_number):
    return f"openf1-driver-{driver_number}"


def _driver_rows_by_number(driver_rows):
    return {int(driver["driver_number"]): driver for driver in driver_rows}


def _database_driver_rows(drivers_by_number):
    rows = []
    used_codes = set()
    for driver_number, driver in sorted(drivers_by_number.items()):
        name = driver.get("full_name")
        if not name:
            raise ValueError(
                f"OpenF1 has no name for driver number {driver_number}"
            )

        base_code = driver.get("name_acronym") or f"D{driver_number}"
        code = base_code
        while code in used_codes:
            code = f"{code}-{driver_number}"
        used_codes.add(code)
        rows.append(
            (
                _driver_id(driver_number),
                driver_number,
                code,
                name,
                driver.get("country_code"),
            )
        )
    return rows


def _load_2026_data(request_delay):
    meetings = _fetch_json("meetings", {"year": 2026}, request_delay)
    all_sessions = _fetch_json("sessions", {"year": 2026}, request_delay)
    sessions_by_meeting = {}
    for session in all_sessions:
        sessions_by_meeting.setdefault(session["meeting_key"], []).append(session)

    grand_prix_meetings = [
        meeting
        for meeting in meetings
        if "Grand Prix" in meeting["meeting_name"]
        and not meeting.get("is_cancelled", False)
    ]
    grand_prix_meetings.sort(
        key=lambda meeting: datetime.fromisoformat(meeting["date_start"])
    )

    grand_prix_rows = []
    session_rows = []
    result_rows = []
    drivers_by_number = {}

    for meeting in grand_prix_meetings:
        meeting_sessions = [
            session
            for session in sessions_by_meeting.get(meeting["meeting_key"], [])
            if _session_type(session) and not session.get("is_cancelled", False)
        ]
        race_session = next(
            (
                session
                for session in meeting_sessions
                if _session_type(session) == "race"
            ),
            None,
        )
        if race_session is None:
            continue

        print(f"Fetching {meeting['meeting_name']}...", flush=True)
        round_number = len(grand_prix_rows) + 1
        race_drivers = _fetch_json(
            "drivers",
            {"session_key": race_session["session_key"]},
            request_delay,
        )
        race_drivers_by_number = _driver_rows_by_number(race_drivers)
        drivers_by_number.update(race_drivers_by_number)

        grand_prix_id = f"openf1-meeting-{meeting['meeting_key']}"
        grand_prix_rows.append(
            (
                grand_prix_id,
                2026,
                round_number,
                meeting["meeting_name"],
                meeting.get("circuit_short_name"),
                meeting.get("country_name"),
                meeting.get("date_start"),
                meeting.get("date_end"),
            )
        )

        for session in meeting_sessions:
            session_key = session["session_key"]
            session_id = f"openf1-session-{session_key}"
            session_rows.append(
                (
                    session_id,
                    grand_prix_id,
                    _session_type(session),
                    session.get("date_start"),
                )
            )

            classifications = _fetch_json(
                "session_result",
                {"session_key": session_key},
                request_delay,
                not_found_is_empty=True,
            )
            if not classifications:
                print(
                    f"No classification available for session {session_key}.",
                    flush=True,
                )
            session_drivers_by_number = race_drivers_by_number
            missing_driver_numbers = {
                int(result["driver_number"])
                for result in classifications
                if int(result["driver_number"]) not in session_drivers_by_number
            }
            if missing_driver_numbers:
                session_drivers_by_number = _driver_rows_by_number(
                    _fetch_json(
                        "drivers",
                        {"session_key": session_key},
                        request_delay,
                    )
                )
                drivers_by_number.update(session_drivers_by_number)

            for result in classifications:
                driver_number = int(result["driver_number"])
                driver = session_drivers_by_number.get(driver_number)
                if driver is None:
                    driver = drivers_by_number.get(driver_number)
                if driver is None:
                    raise ValueError(
                        "OpenF1 has a classification without driver metadata: "
                        f"session {session_key}, driver {driver_number}"
                    )

                if driver_number not in drivers_by_number:
                    drivers_by_number[driver_number] = driver

                if result.get("dsq"):
                    status = "DSQ"
                elif result.get("dns"):
                    status = "DNS"
                elif result.get("dnf"):
                    status = "DNF"
                else:
                    status = "Finished"

                raw_position = result.get("position")
                position = _classification_position(raw_position)
                if (
                    not result.get("dsq")
                    and not result.get("dns")
                    and not result.get("dnf")
                    and isinstance(raw_position, str)
                    and position is None
                ):
                    status = raw_position

                result_rows.append(
                    (
                        session_id,
                        position,
                        _driver_id(driver_number),
                        driver.get("team_name"),
                        result.get("points"),
                        status,
                        _last_segment(result.get("duration")),
                        _last_segment(result.get("gap_to_leader")),
                        result.get("number_of_laps"),
                    )
                )

    driver_rows = _database_driver_rows(drivers_by_number)
    return grand_prix_rows, session_rows, driver_rows, result_rows


def import_2026_data(database_path, request_delay):
    grand_prix_rows, session_rows, driver_rows, result_rows = _load_2026_data(
        request_delay
    )
    if not grand_prix_rows or not result_rows:
        raise RuntimeError("OpenF1 returned no 2026 Grand Prix or classification data.")

    app = create_app({"DATABASE_PATH": str(database_path)})
    with app.app_context():
        database = get_db()
        with database:
            database.execute("DELETE FROM results")
            database.execute("DELETE FROM sessions")
            database.execute("DELETE FROM grand_prix")
            database.execute("DELETE FROM drivers")
            database.executemany(
                """
                INSERT INTO grand_prix (
                    id, season, round, name, circuit_name, country, start_date, end_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                grand_prix_rows,
            )
            database.executemany(
                """
                INSERT INTO sessions (id, grand_prix_id, session_type, starts_at)
                VALUES (?, ?, ?, ?)
                """,
                session_rows,
            )
            database.executemany(
                """
                INSERT INTO drivers (id, driver_number, code, name, nationality)
                VALUES (?, ?, ?, ?, ?)
                """,
                driver_rows,
            )
            database.executemany(
                """
                INSERT INTO results (
                    session_id, position, driver_id, team_name, points, status,
                    time, gap, laps
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                result_rows,
            )

    print(
        "Imported 2026 OpenF1 data: "
        f"{len(grand_prix_rows)} Grand Prix, {len(session_rows)} sessions, "
        f"{len(driver_rows)} drivers, {len(result_rows)} classifications."
    )
    print(f"Database: {database_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Replace the local F1 database with 2026 OpenF1 data."
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "instance"
        / "f1_2026.sqlite",
        help="Target SQLite database path.",
    )
    parser.add_argument(
        "--request-delay",
        type=float,
        default=0.5,
        help="Seconds to wait before each OpenF1 request.",
    )
    args = parser.parse_args()
    import_2026_data(args.database, args.request_delay)


if __name__ == "__main__":
    main()
