from __future__ import annotations

from fastapi.testclient import TestClient

from prodkit_ai_auth.app import app


def main() -> None:
    client = TestClient(app)

    health = client.get("/health")
    health.raise_for_status()
    print("health:", health.json())

    users = client.get("/users")
    users.raise_for_status()
    print("users:", [user["user_id"] for user in users.json()])

    organizations = client.get("/organizations")
    organizations.raise_for_status()
    print("organization:", organizations.json()[0]["organization_id"])

    accepted = client.post(
        "/invites/invite-pending/accept",
        json={"user_id": "user-invited"},
    )
    accepted.raise_for_status()
    print("accepted invite:", accepted.json())

    allowed = client.post(
        "/auth/handoff",
        json={
            "user_id": "user-owner",
            "organization_id": "org-acme",
            "feature": "chat",
        },
    )
    allowed.raise_for_status()
    print("allowed handoff:", allowed.json())

    denied = client.post(
        "/auth/handoff",
        json={
            "user_id": "user-suspended",
            "organization_id": "org-acme",
            "feature": "chat",
        },
    )
    denied.raise_for_status()
    print("denied handoff:", denied.json())

    report = client.get("/auth/handoff-report")
    report.raise_for_status()
    print("handoff report:", report.json())


if __name__ == "__main__":
    main()
