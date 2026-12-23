import tempfile
import unittest
from pathlib import Path

from app import create_app


class F1ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.comments_db_path = Path(self.temp_dir.name) / "comments.db"
        self.app = create_app(
            {
                "TESTING": True,
                "COMMENTS_DATABASE_PATH": str(self.comments_db_path),
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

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

    def test_2026_grand_prix_collection_is_populated_from_f1_db(self):
        response = self.client.get("/api/v1/seasons/2026/grand-prix")

        self.assertEqual(response.status_code, 200)
        data = response.json["data"]
        self.assertEqual(len(data), 23)
        self.assertEqual(data[0]["round"], 1)
        self.assertEqual(data[0]["season"], 2026)
        self.assertEqual(data[0]["name"], "Australian Grand Prix")

    def test_other_seasons_are_not_available(self):
        response = self.client.get("/api/v1/seasons/2025/grand-prix")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"]["code"], "season_not_found")

    def test_grand_prix_sessions_are_returned(self):
        gp_id = self.client.get("/api/v1/seasons/2026/grand-prix").json["data"][0]["id"]
        response = self.client.get(f"/api/v1/grand-prix/{gp_id}/sessions")

        self.assertEqual(response.status_code, 200)
        session_types = {session["session_type"] for session in response.json["data"]}
        self.assertTrue(
            {"practice_1", "practice_2", "practice_3", "qualifying", "race"}.issubset(
                session_types
            )
        )

    def test_race_session_results_are_ordered_by_position(self):
        gp_id = self.client.get("/api/v1/seasons/2026/grand-prix").json["data"][0]["id"]
        sessions = self.client.get(f"/api/v1/grand-prix/{gp_id}/sessions").json["data"]
        race_session = next(s for s in sessions if s["session_type"] == "race")

        response = self.client.get(f"/api/v1/sessions/{race_session['id']}/results")

        self.assertEqual(response.status_code, 200)
        results = response.json["data"]
        self.assertGreater(len(results), 0)
        positioned = [r["position"] for r in results if r["position"] is not None]
        self.assertEqual(positioned, sorted(positioned))
        self.assertEqual(results[0]["position"], 1)
        self.assertIsNotNone(results[0]["driver_name"])
        self.assertIsNotNone(results[0]["team_name"])

    def test_unclassified_session_results_are_included_after_positioned_results(self):
        gp_id = self.client.get("/api/v1/seasons/2026/grand-prix").json["data"][0]["id"]
        sessions = self.client.get(f"/api/v1/grand-prix/{gp_id}/sessions").json["data"]
        race_session = next(s for s in sessions if s["session_type"] == "race")

        results = self.client.get(f"/api/v1/sessions/{race_session['id']}/results").json["data"]
        positions = [r["position"] for r in results]
        self.assertIn(None, positions)
        first_none = positions.index(None)
        self.assertTrue(all(pos is None for pos in positions[first_none:]))

    def test_drivers_list_returns_2026_drivers(self):
        response = self.client.get("/api/v1/drivers")

        self.assertEqual(response.status_code, 200)
        drivers = response.json["data"]
        self.assertGreater(len(drivers), 20)
        self.assertTrue(any(driver["id"] == "russell" for driver in drivers))

    def test_driver_profile_contains_team_and_all_session_types(self):
        response = self.client.get("/api/v1/drivers/russell")

        self.assertEqual(response.status_code, 200)
        profile = response.json["data"]
        self.assertEqual(profile["driver"]["id"], "russell")
        session_types = {result["session_type"] for result in profile["results"]}
        self.assertTrue(
            {
                "practice_1",
                "practice_2",
                "practice_3",
                "qualifying",
                "sprint_qualifying",
                "sprint",
                "race",
            }.issubset(session_types)
        )
        self.assertTrue(all(result["team_name"] for result in profile["results"]))

    def test_drivers_career_stats_returns_2026_drivers(self):
        response = self.client.get("/api/v1/drivers/career-stats")

        self.assertEqual(response.status_code, 200)
        stats = response.json["data"]
        self.assertGreater(len(stats), 20)
        hamilton = next(driver for driver in stats if driver["id"] == "hamilton")
        self.assertEqual(hamilton["poles"], 105)
        self.assertEqual(hamilton["podiums"], 209)
        self.assertEqual(hamilton["titles"], 7)

    def test_driver_career_stats_returns_single_driver_and_404_for_unknown(self):
        response = self.client.get("/api/v1/drivers/verstappen/career-stats")

        self.assertEqual(response.status_code, 200)
        data = response.json["data"]
        self.assertEqual(data["id"], "verstappen")
        self.assertIn("poles", data)
        self.assertIn("podiums", data)
        self.assertIn("titles", data)

        missing = self.client.get("/api/v1/drivers/unknown-driver/career-stats")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json["error"]["code"], "not_found")

    def test_teams_list_returns_2026_teams_with_drivers_and_managers(self):
        response = self.client.get("/api/v1/teams")

        self.assertEqual(response.status_code, 200)
        teams = response.json["data"]
        self.assertEqual(len(teams), 11)
        mercedes = next(team for team in teams if team["id"] == "mercedes")
        self.assertEqual(mercedes["constructors_titles"], 9)
        self.assertIn(2026, mercedes["title_years"])
        self.assertTrue(any(d["id"] == "russell" for d in mercedes["drivers"]))
        self.assertTrue(
            any(m["full_name"] == "Toto Wolff" for m in mercedes["managers"])
        )

    def test_team_detail_and_championships_return_history_and_404_for_unknown(self):
        detail = self.client.get("/api/v1/teams/ferrari")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json["data"]["constructors_titles"], 16)
        self.assertGreater(len(detail.json["data"]["championship_history"]), 0)

        championships = self.client.get("/api/v1/teams/ferrari/championships")
        self.assertEqual(championships.status_code, 200)
        self.assertEqual(championships.json["data"]["team_id"], "ferrari")
        self.assertEqual(championships.json["data"]["constructors_titles"], 16)
        self.assertGreater(len(championships.json["data"]["history"]), 0)

        missing = self.client.get("/api/v1/teams/unknown-team")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json["error"]["code"], "not_found")

        missing_champ = self.client.get("/api/v1/teams/unknown-team/championships")
        self.assertEqual(missing_champ.status_code, 404)
        self.assertEqual(missing_champ.json["error"]["code"], "not_found")

    def test_unknown_session_returns_not_found_error(self):
        response = self.client.get("/api/v1/sessions/unknown/results")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"]["code"], "not_found")

    def test_season_comments_create_and_list_without_auth(self):
        initial = self.client.get("/api/v1/comments")
        self.assertEqual(initial.status_code, 200)
        self.assertEqual(initial.json, {"data": []})

        first = self.client.post(
            "/api/v1/comments",
            json={"display_name": "  Ahmet  ", "comment": "  Harika bir sezon oldu!  "},
            headers={"Origin": "http://localhost:5173"},
        )
        self.assertEqual(first.status_code, 201)
        self.assertIn("POST", first.headers["Access-Control-Allow-Methods"])
        first_data = first.json["data"]
        self.assertEqual(first_data["season"], 2026)
        self.assertEqual(first_data["display_name"], "Ahmet")
        self.assertEqual(first_data["comment"], "Harika bir sezon oldu!")
        self.assertTrue(first_data["created_at"].endswith("Z"))

        second = self.client.post(
            "/api/v1/comments",
            json={"display_name": "Zeynep", "comment": "Mercedes çok güçlüydü."},
        )
        self.assertEqual(second.status_code, 201)

        listed = self.client.get("/api/v1/comments")
        self.assertEqual(listed.status_code, 200)
        items = listed.json["data"]
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["display_name"], "Zeynep")
        self.assertEqual(items[1]["display_name"], "Ahmet")
        self.assertTrue(self.comments_db_path.exists())

    def test_season_comments_validation(self):
        empty_name = self.client.post(
            "/api/v1/comments",
            json={"display_name": "   ", "comment": "Yorum"},
        )
        self.assertEqual(empty_name.status_code, 400)
        self.assertEqual(empty_name.json["error"]["code"], "validation_error")

        empty_comment = self.client.post(
            "/api/v1/comments",
            json={"display_name": "Can", "comment": ""},
        )
        self.assertEqual(empty_comment.status_code, 400)

        invalid_body = self.client.post(
            "/api/v1/comments",
            data="not json",
            content_type="text/plain",
        )
        self.assertEqual(invalid_body.status_code, 400)


if __name__ == "__main__":
    unittest.main()
