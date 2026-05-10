from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from prodkit_ai_auth import __version__
from prodkit_ai_auth.fixtures import load_audit_events, load_handoff_report
from prodkit_ai_auth.models import HandoffRequest
from prodkit_ai_auth.service import AiAuthService

app = FastAPI(title="AI App Auth Handoff Production Kit", version=__version__)
service = AiAuthService()


class AcceptInviteRequest(BaseModel):
    user_id: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.get("/users")
def list_users() -> list[dict[str, object]]:
    return [user.model_dump() for user in service.list_users()]


@app.get("/organizations")
def list_organizations() -> list[dict[str, object]]:
    return [org.model_dump() for org in service.list_organizations()]


@app.get("/invites")
def list_invites() -> list[dict[str, object]]:
    return [invite.model_dump() for invite in service.list_invites()]


@app.post("/invites/{invite_id}/accept")
def accept_invite(invite_id: str, request: AcceptInviteRequest) -> dict[str, object]:
    try:
        return service.accept_invite(invite_id, request.user_id).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/email-events")
def list_email_events() -> list[dict[str, object]]:
    return [event.model_dump() for event in service.list_email_events()]


@app.post("/auth/handoff")
def auth_handoff(request: HandoffRequest) -> dict[str, object]:
    try:
        return service.decide_handoff(
            user_id=request.user_id,
            organization_id=request.organization_id,
            feature=request.feature,
        ).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/auth/handoff-report")
def handoff_report() -> dict[str, object]:
    return load_handoff_report()


@app.get("/audit-events")
def audit_events() -> list[dict[str, object]]:
    return [event.model_dump() for event in service.audit_events] or load_audit_events()
