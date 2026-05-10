from __future__ import annotations

from prodkit_ai_auth.fixtures import write_audit_events, write_handoff_report
from prodkit_ai_auth.service import AiAuthService


def main() -> None:
    service = AiAuthService()
    service.accept_invite("invite-pending", "user-invited")
    decisions = service.build_handoff_report()
    write_handoff_report(decisions)
    write_audit_events(service.audit_events)
    print("Generated auth handoff report and audit events.")


if __name__ == "__main__":
    main()
