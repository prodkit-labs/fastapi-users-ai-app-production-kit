# Troubleshooting

## A User Authenticates But Cannot Use A Feature

Check the organization id, seat state, and feature scope in the handoff
decision.

## An Invite Cannot Be Accepted

Inspect the invite state. Expired, accepted, and revoked invites should be
denied with a clear reason.

## Email Was Not Sent

Inspect `/email-events` and check whether the event is queued, sent, or
suppressed.
