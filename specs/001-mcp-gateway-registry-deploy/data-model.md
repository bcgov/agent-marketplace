# Registry Domain Model

This is the product-neutral model for the registry pilot. Upstream product records may
represent these concepts differently. Any mapping must preserve the identity, revision,
admission and audit invariants below. Product-facing domain areas are called **Specialties**
in this repository's glossary; an upstream concept called a collection may back a Specialty.

## Entities

### Principal

A person or service identity authenticated by the Government of BC identity service.

- **subject**: Stable identifier from the identity provider.
- **credential issuer/type**: Evidence that the user has a valid Government of BC credential;
  IDIR is included, but is not the exclusive credential type.
- **roles/groups**: Effective reader, contributor, Specialty owner, security responder and
  platform administrator permissions.
- **status**: Active or disabled.

Authorization is checked on every human, agent and content-delivery path. Possession of a
valid credential grants access to the marketplace, not privileged actions by default.

### Extension

A named, reusable unit of agent customization, such as a skill, instruction, prompt or agent.

- **id and name**: Stable identity; names are unique in the registry.
- **type and description**: User-visible kind and purpose.
- **maintainer**: Responsible principal or group.
- **Specialty**: The domain group accountable for review and lifecycle.
- **supported clients**: AI tools with a verified installation path.
- **state**: Draft, pending, published, quarantined, revoked or retired.
- **current approved revision**: Pointer to an exact immutable Revision.

### Plugin

A curated, installable bundle of approved Extensions assembled for a specific workflow.

- **id, name and description**: Stable identity and user-facing purpose.
- **owner Specialty**: The domain group accountable for maintaining the bundle.
- **manifest revision and digest**: Exact version of the bundle definition.
- **included revisions**: Explicit Extension IDs and approved revision digests.
- **supported clients**: AI tools with a verified installation path.
- **state**: Draft, published, quarantined or retired.
- **scan results and approval**: Admission evidence for this exact manifest digest.

Installing a Plugin installs exactly its listed revisions as one action. It is not a new
approval path for its component Extensions.

### Revision

An immutable snapshot of Extension content or a Plugin manifest.

- **id and digest**: Stable revision identity and content fingerprint.
- **content/source reference**: Retrievable package or source location; delivery must verify
  the digest.
- **submitted by / submitted at**: Attribution for the contribution.
- **scan results**: Results from each required scanner for this exact digest.
- **approval**: Decision bound to this exact digest.
- **state**: Pending scan, blocked, awaiting review, approved, quarantined, rejected or retired.

An edit creates a new revision. Approval and scanner results never transfer to a different
digest.

### Submission

A contributor's request to add an Extension, publish a new Extension Revision or submit a
Plugin manifest Revision.

- **id, target type/id, revision id**: Identifies the Extension or Plugin change.
- **submitter and submitted time**: Attributable origin.
- **state and reason**: Current admission state and user-readable blockers.
- **target Specialty**: The group responsible for review.

State flow: `submitted -> scanning -> blocked | awaiting_review -> approved | rejected`.
Any content edit starts a new submission. A scanner failure or indeterminate result transitions
to `blocked`; it never becomes reviewable by default.

### Scan Result

One scanner's recorded assessment of one Revision.

- **revision digest**
- **scanner id and scanner/policy version**
- **completion time and outcome**: Pass, finding, failed, timed out or indeterminate.
- **findings**: Finding identifiers, severity and explanation.
- **blocking decision**: Whether policy prevents review or publication.
- **scanner mode and finding action**: `required` or `advisory`; `inform`, `notify` or `contain`.

The aggregate admission decision is fail-closed when a required scan is missing or unsuccessful.
At least one scanner is required. `inform` shows findings to the reviewer, `notify` also emits a
Notification Event to security responders, and `contain` automatically quarantines the
Revision. The default action is `notify`. Scanner configuration changes are attributable and
versioned.

### Approval

A review decision for one exact Revision digest.

- **reviewer principal**
- **revision digest**
- **decision and reason**
- **decision time**

The reviewer must have active owner permission for the target Specialty and must not be the
submitter. Publication must not occur until all required scans pass and approval is recorded.

