import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities_patch = patch.dict(
            activities,
            {"Test Activity": {"participants": ["student+test@example.com", "other@example.com", "student+test@example.com"]}},
            clear=True,
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_all_entries_for_participant(self):
        response = self.client.delete(
            "/activities/Test%20Activity/signup",
            params={"email": "student+test@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Test Activity"]["participants"], ["other@example.com"])
        self.assertEqual(self.client.get("/activities").json()["Test Activity"]["participants"], ["other@example.com"])

    def test_unknown_activity_returns_not_found(self):
        response = self.client.delete("/activities/Missing/signup", params={"email": "other@example.com"})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unknown_participant_returns_not_found_without_changes(self):
        response = self.client.delete("/activities/Test%20Activity/signup", params={"email": "missing@example.com"})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Student not signed up for this activity")
        self.assertEqual(len(activities["Test Activity"]["participants"]), 3)


if __name__ == "__main__":
    unittest.main()
