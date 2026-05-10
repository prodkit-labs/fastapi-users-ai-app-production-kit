# Seat Lifecycle

Useful seat states:

- invited
- active
- suspended
- removed

Only active seats should receive AI feature access. Suspended and removed seats
should be denied before model, retrieval, export, billing, or admin features are
called.

When an invite is accepted, activate the matching invited seat or create a new
active seat with the accepted role. Do not grant scopes while an invite is still
pending.
