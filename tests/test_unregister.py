import src.app as app_module


def test_unregister_removes_all_entries_for_participant(api_client):
    response = api_client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "student+test@example.com"},
    )

    assert response.status_code == 200
    assert app_module.activities["Test Activity"]["participants"] == ["other@example.com"]
    assert api_client.get("/activities").json()["Test Activity"]["participants"] == [
        "other@example.com"
    ]


def test_unknown_activity_returns_not_found(api_client):
    response = api_client.delete(
        "/activities/Missing/signup",
        params={"email": "other@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unknown_participant_returns_not_found_without_changes(api_client):
    response = api_client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": "missing@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student not signed up for this activity"
    assert len(app_module.activities["Test Activity"]["participants"]) == 3
