# Seat Lifecycle

Useful seat states:

- invited
- active
- suspended
- removed

Only active seats should receive AI feature access. Suspended and removed seats
should be denied before model, retrieval, export, billing, or admin features are
called.
