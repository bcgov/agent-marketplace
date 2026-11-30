# Governed MCP Runtime Contract (Later Phase)

This is a forward-compatibility contract only. The registry-first release MUST NOT expose
MCP server endpoints, registrations or runtime calls. Registry-only mode can advertise
`proxy_pass_url` values and does not itself govern direct connections, so server registration
and retrieval must be explicitly denied before the gateway phase.

When a separate release enables the gateway:

- The caller is authenticated as a valid Government of BC credential and each call is
  authorized against the caller's current roles.
- Only a published, approved and non-quarantined MCP server listing is routable.
- The server owner and allowed roles are visible to users before connection.
- A denied call does not reach the server.
- Every call and denial records the user, client, server/revision, requested tool, time and
  outcome without logging sensitive payload data beyond the approved audit policy.
- Quarantine stops calls within five minutes and cannot be bypassed by direct server routing
  from managed clients.
- Gateway enablement is release-gated on authorization, denial, audit, bypass and quarantine
  tests.

The concrete protocol details, credentials, rate limits and data-retention policy are deferred
to the gateway phase; no client or user can interpret this document as permission to use an
unmanaged MCP endpoint.
