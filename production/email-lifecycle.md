# Email Lifecycle

Email intent should be recorded separately from provider delivery.

Useful event states:

- queued
- sent
- suppressed

Useful event kinds:

- invite
- verification
- password reset

Suppression reasons should be explicit so operators can distinguish user
preference, duplicate request, local policy, and invalid recipient states.
