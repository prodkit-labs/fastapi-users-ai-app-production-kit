# Deployment

Use the fixture app as a contract for production deployment:

- keep auth, organization seats, and feature scopes in a durable store
- store invite token hashes, not raw tokens
- separate email intent from delivery provider callbacks
- make audit events append-only
- reject suspended and removed seats before calling model or retrieval tools
