import os
import tempfile
import unittest

from app import create_app
from app.db import get_db
from scripts.import_2026_data import (
    _classification_position,
    _database_driver_rows,
    _last_segment,
    _session_type,
)


class F1ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = os.path.join(self.temporary_directory.name, "test.sqlite")
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE_PATH": database_path,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_2026_grand_prix_collection_is_empty_without_imported_data(self):
        response = self.client.get("/api/v1/seasons/2026/grand-prix")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"data": []})

    def test_api_base_returns_status_and_allows_local_frontend_origin(self):
        response = self.client.get(
            "/api/v1",
            headers={"Origin": "http://localhost:5173"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "ok"})
        self.assertEqual(
            response.headers["Access-Control-Allow-Origin"],
            "http://localhost:5173",
        )

    def test_api_does_not_allow_non_local_unconfigured_origin(self):
        response = self.client.get(
            "/api/v1/drivers",
            headers={"Origin": "https://example.com"},
        )

        self.assertNotIn("Access-Control-Allow-Origin", response.headers)

    def test_openf1_session_type_and_qualifying_segments_are_normalized(self):
        self.assertEqual(
            _session_type(
                {"session_type": "Qualifying", "session_name": "Sprint Qualifying"}
            ),
            "sprint_qualifying",
        )
        self.assertIsNone(
            _session_type({"session_type": "Practice", "session_name": "Day 1"})
        )
        self.assertIsNone(_classification_position("RT"))
        self.assertEqual(_classification_position("2"), 2)
        self.assertEqual(_last_segment([79.507, 78.934, None]), "78.934")
        driver_rows = _database_driver_rows(
            {
                1: {"full_name": "Driver One", "name_acronym": "DUP"},
                2: {"full_name": "Driver Two", "name_acronym": "DUP"},
            }
        )
        self.assertEqual(len({row[2] for row in driver_rows}), 2)

    def test_other_seasons_are_not_available(self):
        response = self.client.get("/api/v1/seasons/2025/grand-prix")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"]["code"], "season_not_found")

    def test_session_results_are_ordered_by_position(self):
        with self.app.app_context():
            database = get_db()
            database.execute(
                """
                INSERT INTO grand_prix (id, season, round, name)
                VALUES ('australian-gp-2026', 2026, 1, 'Australian Grand Prix')
                """
            )
            database.execute(
                """
                INSERT INTO sessions (id, grand_prix_id, session_type)
                VALUES ('australian-gp-race-2026', 'australian-gp-2026', 'race')
                """
            )
            database.executemany(
                """
                INSERT INTO drivers (id, driver_number, code, name)
                VALUES (?, ?, ?, ?)
                """,
                [
                    ("driver-one", 1, "ONE", "Driver One"),
                    ("driver-two", 2, "TWO", "Driver Two"),
                ],
            )
            database.executemany(
                """
                INSERT INTO results (session_id, position, driver_id)
                VALUES ('australian-gp-race-2026', ?, ?)
                """,
                [(2, "driver-two"), (1, "driver-one")],
            )
            database.commit()

        response = self.client.get(
            "/api/v1/sessions/australian-gp-race-2026/results"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [result["position"] for result in response.json["data"]],
            [1, 2],
        )
        self.assertEqual(
            response.json["data"][0]["driver_name"],
            "Driver One",
        )

    def test_unclassified_session_results_are_included_after_positioned_results(self):
        with self.app.app_context():
            database = get_db()
            database.execute(
                """
                INSERT INTO grand_prix (id, season, round, name)
                VALUES ('unclassified-gp-2026', 2026, 1, 'Unclassified GP')
                """
            )
            database.execute(
                """
                INSERT INTO sessions (id, grand_prix_id, session_type)
                VALUES ('unclassified-race-2026', 'unclassified-gp-2026', 'race')
                """
            )
            database.executemany(
                """
                INSERT INTO drivers (id, driver_number, code, name)
                VALUES (?, ?, ?, ?)
                """,
                [
                    ("classified-driver", 1, "ONE", "Classified Driver"),
                    ("dnf-driver", 2, "TWO", "DNF Driver"),
                ],
            )
            database.executemany(
                """
                INSERT INTO results (session_id, position, driver_id, status)
                VALUES ('unclassified-race-2026', ?, ?, ?)
                """,
                [
                    (1, "classified-driver", "Finished"),
                    (None, "dnf-driver", "DNF"),
                ],
            )
            database.commit()

        response = self.client.get(
            "/api/v1/sessions/unclassified-race-2026/results"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [result["position"] for result in response.json["data"]],
            [1, None],
        )
        self.assertEqual(response.json["data"][1]["status"], "DNF")

    def test_grand_prix_sessions_are_returned(self):
        with self.app.app_context():
            database = get_db()
            database.execute(
                """
                INSERT INTO grand_prix (id, season, round, name)
                VALUES ('australian-gp-2026', 2026, 1, 'Australian Grand Prix')
                """
            )
            database.execute(
                """
                INSERT INTO sessions (id, grand_prix_id, session_type)
                VALUES ('australian-gp-practice-1', 'australian-gp-2026', 'practice_1')
                """
            )
            database.commit()

        response = self.client.get(
            "/api/v1/grand-prix/australian-gp-2026/sessions"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["data"][0]["session_type"], "practice_1")

    def test_driver_profile_contains_team_and_all_session_positions(self):
        with self.app.app_context():
            database = get_db()
            database.execute(
                """
                INSERT INTO grand_prix (id, season, round, name)
                VALUES ('australian-gp-2026', 2026, 1, 'Australian Grand Prix')
                """
            )
            database.execute(
                """
                INSERT INTO drivers (id, driver_number, code, name)
                VALUES ('driver-one', 1, 'ONE', 'Driver One')
                """
            )
            database.executemany(
                """
                INSERT INTO sessions (id, grand_prix_id, session_type)
                VALUES (?, 'australian-gp-2026', ?)
                """,
                [
                    ("australian-gp-race", "race"),
                    ("australian-gp-qualifying", "qualifying"),
                    ("australian-gp-practice-1", "practice_1"),
                ],
            )
            database.executemany(
                """
                INSERT INTO results (session_id, position, driver_id, team_name)
                VALUES (?, 1, 'driver-one', 'Example Racing')
                """,
                [
                    ("australian-gp-race",),
                    ("australian-gp-qualifying",),
                    ("australian-gp-practice-1",),
                ],
            )
            database.commit()

        response = self.client.get("/api/v1/drivers/driver-one")

        self.assertEqual(response.status_code, 200)
        profile = response.json["data"]
        self.assertEqual(profile["driver"]["name"], "Driver One")
        self.assertEqual(
            {result["session_type"] for result in profile["results"]},
            {"race", "qualifying", "practice_1"},
        )
        self.assertTrue(
            all(result["team_name"] == "Example Racing" for result in profile["results"])
        )

    def test_unknown_session_returns_not_found_error(self):
        response = self.client.get("/api/v1/sessions/unknown/results")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"]["code"], "not_found")


if __name__ == "__main__":
    unittest.main()