### Specialty

A domain-owned grouping of Extensions, such as Security, Privacy, Architecture or Data
Architecture.

- **id, name and purpose**
- **owner group**: Government identity group responsible for review and lifecycle.
- **source group path**: Identity-service group following the convention
  `/registry/specialties/<slug>`; owners are members of its `owners` subgroup. Group attributes
  supply the display name and purpose.
- **members and membership source**
- **status**: `active`, `ownerless` or `retired`.

Specialties are provisioned and updated automatically from their source group:

| Group event | Resulting status | Effect |
|---|---|---|
| Group created | `active` | Specialty appears in browsing; owners can review and manage it. |
| Group renamed or attributes changed | unchanged | Name, display name and purpose follow the group. |
| Last owner removed (group still exists) | `ownerless` | Still browsable; submissions and approvals are held; operators are alerted. |
| Group deleted | `retired` | Hidden from browsing; no new submissions, updates or approvals. Approved Extensions stay installable with a "retired Specialty" label until an administrator reassigns them to another Specialty or retires them. Operators are alerted. |
| Group with the same slug recreated | `active` | Specialty is reactivated with its retained content. |

Every transition is audited. No transition deletes Extensions, Revisions or audit history.

### Quarantine

An incident action preventing distribution of an Extension, Plugin or Revision.

- **target type/id and revision**
- **responder principal, reason and time**
- **state**: Active, released or permanently revoked.
- **resolution reason and time**

An active quarantine denies listing, content, download, install, agent access and later-phase MCP
calls for the target. Releasing or revoking requires an attributable reason.

### Audit Event

An append-only, tamper-evident record of a security- or lifecycle-relevant action.

- **event id, actor, action and time**
- **target Extension/Plugin, revision digest and Specialty**, when applicable
- **outcome and reason**
- **request/client context**, sufficient to identify the user and AI tool for retrievals

Events include authentication, submission, scan completion/failure, review, publication,
retrieval, installation, quarantine, release/revocation, access changes and administrative
actions.

### Notification Event

A versioned, channel-independent message for incidents and automation outcomes.

- **event id, type and schema version**: For example `extension.quarantined`,
  `extension.released`, `extension.revoked`, `scan.finding`, `automation.failed`.
- **occurred time and source audit event id**
- **subject**: Target type/id, revision digest and Specialty.
- **affected principals and clients**: Recorded retrievers of the affected revision, when
  applicable.
- **severity, reason and recommended action**
- **delivery status**: Per channel, pending, delivered or failed, with attempt count.

Events are written to a durable outbox in the same transaction as the triggering audit event
and retried until a configured channel accepts them. Channel failures never delay containment.

### MCP Server Listing (later phase)

An approved registry record describing an MCP server; it does not itself permit runtime calls.

- **server id and endpoint/reference**
- **owner Specialty and approved revision**
- **allowed roles**
- **approval, scan and quarantine state**

Runtime credentials and calls are out of scope for the registry-first release. A future gateway
must authorize each call against the user's effective identity and this listing's current state.

## Relationships and invariants

- One Extension has one or more immutable Revisions; at most one Revision is current and
  published at a time unless the product explicitly supports independent channels.
- A Plugin has a versioned manifest Revision that pins one or more Extension Revisions.
- A Revision belongs to one Submission and has zero or more Scan Results; publication requires
  all required scans to pass and one Approval for its digest.
- An Extension belongs to one active Specialty for ownership and review.
- A Plugin groups one or more Extensions and pins each to an exact approved Revision. If any
  included Revision is quarantined, withdrawn or unavailable, the Plugin cannot be installed.
- A Specialty maps to an authoritative Government of BC identity group through its source group
  path; owner membership is checked when actions occur, not trusted from a stale UI session.
- A Quarantine targets an Extension, Plugin or Revision and overrides all otherwise valid
  publication, retrieval and installation states.
- Audit Events reference stable identities and immutable digests so incident responders can
  reconstruct exactly what was approved and delivered.
- A valid Government of BC credential enables marketplace access. Elevated permissions are
  granted separately through role/group membership.
