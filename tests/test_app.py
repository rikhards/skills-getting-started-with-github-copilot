import pytest

from src.app import activities


def test_get_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert data["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]


def test_signup_for_activity(client):
    response = client.post(
        "/activities/Soccer%20Club/signup",
        params={"email": "new-student@mergington.edu"},
    )

    assert response.status_code == 200
    assert "new-student@mergington.edu" in activities["Soccer Club"]["participants"]


def test_signup_rejects_duplicate_registration(client):
    email = "michael@mergington.edu"

    response = client.post(
        "/activities/Soccer%20Club/signup",
        params={"email": email},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for an activity"


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "unknown-activity@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_rejects_full_activity(client):
    activities["Chess Club"]["max_participants"] = 2

    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "waitlist@mergington.edu"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"


def test_unregister_participant(client):
    email = "michael@mergington.edu"

    response = client.delete(
        "/activities/Chess%20Club/unregister",
        params={"email": email},
    )

    assert response.status_code == 200
    assert email not in activities["Chess Club"]["participants"]


@pytest.mark.parametrize(
    ("activity_name", "email", "detail"),
    [
        ("Unknown Club", "unknown@mergington.edu", "Activity not found"),
        ("Soccer Club", "unknown@mergington.edu", "Student is not registered for this activity"),
    ],
)
def test_unregister_rejects_invalid_request(client, activity_name, email, detail):
    response = client.delete(
        f"/activities/{activity_name.replace(' ', '%20')}/unregister",
        params={"email": email},
    )

    assert response.status_code in (400, 404)
    assert response.json()["detail"] == detail
