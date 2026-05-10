import pytest

from prodkit_ai_auth.service import AiAuthService


def test_seat_states_are_present() -> None:
    service = AiAuthService()
    org = service.list_organizations()[0]

    states = {seat.state for seat in org.seats}
    assert {"active", "invited", "suspended", "removed"} <= states


def test_invite_acceptance_and_denials() -> None:
    service = AiAuthService()

    accepted = service.accept_invite("invite-pending", "user-invited")
    assert accepted.state == "accepted"
    assert accepted.accepted_by_user_id == "user-invited"
    org = service.list_organizations()[0]
    activated = next(seat for seat in org.seats if seat.user_id == "user-invited")
    assert activated.state == "active"
    assert "chat" in activated.scopes

    with pytest.raises(ValueError):
        service.accept_invite("invite-expired", "user-invited")

    with pytest.raises(ValueError):
        service.accept_invite("invite-revoked", "user-invited")


def test_email_lifecycle_has_sent_and_suppressed_events() -> None:
    service = AiAuthService()
    states = {event.state for event in service.list_email_events()}
    kinds = {event.kind for event in service.list_email_events()}

    assert {"sent", "suppressed"} <= states
    assert {"invite", "verification", "password_reset"} <= kinds


def test_handoff_allows_active_scope_and_denies_other_seats() -> None:
    service = AiAuthService()

    allowed = service.decide_handoff(
        user_id="user-owner",
        organization_id="org-acme",
        feature="chat",
    )
    assert allowed.allowed is True

    suspended = service.decide_handoff(
        user_id="user-suspended",
        organization_id="org-acme",
        feature="chat",
    )
    assert suspended.allowed is False
    assert suspended.reason == "seat is suspended"

    missing_scope = service.decide_handoff(
        user_id="user-analyst",
        organization_id="org-acme",
        feature="admin",
    )
    assert missing_scope.allowed is False
    assert missing_scope.reason == "feature scope missing"


def test_audit_events_include_invite_and_scope_decisions() -> None:
    service = AiAuthService()
    service.accept_invite("invite-pending", "user-invited")
    service.decide_handoff(
        user_id="user-suspended",
        organization_id="org-acme",
        feature="chat",
    )

    actions = {event.action for event in service.audit_events}
    assert {"invite.accept", "auth.handoff"} <= actions
