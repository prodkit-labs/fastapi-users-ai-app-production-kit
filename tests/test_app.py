from fastapi.testclient import TestClient

from prodkit_ai_auth.app import app


def test_api_lists_orgs_and_invites() -> None:
    client = TestClient(app)

    users = client.get("/users")
    assert users.status_code == 200
    assert users.json()[0]["user_id"]

    orgs = client.get("/organizations")
    assert orgs.status_code == 200
    assert orgs.json()[0]["seats"]

    invites = client.get("/invites")
    assert invites.status_code == 200
    assert {invite["state"] for invite in invites.json()} >= {
        "pending",
        "accepted",
        "expired",
        "revoked",
    }


def test_api_accepts_invite_and_denies_expired_invite() -> None:
    client = TestClient(app)

    accepted = client.post(
        "/invites/invite-pending/accept",
        json={"user_id": "user-invited"},
    )
    assert accepted.status_code == 200
    assert accepted.json()["state"] == "accepted"

    orgs = client.get("/organizations")
    invited_seat = next(
        seat
        for seat in orgs.json()[0]["seats"]
        if seat["user_id"] == "user-invited"
    )
    assert invited_seat["state"] == "active"

    expired = client.post(
        "/invites/invite-expired/accept",
        json={"user_id": "user-invited"},
    )
    assert expired.status_code == 409


def test_api_handoff_and_reports() -> None:
    client = TestClient(app)

    decision = client.post(
        "/auth/handoff",
        json={
            "user_id": "user-owner",
            "organization_id": "org-acme",
            "feature": "chat",
        },
    )
    assert decision.status_code == 200
    assert decision.json()["allowed"] is True

    report = client.get("/auth/handoff-report")
    assert report.status_code == 200
    assert report.json()["denied"] == 2

    email_events = client.get("/email-events")
    assert email_events.status_code == 200
    assert any(event["state"] == "suppressed" for event in email_events.json())

    audit_events = client.get("/audit-events")
    assert audit_events.status_code == 200
    assert audit_events.json()
