# Feature Specification: Internal Agent Extension Registry and Governed MCP Gateway

**Feature Branch**: `spike/mcp-gateway-registry`

**Created**: 2026-11-30

**Status**: Draft

**Input**: User description: "Deploy MCP gateway & registry so we have an avenue for government staff to share and reuse agent extensions internally in the organization. The registry is the part of importance for now, but the MCP gateway will be desired in the near future. Keycloak will be used for authentication as per the local tenant-gitops- repo example, argocd or github actions can be used to deploy as per developer.gov.bc.ca docs"

## Overview

BC Government staff need one trusted, internal place to find, share and reuse agent
extensions: skills, instructions, prompts and agents, with plugins that bundle extensions for
a workflow. The registry is the first delivery. Governed access to MCP servers through a
gateway follows soon after and must not require rebuilding the registry.

This specification covers the hosted service, not the choice of product. The pilot candidate
from prior research is recorded under Assumptions.

## Clarifications

### Session 2026-11-30

- Q: Should access to browse and install marketplace content be limited to staff with IDIR credentials, or may other government SSO users also use it? → A: Anyone with a valid Government of BC credential can access the marketplace; submission and review remain role-restricted.
- Q: Which OpenShift namespace and GitOps repository are the targets? → A: Not yet provisioned. Use placeholders (`<LICENSE_PLATE>`, `<TENANT_GITOPS_REPO>`) and build everything possible without them. This repository becomes the dedicated application repository; legacy marketplace files on this branch may be replaced.
- Q: Who owns the initial Specialties? → A: Specialties are dynamic. They are provisioned automatically from identity-service groups following a naming convention, so administrators add, change or remove them without code or deployment changes.
- Q: How are affected users notified during an incident? → A: For the MVP, containment means disabling the extension so no new pulls occur, showing a withdrawal banner in the app and at the next update check, and giving responders the list of users who pulled it so they can contact them directly. Push notification channels are a later iteration once options are assessed.
- Q: Which clients are launch requirements? → A: VS Code with GitHub Copilot, Claude Code and Codex. Agent Builder and other tools are deferred.
- Q: Which scanners and blocking thresholds are required? → A: No specific scanners are required. Findings are shown to reviewers and in the security responders' view by default; multiple scanners may be trialled. No scanner detects every malicious extension, so detection is measured and improved over time rather than promised. Constitutional minimums still apply: every revision completes at least one required scan before review, and confirmed malicious content is contained automatically.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Find and install a trusted extension (Priority: P1)

A staff member or developer signs in with a valid Government of BC credential, searches or
browses the registry, reads what an extension does, who owns it and its review status, then
installs it into their AI tool on their workstation.

**Why this priority**: Reuse is the main value. Without trusted discovery and installation,
nothing else matters to users.

**Independent Test**: Seed the registry with approved extensions. A staff member with no
prior knowledge signs in, finds an extension by keyword, and installs it into a supported
AI tool.

**Acceptance Scenarios**:

1. **Given** a signed-in staff member, **When** they search for "privacy impact", **Then**
   they see matching approved extensions with owner, Specialty, version, review date and
   description.
2. **Given** an approved extension, **When** the staff member chooses install, **Then** they
   get one copyable action for their selected AI tool, and the installed content matches the
   approved revision exactly.
3. **Given** a person without a valid Government of BC credential, **When** they try to view
   or install anything, **Then** access is denied and no extension content is revealed.
4. **Given** an AI agent acting for a signed-in staff member, **When** it queries the
   registry, **Then** it receives the same approved results the person would see.
5. **Given** an approved Plugin, **When** the user installs it, **Then** the installation
   contains exactly its approved Extension revisions and fails if any component is unavailable.

---

### User Story 2 - Submit an extension for review (Priority: P1)

A staff member submits a new extension, Plugin manifest or revision. Automated scans run, and the
specialist owner of the target Specialty reviews and approves or rejects it.

**Why this priority**: The registry is empty without contributions, and safety depends on
every contribution being scanned and reviewed before anyone can use it.

**Independent Test**: Submit a clean extension and a deliberately malicious one. Confirm that
the clean one reaches the owner for review and becomes available only after approval, while
the malicious one is blocked.

**Acceptance Scenarios**:

