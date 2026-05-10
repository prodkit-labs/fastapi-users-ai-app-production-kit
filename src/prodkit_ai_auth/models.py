from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SeatState = Literal["active", "invited", "suspended", "removed"]
InviteState = Literal["pending", "accepted", "expired", "revoked"]
EmailKind = Literal["invite", "verification", "password_reset"]
EmailState = Literal["queued", "sent", "suppressed"]


class User(BaseModel):
    user_id: str
    email: str
    display_name: str
    verified: bool


class Seat(BaseModel):
    user_id: str
    role: str
    state: SeatState
    scopes: list[str] = Field(default_factory=list)


class Organization(BaseModel):
    organization_id: str
    name: str
    plan: str
    seats: list[Seat]


class Invite(BaseModel):
    invite_id: str
    organization_id: str
    email: str
    role: str
    token_hash: str
    state: InviteState
    expires_at: str
    accepted_by_user_id: str | None = None
    reason: str | None = None


class EmailEvent(BaseModel):
    email_event_id: str
    kind: EmailKind
    state: EmailState
    to_email: str
    organization_id: str | None = None
    invite_id: str | None = None
    reason: str | None = None


class HandoffRequest(BaseModel):
    user_id: str
    organization_id: str
    feature: str


class HandoffDecision(BaseModel):
    user_id: str
    organization_id: str
    feature: str
    seat_state: SeatState | None
    scopes: list[str] = Field(default_factory=list)
    allowed: bool
    reason: str


class AuditEvent(BaseModel):
    event_id: str
    actor_id: str
    subject_user_id: str | None
    organization_id: str | None
    action: str
    outcome: str
    reason: str
    timestamp: str
