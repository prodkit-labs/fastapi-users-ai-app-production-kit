# fastapi-users-ai-app-production-kit

Local-first AI app auth handoff kit for teams that need organization seats,
invite lifecycle, email lifecycle, scoped AI feature access, and audit events
around an existing FastAPI authentication setup.

This repo does not replace FastAPI Users. It provides a runnable contract for
the objects that usually surround authentication when an AI product adds team
access and feature scopes.

## What It Includes

- fixture users and organizations
- active, invited, suspended, and removed seat states
- invite lifecycle with hashed tokens and expiry/revocation states
- accepted invites activate the matching organization seat in the local fixture
- email lifecycle records for invite, verification, password reset, and
  suppressed delivery
- AI feature-scope handoff checks
- structured audit events
- FastAPI endpoints, local demo, tests, CI, and production docs

## Quickstart

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
python examples/local-only-demo/demo_client.py
```

Run the API locally:

```bash
uvicorn prodkit_ai_auth.app:app --reload
```

Try fixture endpoints:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/users
curl http://127.0.0.1:8000/organizations
curl http://127.0.0.1:8000/invites
curl -X POST http://127.0.0.1:8000/auth/handoff \
  -H 'content-type: application/json' \
  -d '{"user_id":"user-owner","organization_id":"org-acme","feature":"chat"}'
curl http://127.0.0.1:8000/auth/handoff-report
curl http://127.0.0.1:8000/audit-events
```

## Local Boundaries

- The quickstart does not send real email.
- Invite fixtures contain token hashes, not raw tokens.
- No OAuth client secrets, SSO tenant ids, or provider credentials are needed.
- Feature scopes are local fixtures, not a billing or identity-provider system.

## Production Docs

Start with [production/README.md](production/README.md).

Key pages:

- [auth handoff](production/auth-handoff.md)
- [deployment](production/deployment.md)
- [email lifecycle](production/email-lifecycle.md)
- [invite safety](production/invite-safety.md)
- [observability](production/observability.md)
- [seat lifecycle](production/seat-lifecycle.md)
- [troubleshooting](production/troubleshooting.md)

## License

MIT