1. **Given** a signed-in staff member, **When** they submit an extension, **Then** it is held
   as pending, is not visible to other users, and is scanned automatically.
2. **Given** a submission whose required scan cannot complete, **When** scanning finishes,
   **Then** the submission stays blocked and the submitter sees the reason in plain language.
3. **Given** a submission with scanner findings, **When** scanning finishes, **Then** the
   findings are shown to the reviewer and in the security responders' view, and content
   confirmed as malicious is contained automatically.
4. **Given** a submission that passes scanning, **When** a Specialty owner approves it,
   **Then** exactly the reviewed revision becomes available; any later change needs a new
   scan and approval.
5. **Given** a submitter, **When** they try to approve their own submission, **Then** the
   approval is refused.
6. **Given** a staff member signed in with IDIR and holding the contributor role, **When**
   they submit an extension, **Then** the submission is accepted for scanning.
7. **Given** a contributor who submits a Plugin manifest, **When** it passes scanning and its
   Specialty owner approves that exact manifest revision, **Then** it becomes installable only
   with its pinned approved Extensions.

---

### User Story 3 - Contain a malicious or compromised extension or Plugin (Priority: P1)

A security responder flags an Extension or Plugin during an incident. Distribution stops
everywhere at once, affected users can be identified, and the response is fully recorded.

**Why this priority**: The constitution requires incident containment before launch. A
registry that cannot stop distribution is a new attack path.

**Independent Test**: Flag an approved and installed Extension or Plugin. Confirm every
retrieval route denies it within the target time, and the audit record shows who acted, when,
why, and who had fetched it.

**Acceptance Scenarios**:

1. **Given** an approved Extension or Plugin, **When** a security responder quarantines it, **Then**
   its listing stays visible but greyed out with its status, and every way of retrieving its
   content, including downloads, installs, direct links and agent queries, is denied.
2. **Given** quarantined content, **When** the responder opens the incident view, **Then**
   they see each revision, its approvals and scan results, and which users or tools retrieved
   it.
3. **Given** a quarantine, **When** a user who installed the extension next checks for
   updates, **Then** they are told it was withdrawn and how to remove it.
4. **Given** a quarantine, **When** it takes effect, **Then** an alert appears in the security
   responders' view, the app shows a status banner on the extension, and the responder can
   export the users and tools that retrieved the affected revision so they can contact them
   directly.
5. **Given** quarantined content, **When** the responder releases or permanently revokes
   it, **Then** the action needs a recorded reason and is audited.

---

### User Story 4 - Specialists own Specialties (Priority: P2)

A domain group, such as security, privacy, architecture or data architecture, owns a
Specialty. Its members decide what is included, review submissions, and keep content current.

**Why this priority**: Specialist ownership makes content trustworthy and spreads review
work. Basic sharing can work with a single default owner first.

**Independent Test**: Create a "Security" owner group in the identity service following the
Specialty naming convention. Confirm the Specialty appears without a code change or
deployment, only its members can approve submissions to it, and users can browse its approved
extensions.

**Acceptance Scenarios**:

1. **Given** a platform administrator, **When** they create an identity-service group that
   follows the Specialty convention, **Then** the Specialty is provisioned automatically and
   only members of that group can approve, update or retire its Extensions and Plugins.
2. **Given** a Specialty, **When** a user browses it, **Then** they see its owners, purpose
   and approved extensions.
3. **Given** a Specialty owner leaves the owning group, **When** they try to approve,
   **Then** they are refused.
4. **Given** a provisioned Specialty, **When** an administrator renames or changes its group,
   **Then** the Specialty is updated to match and the change is audited.
5. **Given** a provisioned Specialty, **When** an administrator deletes its group, **Then** the
   Specialty is retired: it disappears from browsing, accepts no new submissions, updates or
   approvals, its already-approved Extensions stay installable with a "retired Specialty"
   label until an administrator reassigns or retires them, and the change is audited.
6. **Given** a retired Specialty, **When** an administrator recreates a group with the same
   slug, **Then** the Specialty is reactivated with its retained content.

---

### User Story 5 - Operate the service with little manual effort (Priority: P2)

A small platform team runs the registry locally for development and on the government's
on-premises platform for test and production. Releases, updates, scanning and rollbacks are
automated.

