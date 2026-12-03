import src.app as app_module


def test_root_redirects_to_static_index(api_client):
    response = api_client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_data(api_client):
    response = api_client.get("/activities")

    assert response.status_code == 200
    assert response.json() == app_module.activities


def test_signup_adds_participant(api_client):
    response = api_client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up new@example.com for Test Activity"
    }
    assert app_module.activities["Test Activity"]["participants"] == [
        "student+test@example.com",
        "other@example.com",
        "student+test@example.com",
        "new@example.com",
    ]


def test_signup_for_unknown_activity_returns_not_found(api_client):
    response = api_client.post(
        "/activities/Missing/signup",
        params={"email": "new@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_duplicate_signup_returns_bad_request_without_changes(api_client):
    response = api_client.post(
        "/activities/Test%20Activity/signup",
        params={"email": "student+test@example.com"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert app_module.activities["Test Activity"]["participants"] == [
        "student+test@example.com",
        "other@example.com",
        "student+test@example.com",
    ]
