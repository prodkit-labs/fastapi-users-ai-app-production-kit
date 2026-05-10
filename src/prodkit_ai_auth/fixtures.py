from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from prodkit_ai_auth.models import (
    AuditEvent,
    EmailEvent,
    HandoffDecision,
    Invite,
    Organization,
    User,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = REPO_ROOT / "examples" / "fixtures"


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def load_users() -> list[User]:
    return [
        User.model_validate(item)
        for item in read_json(FIXTURE_ROOT / "users.json")
    ]


def load_organizations() -> list[Organization]:
    return [
        Organization.model_validate(item)
        for item in read_json(FIXTURE_ROOT / "organizations.json")
    ]


def load_invites() -> list[Invite]:
    return [
        Invite.model_validate(item)
        for item in read_json(FIXTURE_ROOT / "invites.json")
    ]


def load_email_events() -> list[EmailEvent]:
    return [
        EmailEvent.model_validate(item)
        for item in read_json(FIXTURE_ROOT / "email-events.json")
    ]


def write_handoff_report(decisions: list[HandoffDecision]) -> None:
    payload = {
        "decision_count": len(decisions),
        "allowed": sum(1 for decision in decisions if decision.allowed),
        "denied": sum(1 for decision in decisions if not decision.allowed),
        "decisions": [decision.model_dump() for decision in decisions],
    }
    write_json(FIXTURE_ROOT / "auth-handoff-report.json", payload)


def write_audit_events(events: list[AuditEvent]) -> None:
    lines = [event.model_dump_json() for event in events]
    (FIXTURE_ROOT / "audit-events.jsonl").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def load_audit_events() -> list[dict[str, Any]]:
    path = FIXTURE_ROOT / "audit-events.jsonl"
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line
    ]


def load_handoff_report() -> dict[str, Any]:
    return read_json(FIXTURE_ROOT / "auth-handoff-report.json")
