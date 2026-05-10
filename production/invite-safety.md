# Invite Safety

Invites should be safe to inspect and retry.

Minimum rules:

- store token hashes, not raw invite tokens
- expire invites
- support explicit revocation
- record acceptance with user id and organization id
- activate the matching organization seat only after the invite is accepted
- deny expired and revoked invites
- audit every acceptance and denial