**Why this priority**: The constitution makes automatic maintenance and reliability primary
concerns. The service must run with very little routine human work.

**Independent Test**: Start the full service locally from one documented command. Promote a
change from development to test to production through the standard pipeline, then trigger a
failed health check and confirm automatic rollback.

**Acceptance Scenarios**:

1. **Given** a developer workstation, **When** the developer runs the documented local start,
   **Then** the registry, isolated sign-in and sample content are usable without external
   accounts, and synthetic personas are available for demonstration and user testing.
2. **Given** a merged change, **When** the pipeline runs, **Then** it scans the change and its
   dependencies, blocks critical findings, and promotes only verified releases.
3. **Given** a new release fails health checks or a dependency is found poisoned, **When**
   detected, **Then** the service returns automatically to the last known good release and
   the team is notified.
4. **Given** routine dependency or base updates, **When** they are published, **Then** they are
   proposed, tested and applied without manual work unless a check fails.
5. **Given** a local demo or user-testing session, **When** the developer resets the environment,
   **Then** it returns to a documented, repeatable state with synthetic content and role-specific
   test personas, without contacting production identity services.
6. **Given** a rollback that would be unsafe because of data, state or compatibility changes,
   **When** automation detects this, **Then** it stops further rollout, preserves evidence and
   escalates to an operator instead of rolling back.
7. **Given** any deployed component or dependency, **When** the inventory is checked, **Then**
   it has a named owner and update path, and maintenance effort and automation outcomes are
   reported.

---

### User Story 6 - Use approved MCP servers through a governed gateway (Priority: P3)

A staff member's AI tool connects to approved MCP servers through one governed entry point.
Access is limited by role, every call is recorded, and a server can be cut off instantly.

**Why this priority**: The organization confirmed this is needed soon, but it is not needed for
the first registry release. The registry must not block it.

**Independent Test**: Register a test MCP server, grant one role access, and confirm an allowed
user can call it, a disallowed user cannot, and quarantine stops calls immediately.

**Acceptance Scenarios**:

1. **Given** an approved MCP server and a user with an allowed role, **When** their AI tool
   calls a tool on it, **Then** the call succeeds and is recorded with the user's identity.
2. **Given** a user without the allowed role, **When** they call the same tool, **Then** the
   call is refused and recorded.
3. **Given** an MCP server in quarantine, **When** any user calls it, **Then** the call is refused
   and no data reaches the server.

---

### Edge Cases

- A malicious instruction is phrased contextually and passes every scanner. Specialist review
  and later quarantine remain the controls; scanner misses must be fed back as new rules.
- A scanner is unavailable or times out. The submission stays blocked and does not pass by
  default.
- A submitter edits content after approval. The approval no longer applies and the change
  re-enters scanning and review.
- Someone retrieves a disabled or quarantined extension through a saved direct link or an
  older revision. Retrieval is refused; the listing remains visible, greyed out with its status.
- Early scanner rules over-flag benign content. Quarantined listings stay visible with their
  status so owners can see why, and responders release false positives with a recorded reason.
- The sign-in service is unavailable. Users cannot access the registry, and the outage is shown
  clearly without exposing content.
- A staff member changes roles or leaves. Their owner and submitter rights end at their next
  sign-in or within the access-review window.
- Two extensions claim the same name. Names are unique within the registry, and conflicts are
  rejected at submission.
- A Specialty has no active owner. Submissions to it are held and administrators are alerted.
- A Specialty's identity group is renamed or deleted. The Specialty follows the rename. A
  deleted group retires the Specialty: it is removed from browsing and closed to new work,
  while its approved content is kept and labelled until reassigned or retired. Content is
  never silently deleted, and an accidental deletion is undone by recreating the group.
- A user who pulled a withdrawn extension doesn't return to the app or run an update check.
  The responder uses the retriever list to contact them directly; offline copies cannot be
  recalled remotely.
- A scanner reports findings but none is confirmed malicious. The findings are shown to the
  reviewer and do not by themselves block review.
- A Plugin contains a quarantined or withdrawn Extension. Installation of the Plugin is refused
  rather than silently installing a partial bundle.
- A dependency update breaks the service. It rolls back automatically, and the update is
  blocked until fixed.
- The MCP gateway is enabled before its access tests pass. Enablement is refused by the release
  gate.
