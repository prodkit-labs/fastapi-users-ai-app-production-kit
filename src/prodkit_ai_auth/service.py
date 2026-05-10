from __future__ import annotations

from itertools import count

from prodkit_ai_auth.fixtures import (
    load_email_events,
    load_invites,
    load_organizations,
    load_users,
)
from prodkit_ai_auth.models import (
    AuditEvent,
    EmailEvent,
    HandoffDecision,
    Invite,
    Organization,
    Seat,
    User,
)


class AiAuthService:
    def __init__(self) -> None:
        self.users = {user.user_id: user for user in load_users()}
        self.organizations = {
            org.organization_id: org for org in load_organizations()
        }
        self.invites = {invite.invite_id: invite for invite in load_invites()}
        self.email_events = load_email_events()
        self._counter = count(1)
        self.audit_events: list[AuditEvent] = []

    def list_users(self) -> list[User]:
        return list(self.users.values())

    def list_organizations(self) -> list[Organization]:
        return list(self.organizations.values())

    def list_invites(self) -> list[Invite]:
        return list(self.invites.values())

    def list_email_events(self) -> list[EmailEvent]:
        return self.email_events

    def accept_invite(self, invite_id: str, user_id: str) -> Invite:
        if invite_id not in self.invites:
            raise KeyError(f"Unknown invite: {invite_id}")
        if user_id not in self.users:
            raise KeyError(f"Unknown user: {user_id}")

        invite = self.invites[invite_id]
        if invite.state != "pending":
            self._record_event(
                actor_id=user_id,
                subject_user_id=user_id,
                organization_id=invite.organization_id,
                action="invite.accept",
                outcome="denied",
                reason=f"invite is {invite.state}",
            )
            raise ValueError(f"Invite cannot be accepted because it is {invite.state}")

        accepted = invite.model_copy(
            update={"state": "accepted", "accepted_by_user_id": user_id}
        )
        self.invites[invite_id] = accepted
        self._activate_invited_seat(
            organization_id=invite.organization_id,
            user_id=user_id,
            role=invite.role,
        )
        self._record_event(
            actor_id=user_id,
            subject_user_id=user_id,
            organization_id=invite.organization_id,
            action="invite.accept",
            outcome="accepted",
            reason="pending invite accepted",
        )
        return accepted

    def decide_handoff(
        self,
        *,
        user_id: str,
        organization_id: str,
        feature: str,
    ) -> HandoffDecision:
        org = self.organizations.get(organization_id)
        if org is None:
            raise KeyError(f"Unknown organization: {organization_id}")
        if user_id not in self.users:
            raise KeyError(f"Unknown user: {user_id}")

        seat = self._find_seat(org, user_id)
        if seat is None:
            decision = HandoffDecision(
                user_id=user_id,
                organization_id=organization_id,
                feature=feature,
                seat_state=None,
                scopes=[],
                allowed=False,
                reason="user has no seat in organization",
            )
        elif seat.state != "active":
            decision = HandoffDecision(
                user_id=user_id,
                organization_id=organization_id,
                feature=feature,
                seat_state=seat.state,
                scopes=seat.scopes,
                allowed=False,
                reason=f"seat is {seat.state}",
            )
        elif feature not in seat.scopes:
            decision = HandoffDecision(
                user_id=user_id,
                organization_id=organization_id,
                feature=feature,
                seat_state=seat.state,
                scopes=seat.scopes,
                allowed=False,
                reason="feature scope missing",
            )
        else:
            decision = HandoffDecision(
                user_id=user_id,
                organization_id=organization_id,
                feature=feature,
                seat_state=seat.state,
                scopes=seat.scopes,
                allowed=True,
                reason="active seat has feature scope",
            )

        self._record_event(
            actor_id=user_id,
            subject_user_id=user_id,
            organization_id=organization_id,
            action="auth.handoff",
            outcome="allowed" if decision.allowed else "denied",
            reason=decision.reason,
        )
        return decision

    def build_handoff_report(self) -> list[HandoffDecision]:
        return [
            self.decide_handoff(
                user_id="user-owner",
                organization_id="org-acme",
                feature="chat",
            ),
            self.decide_handoff(
                user_id="user-suspended",
                organization_id="org-acme",
                feature="chat",
            ),
            self.decide_handoff(
                user_id="user-analyst",
                organization_id="org-acme",
                feature="admin",
            ),
        ]

    def _find_seat(self, org: Organization, user_id: str) -> Seat | None:
        return next((seat for seat in org.seats if seat.user_id == user_id), None)

    def _activate_invited_seat(
        self,
        *,
        organization_id: str,
        user_id: str,
        role: str,
    ) -> None:
        org = self.organizations[organization_id]
        updated_seats: list[Seat] = []
        found = False
        for seat in org.seats:
            if seat.user_id == user_id and seat.state == "invited":
                updated_seats.append(
                    seat.model_copy(
                        update={
                            "role": role,
                            "state": "active",
                            "scopes": ["chat"],
                        }
                    )
                )
                found = True
            else:
                updated_seats.append(seat)
        if not found:
            updated_seats.append(
                Seat(
                    user_id=user_id,
                    role=role,
                    state="active",
                    scopes=["chat"],
                )
            )
        self.organizations[organization_id] = org.model_copy(
            update={"seats": updated_seats}
        )

    def _record_event(
        self,
        *,
        actor_id: str,
        subject_user_id: str | None,
        organization_id: str | None,
        action: str,
        outcome: str,
        reason: str,
    ) -> None:
        event_number = next(self._counter)
        self.audit_events.append(
            AuditEvent(
                event_id=f"evt-{event_number:04d}",
                actor_id=actor_id,
                subject_user_id=subject_user_id,
                organization_id=organization_id,
                action=action,
                outcome=outcome,
                reason=reason,
                timestamp=f"2026-05-10T00:00:{event_number:02d}Z",
            )
        )