- A registry-only deployment is configured to expose direct MCP server URLs or accept server
  registrations. MCP server discovery and runtime access remain unavailable until the governed
  gateway phase.

## Requirements *(mandatory)*

### Functional Requirements

**Identity and access**

- **FR-001**: The system MUST require sign-in through the government's shared identity service
  with a valid Government of BC credential before any user can browse or install extensions,
  submit contributions or review content, or before revealing any extension, metadata or
  search result. Submission and review MUST also require the applicable role.
- **FR-002**: The system MUST deny marketplace access to anyone without a valid Government of
  BC credential, while accepting all credential types recognized by the shared identity service
  as Government of BC credentials. An IDIR-authenticated staff member with the contributor role
  MUST be able to submit.
- **FR-003**: The system MUST assign permissions by role: reader, contributor, Specialty owner,
  security responder and platform administrator, with no permissions granted by default.
- **FR-004**: Agent and tool access MUST act on behalf of a signed-in user and carry no more
  rights than that user.

**Discovery and installation**

- **FR-005**: Users MUST be able to browse and search approved extensions by name, keyword,
  type, Specialty and owner, through both a web interface and agent-usable queries.
- **FR-006**: Each extension listing MUST show its type, description, owner, Specialty,
  approved revision, review date, scan status and supported AI tools.
- **FR-007**: Users MUST be able to install an approved extension into each supported AI tool
  with one copyable action, without needing a source-code hosting account.
- **FR-008**: Installed content MUST match the approved revision exactly, and the installer
  MUST refuse content that fails integrity verification.
- **FR-009**: Users MUST be able to see whether installed extensions have updates or have been
  withdrawn.

**Submission, scanning and review**

- **FR-010**: Contributors MUST be able to submit new extensions and new revisions of
  extensions they maintain, supporting at least skills, instructions, prompts and agents. MCP
  server listings MUST NOT be published before the governed gateway phase. Extension names MUST
  be unique, and conflicting names MUST be rejected at submission.
- **FR-011**: Every submission MUST be scanned automatically before review and remain hidden
  from other users until approved.
- **FR-012**: Scanning MUST fail closed: if no required scan completes for a revision, the
  submission MUST stay blocked. At least one scanner MUST be marked required.
- **FR-013**: Platform administrators MUST be able to add, remove, reconfigure or change each
  scanner's mode (required or advisory) and its finding action (inform or contain)
  through versioned, audited configuration without changing how users submit.
- **FR-014**: By default, scanner findings MUST be shown to the reviewer and in the security
  responders' view. Content confirmed as malicious, whether by a scanner rule set to
  contain or by a responder, MUST be contained automatically, and every containment MUST raise
  an alert in the security responders' view.
- **FR-015**: Approval MUST apply to one exact revision. Any content change MUST require new
  scanning and approval.
- **FR-016**: A submitter MUST NOT be able to approve their own submission.
- **FR-017**: Submitters MUST see the status of their submission and any blocking reason in
  plain language.

**Specialties and Plugins**

- **FR-018**: Specialties MUST be provisioned, updated, marked ownerless and retired
  automatically from identity-service groups that follow a documented naming convention, such
  as security, privacy, architecture and data architecture, without code or deployment
  changes. Deleting a group MUST retire its Specialty while retaining its content for
  reassignment; recreating the group MUST reactivate it.
- **FR-019**: Only current members of a Specialty's owning group MUST be able to approve, update or
  retire Extensions and Plugins in that Specialty.
- **FR-020**: Users MUST be able to browse a Specialty and install an approved Plugin as a unit.

**Containment and traceability**

- **FR-021**: Security responders MUST be able to quarantine an Extension, Plugin or a specific
  revision. Quarantine MUST stop every content retrieval route (content, direct link, download,
  install, update and agent). The listing MAY stay visible, greyed out and labelled with its
  status, but MUST NOT expose content or an install action.
- **FR-022**: Releasing or permanently revoking quarantined content MUST require a recorded
  reason.
- **FR-023**: The system MUST keep a tamper-evident audit record of sign-ins, submissions, scan
  results, approvals, publications, retrievals, installs, quarantines and administrative changes,
  each tied to a person, time and exact revision.
- **FR-024**: The system MUST track who is using what: each retrieval, install and update check
  is recorded with the user, AI tool and revision. Security responders and platform
  administrators MUST be able to see, for any Extension, Plugin or revision, which users and
  tools retrieved it and which last reported it at an update check. Usage records follow
  government privacy and retention requirements.

**Operations and maintenance**

- **FR-025**: The full service MUST run on a developer workstation from one documented command
  without external accounts.
- **FR-026**: The service MUST deploy to the government's on-premises container platform through
  the standard development, test and production promotion path.
- **FR-027**: The delivery pipeline MUST scan code, images and dependencies, and MUST block
  release on critical findings.
- **FR-028**: Dependency and base updates MUST be proposed, tested and applied automatically when
  all checks pass.
- **FR-029**: A release that fails health checks, or a dependency later found to be compromised,
  MUST trigger automatic rollback to the last known good release and notify the platform team.
- **FR-030**: Extension data, approvals and audit records MUST be backed up and restorable, with
  restores tested regularly.
- **FR-031**: Usage telemetry sent outside the government environment MUST be disabled.

**Governed MCP access (later phase)**

- **FR-032**: The system MUST support adding a governed MCP gateway later without moving or
  re-approving existing registry content.
- **FR-033**: When enabled, the gateway MUST allow MCP tool calls only for approved servers and
  allowed roles, record each call with the user's identity, and refuse calls to quarantined
  servers.
- **FR-034**: The gateway MUST NOT be enabled for users until its access, refusal, audit and
  quarantine tests pass.
- **FR-035**: Before the governed gateway phase, the registry MUST NOT expose direct MCP server
  endpoints or accept MCP server registrations that could enable unmanaged runtime access.
- **FR-036**: Contributors MUST be able to submit a Plugin manifest composed of approved
  Extensions for a defined workflow. The manifest MUST be scanned and approved against its exact
  revision. Installation MUST use the listed approved Extension revisions and MUST fail if the
  manifest or any included Extension is quarantined, withdrawn or otherwise unavailable.
- **FR-037**: The local Docker Compose environment MUST support repeatable demonstrations and
  user testing using synthetic content and role-specific personas, with a documented reset path
  that does not contact production identity services or use real credentials.
- **FR-038**: Quarantined, released and revoked content MUST show a state-specific status in the
  app (a banner on the greyed-out listing for quarantined or revoked content; a released notice
  otherwise) and at the next update check. Security responders MUST be
  able to export the users and tools that retrieved an affected revision for direct outreach.
  Push notification channels are out of scope for the MVP; the audit record MUST hold enough
  detail to add them later.
- **FR-039**: Every deployed component and dependency MUST be listed in an inventory with an
  owner and update path; the pipeline MUST fail if a deployed component is missing from it.
- **FR-040**: When rollback is unsafe or verification fails, automation MUST stop further
  rollout, preserve evidence and escalate to an operator. Continuous deployment reconciliation
  MUST NOT silently undo an emergency rollback or containment.
- **FR-041**: The service MUST report automation success and failure, human interventions and
  update lead time so maintenance effort is measured.

### Key Entities

- **Extension**: A reusable piece of agent content, such as a skill, instruction, prompt or
  agent. It has a unique name, type, description, owner and Specialty.
- **Plugin**: A curated, installable collection of Extensions assembled for a specific workflow.
  It identifies the exact Extension revisions it contains and its supported AI tools.
- **Revision**: One exact version of an Extension's content or a Plugin manifest, identified by
  its fingerprint. It carries scan results, approval and lifecycle state.
- **Specialty**: A named domain area whose extensions are owned and governed by a domain team.
  It is provisioned from an identity-service group that follows the Specialty naming convention.
- **Owning group**: A set of specialists responsible for approving and maintaining a Specialty.
- **Submission**: A request to add or change a revision, with submitter, status and blocking
  reasons.
- **Scan result**: The outcome of one scanner on one revision, including findings, severity and
  whether it blocks.
- **Approval**: A decision by a Specialty owner on one exact revision.
- **Quarantine**: A containment action on an Extension, Plugin or revision, with responder,
  reason, time and resolution.
- **Audit event**: A recorded action with actor, time, target revision and outcome.
- **MCP server listing** *(later phase)*: An approved MCP server with allowed roles and gateway
  state.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 90% of first-time staff users find and install a named extension in under 5
  minutes without help.
- **SC-002**: 100% of access attempts without a valid Government of BC credential are denied,
  and every supported Government of BC credential type is accepted, in acceptance testing.
- **SC-003**: 100% of submissions are scanned before review. Detection of a synthetic
  malicious test set is measured and reported for each scanner configuration; it is a
  baseline to improve, not a launch threshold, because no available scanner detects every
  malicious extension.
- **SC-004**: Quarantine stops retrieval through every route within 5 minutes, verified across
  all retrieval routes in each release.
- **SC-005**: For any revision, a responder can list approvals, scans and retrievers in under 10
  minutes.
- **SC-006**: During the pilot, the monthly report shows the share of submissions with a scan
  result within 15 minutes and the share with an owner decision within 5 business days of
  entering review; the target for each is 90%.
- **SC-007**: Availability is measured during the pilot against a target of 99.5% of business
  hours each month; the target is confirmed before general availability.
- **SC-008**: A failed release returns to the last good release automatically within 15 minutes.
- **SC-009**: At least 90% of routine updates are applied without manual work.
- **SC-010**: A new developer starts the full service locally in under 30 minutes.
- **SC-011** *(post-launch outcome)*: At least four specialist groups own an active Specialty within three months of
  launch.
- **SC-012**: Before the governed gateway phase, 100% of attempts to register or access an MCP
  server through marketplace routes are refused, and no direct server endpoint is exposed.
- **SC-013**: A developer can start or reset the local demo to a known synthetic state and
  demonstrate reader, contributor, Specialty-owner and security-responder journeys without
  external identity credentials.
- **SC-014**: For 100% of quarantines in acceptance testing, the responder alert and status
  banner are shown
  and the responder can export every recorded retriever of the affected revision within 5
  minutes.
- **SC-015**: 100% of deployed components and dependencies have an inventory owner, and a new
  Specialty group becomes usable within 15 minutes without a code change or deployment.

## Assumptions

- The pilot product is MCP Gateway & Registry (agentic-community/mcp-gateway-registry), chosen
  through the trials in `research/registry-evaluation.md`. The trial found gaps that it must
  close or that must be covered by a wrapper before launch: approval of exact revisions,
  denial of disabled content on direct links, configurable scanner rules and thresholds,
  container user settings on the platform, and disabled telemetry. If these gaps cannot be
  closed, the planning phase revisits the product choice.
- Authentication uses the government's shared single sign-on service, as in the reference
  `tenant-gitops-461a32` repository. Any credential type the service recognizes as a valid
  Government of BC credential is eligible; access to contribution and review actions is
  role-restricted through that service or its groups.
- Deployment follows the BC Gov developer platform guidance on developer.gov.bc.ca, using
  GitOps promotion and/or the standard CI pipeline, as in the reference repository. The OpenShift
  license plate and tenant GitOps repository are not yet provisioned; work proceeds with
  `<LICENSE_PLATE>` and `<TENANT_GITOPS_REPO>` placeholders, and GitOps manifests are staged in
  this repository for transfer when they exist.
- This repository becomes the dedicated application repository. Legacy marketplace files on
  this branch may be removed or replaced; reusable content is kept only as synthetic seed data.
- Push notifications (email, chat or webhook) are a later iteration. The MVP relies on the
  in-app withdrawal banner, update-check warning and responder outreach using the retriever list.
- This is a simple MVP replacing no existing management of agent extensions. Security controls
  start with the constitutional minimums and are improved iteratively.
- No specific scanner is mandated. The first release trials several scanners and starts with
  findings shown to reviewers and security responders, rather than strict blocking thresholds.
- The first release targets VS Code with GitHub Copilot, Claude Code and Codex users. Agent
  Builder, Cursor and other tools are deferred until their installation paths are verified.
- Users have network access to the internal service from government workstations.
- A small platform team owns operations, and an automated monitoring agent handles most routine
  upkeep with human approval for releases and incidents.
- Public or cross-government sharing is out of scope for this release.
- MCP server listing publication and all third-party MCP runtime access are out of scope until
  the governed gateway phase; no direct server endpoint is exposed in the registry-first release.
- Existing content in draft #65 may be migrated, but migration is a separate piece of work.
