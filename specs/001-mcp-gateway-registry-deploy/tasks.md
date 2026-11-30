# Tasks: Internal Agent Extension Registry and Governed MCP Gateway

**Input**: Design documents from `specs/001-mcp-gateway-registry-deploy/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`,
`quickstart.md`, and `.specify/memory/constitution.md`

**Testing**: Tests are included because the constitution requires risk-appropriate security,
recovery and deployment tests. Each story has independent acceptance evidence.

**Organization**: Tasks are grouped by user story and priority. The product-hardening spike is
a stop/go gate: if it cannot demonstrate a narrow, maintainable security boundary, stop before
building the registry and return to product selection.

**Placeholders**: `<LICENSE_PLATE>` and `<TENANT_GITOPS_REPO>` stand for the OpenShift project set
and tenant GitOps repository, which are not yet provisioned. Tasks stage GitOps content under
`gitops/` in this repository; only the final transfer waits for those values.

## Phase 1: Setup

**Purpose**: Prove product feasibility, replace the legacy layout, and establish reproducible
local and hosted deployment targets.

- [ ] T001 Run the bounded security feasibility spike and record a pass/stop decision in `research/registry-hardening-spike.md`. Evidence must include: approval bound to an exact content digest; a post-approval content change returning to scanning and review; direct-link and stale-revision denial for disabled content; scanner hook coverage of complete bundles; Specialty provisioning from identity-service groups; and operation under an arbitrary OpenShift UID. Stop if a broad fork, duplicated authorization system or parallel catalog is required.
- [ ] T002 Remove the legacy marketplace implementation (`catalog/`, `schemas/`, `spec/`, `skills/`, `working/`, `scripts/*.py`, legacy `tests/`, `digests.txt`, `skills-lock.json` and the legacy `docs/` site), keep Spec Kit and agent tooling, convert reusable skill content into synthetic seed data in `deployment/mcp-gateway-registry/seed/`, and update `README.md`, `Makefile` and `pyproject.toml` for the new layout.
- [ ] T003 Pin the selected upstream image by immutable digest and configure `DEPLOYMENT_MODE=registry-only`, `REGISTRY_MODE=full`, telemetry disabled, and default denial of MCP server registration and endpoints in `deployment/mcp-gateway-registry/policies/registry.yaml`.
- [ ] T004 Create the local stack in `deployment/mcp-gateway-registry/compose.yaml`: the product, persistence, isolated Keycloak, scanners and the control service. Add the local realm in `deployment/mcp-gateway-registry/keycloak/realm-registry-local.json` with synthetic reader, IDIR contributor, BCeID reader, Specialty owner, security responder and administrator personas, plus groups `/registry/specialties/{security,privacy,architecture,data-architecture}/owners`.
- [ ] T005 Document local-only environment variables, health checks, persona selection and safe defaults, without reusable credentials, in `deployment/mcp-gateway-registry/.env.example`.
- [ ] T006 [P] Record placeholders `<LICENSE_PLATE>` and `<TENANT_GITOPS_REPO>`, the Pathfinder SSO client-request steps, required client roles and the transfer checklist, without secrets, in `deployment/mcp-gateway-registry/platform-target.md`.
- [ ] T007 [P] Create the owned component and dependency inventory in `deployment/inventory.yaml` (component, source, pinned version/digest, owner, update path), plus a check that fails when an image or dependency in Compose, the chart or lock files is missing from the inventory, in `scripts/registry/check_inventory.py`.

---

## Phase 2: Foundational

**Purpose**: Implement shared identity, authorization, persistence, audit and retrieval-tracking
boundaries that every story depends on. No user-story work may bypass the feasibility gate.

- [ ] T008 Scaffold the Python 3.12 control service and its test configuration in `registry-control/pyproject.toml` and `registry-control/src/registry_control/app.py`, including only the modules the T001 decision keeps.
- [ ] T009 Resolve the authenticated Government of BC principal and current role/group claims in `registry-control/src/registry_control/identity.py`, using the canonical fields in `data-model.md`: `Principal.subject`, `Principal.credential issuer/type`, `Principal.roles/groups`, and `Principal.status`.
- [ ] T010 Enforce deny-by-default authorization on web, agent, API, direct-content and installer routes, and deny MCP server registration/retrieval before the gateway phase, in `registry-control/src/registry_control/authorization.py`.
- [ ] T011 Create the persistence adapter for control-service-owned admission, policy, and incident records, without duplicating the extension catalog, in `registry-control/src/registry_control/persistence.py`.
- [ ] T012 Implement append-only, tamper-evident audit recording and a catalog of required producers (authentication, submission, scan, review, publication, retrieval, installation, quarantine, release/revocation, access change, Specialty sync, scanner configuration and administrative action) in `registry-control/src/registry_control/audit.py`, citing `data-model.md`: `Audit Event.event id, actor, action and time`, `Audit Event.target Extension/Plugin, revision digest and Specialty`, `Audit Event.outcome and reason`, and `Audit Event.request/client context`.
- [ ] T013 Track who is using what: record every content retrieval, install and update check with principal, client tool, Extension/Plugin and revision digest as audit events, and expose a usage query (per Extension, Plugin or revision: retrievers and last update-check reporters) for responders and administrators, in `registry-control/src/registry_control/retrievals.py`, citing `data-model.md`: `Audit Event.target Extension/Plugin, revision digest and Specialty` and `Audit Event.request/client context`.
- [ ] T014 Add foundational tests in `tests/registry-security/test_foundation.py` for: credential rejection; a positive IDIR contributor path; a non-IDIR Government of BC reader path; current-role enforcement; identity-provider outage; audit attribution with a test that every producer in the T012 catalog emits an event; retrieval recording; and denied MCP routes.

**Checkpoint**: The hardening spike passed, configuration is pinned, and all stories can use the
same identity, authorization, audit and retrieval-tracking boundary.

---

## Phase 3: User Story 1 - Find and install a trusted extension (Priority: P1)

**Goal**: A Government of BC credential holder can discover approved content and install the
exact approved revision into a supported workstation tool.

**Independent Test**: Seed approved skill, instruction, prompt and agent Extensions plus a Plugin.
A reader searches by keyword, inspects ownership and trust information, installs to each launch
client, and verifies the installed digest; invalid credentials and unavailable or changed
content reveal nothing and cannot be installed.

### Tests

- [ ] T015 [P] [US1] Add discovery, credential-denial, agent-query parity and exact-content contract tests for each asset type (skill, instruction, prompt, agent, Plugin) in `tests/registry-contract/test_discovery_install.py`.
- [ ] T016 [P] [US1] Add installation and digest-comparison tests for VS Code with GitHub Copilot, Claude Code and Codex in `tests/workstation/test_installation.py`; record Agent Builder and other clients as unsupported.

### Implementation

- [ ] T017 [US1] Map approved Extension and Revision records to listing fields and trust indicators in `deployment/mcp-gateway-registry/policies/catalog.yaml`, citing `data-model.md`: `Extension.id and name`, `Extension.type and description`, `Extension.maintainer`, `Extension.Specialty`, `Extension.supported clients`, `Extension.state`, `Extension.current approved revision`, `Revision.id and digest`, `Revision.content/source reference`, `Revision.submitted by / submitted at`, `Revision.scan results`, `Revision.approval`, and `Revision.state`.
- [ ] T018 [US1] Configure human-facing search by name, keyword, type, Specialty and owner, with approved revision and review provenance, in `deployment/mcp-gateway-registry/policies/catalog.yaml`.
- [ ] T019 [US1] Implement the agent query adapter so it uses the signed-in user's effective identity and returns only the approved results the UI would show in `client-install/registry_query.py`.
- [ ] T020 [US1] Implement copyable, client-specific installation actions and exact approved-content digest verification in `client-install/install.py`.
- [ ] T021 [US1] Implement atomic Plugin installation from its approved manifest and refuse the whole install if any pinned Extension is unavailable in `client-install/plugin_install.py`.
- [ ] T022 [US1] Implement installed-revision update and withdrawal checks with clear status and removal guidance in `client-install/update_check.py`.

**Checkpoint**: Discovery, agent query and client installation work independently with approved
fixtures and fail closed for uncredentialed users or content that fails digest verification.

---

## Phase 4: User Story 2 - Submit an extension for review (Priority: P1)

**Goal**: Contributors submit immutable Extension revisions or Plugin manifests; required scans
fail closed; findings follow each scanner's action; an eligible Specialty owner approves only the
exact scanned digest.

**Independent Test**: Submit clean, flagged, `contain`-flagged, renamed-duplicate,
modified-after-approval and scanner-failure fixtures as an IDIR contributor. Only a fully scanned
revision approved by a different authorized owner becomes discoverable.

### Tests

- [ ] T023 [P] [US2] Add admission tests in `tests/registry-security/test_admission.py` for: hidden pending submissions; each asset type; an accepted IDIR contributor submission; duplicate Extension names; required-scan failure; `inform` and `contain` actions; digest changes after approval; self-approval; and publication.
- [ ] T024 [P] [US2] Add scanner adapter contract tests for complete bundle coverage, timeout, malformed output, required/advisory modes, audited configuration changes and policy versioning in `tests/registry-contract/test_scanners.py`.

### Implementation

- [ ] T025 [US2] Implement the Submission model, state validation and unique-name enforcement in `registry-control/src/registry_control/models/submission.py`, citing `data-model.md`: `Submission.id, target type/id, revision id`, `Submission.submitter and submitted time`, `Submission.state and reason`, `Submission.target Specialty`, and `Extension.id and name` (task adds: name must be unique across the registry).
- [ ] T026 [US2] Implement the per-revision Scan Result model in `registry-control/src/registry_control/models/scan_result.py`, citing `data-model.md`: `Scan Result.revision digest`, `Scan Result.scanner id and scanner/policy version`, `Scan Result.completion time and outcome`, `Scan Result.findings`, `Scan Result.blocking decision`, and `Scan Result.scanner mode and finding action`.
- [ ] T027 [US2] Define the replaceable scanner interface and versioned policy in `registry-control/src/registry_control/scanners/base.py` and `deployment/mcp-gateway-registry/policies/scanners.yaml`. Administrators add, remove, reconfigure or change mode/action by pull request; reload is audited.
- [ ] T028 [P] [US2] Implement trial scanner adapters (the upstream built-in skill scanner, a custom YARA/regex prompt-injection rule pack and secret scanning) in `registry-control/src/registry_control/scanners/`.
- [ ] T029 [US2] Compare the trial scanners against a synthetic malicious and benign corpus in `tests/fixtures/scanner-corpus/`, and record detection, false positives, runtime and maintenance cost in `research/scanner-trial.md`.
- [ ] T030 [US2] Implement full-bundle, digest-bound admission with fail-closed required scans and `inform`/`contain` handling, raising an alert in the security responders' view whenever `contain` quarantines a revision, in `registry-control/src/registry_control/admission.py`.
- [ ] T031 [US2] Record each Approval against the exact revision digest and reject self-approval or approval by a non-owner in `registry-control/src/registry_control/models/approval.py`, citing `data-model.md`: `Approval.reviewer principal`, `Approval.revision digest`, `Approval.decision and reason`, and `Approval.decision time`.
- [ ] T032 [US2] Implement Plugin manifest validation, and block publication unless every included Extension revision is still approved, in `registry-control/src/registry_control/models/plugin.py`, citing `data-model.md`: `Plugin.id, name and description`, `Plugin.owner Specialty`, `Plugin.manifest revision and digest`, `Plugin.included revisions`, `Plugin.supported clients`, `Plugin.state`, and `Plugin.scan results and approval`.
- [ ] T033 [US2] Connect the product's submission and review interfaces to the admission workflow, show reviewers all findings and submitters plain-language status, and show findings in the security responders' view in `registry-control/src/registry_control/registry_adapter.py`.

**Checkpoint**: Submissions remain private until required scans complete and an eligible
non-submitter approves the exact digest; edits always restart admission.

---

## Phase 5: User Story 3 - Contain a malicious or compromised extension or Plugin (Priority: P1)

**Goal**: Security responders can quarantine, investigate, release or revoke content, with
distribution blocked across every route, affected users shown a withdrawal banner and identifiable for outreach, and history attributable.

**Independent Test**: Quarantine a published Extension, Plugin and specific Revision. Verify
listing, direct-link, API, agent, download and install denial within five minutes; check that the
listing is greyed out, the responder alert and status banner appear, and the usage export lists every recorded retriever; inspect retrieval history; then test
reason-required release and permanent revocation.

### Tests

- [ ] T034 [P] [US3] Add route-by-route quarantine, direct-link, stale-revision, Plugin-component, release and revocation tests that assert denial within 5 minutes (SC-004) in `tests/registry-security/test_quarantine.py`.
- [ ] T035 [P] [US3] Add incident-trace tests for actor, client, digest, scans, approvals and retrievers and update-check reporters, including a 10-minute responder query budget (SC-005), and the responder alert, status banner, greyed-out listing and a complete usage export within 5 minutes (SC-014), in `tests/registry-contract/test_incident_trace.py`.

### Implementation

- [ ] T036 [US3] Implement the Quarantine record and state transitions in `registry-control/src/registry_control/models/quarantine.py`, citing `data-model.md`: `Quarantine.target type/id and revision`, `Quarantine.responder principal, reason and time`, `Quarantine.state`, and `Quarantine.resolution reason and time`.
- [ ] T037 [US3] Enforce quarantine before every content, direct-link, download, install, agent and update response, and render the listing greyed out with its status and no content or install action, in `registry-control/src/registry_control/distribution_guard.py`.
- [ ] T038 [US3] Build responder incident queries across revisions, Scan Results, Approvals and retrievals in `registry-control/src/registry_control/incident_trace.py`.
- [ ] T039 [US3] Implement the responder quarantine action (security-responder role, required reason, audit event, transition to an active Quarantine and a responder alert), plus reason-required release and permanent revocation, with the current scan/review policy and an audit event, in `registry-control/src/registry_control/incident_response.py`.
- [ ] T040 [US3] Show a state-specific status banner (quarantined, revoked or released) on listings via the supported upstream interface, and add a responder and administrator CSV/JSON usage export (from T013) for direct outreach, in `registry-control/src/registry_control/incident_response.py`. Record push notification options as a later iteration in `research/notification-channel-options.md`.
- [ ] T041 [US3] Make client update checks report withdrawn content and give safe removal or replacement guidance, without claiming to erase offline copies, in `client-install/update_check.py`.

**Checkpoint**: An active quarantine overrides all publication and cached-link states; affected
retrievers see a status banner and can be exported for outreach; the responder can reconstruct who retrieved what.

---

## Phase 6: User Story 4 - Specialists own Specialties (Priority: P2)

**Goal**: Specialties are provisioned from identity-service groups; current members own review
and lifecycle actions without global administrator privileges or code changes.

**Independent Test**: Create `/registry/specialties/security/owners` in the identity service.
Verify the Specialty appears within 15 minutes, a current member can manage its content, a former
member cannot approve, renaming the group updates the Specialty, removing all owners marks it
ownerless, deleting the group retires it and hides it from browsing while its approved content
stays installable and reassignable, recreating the group reactivates it, and readers can browse
an active Specialty's approved content.

### Tests

- [ ] T042 [P] [US4] Add tests for group-driven provisioning, rename, ownerless hold, group-deletion retirement (hidden, closed to new work, content retained and labelled), reassignment of a retired Specialty's Extensions, reactivation on group recreation, current membership, cross-Specialty denial and browsing in `tests/registry-security/test_specialty_ownership.py`.

### Implementation

- [ ] T043 [US4] Implement the Specialty model and ownership validation in `registry-control/src/registry_control/models/specialty.py`, citing `data-model.md`: `Specialty.id, name and purpose`, `Specialty.owner group`, `Specialty.source group path`, `Specialty.members and membership source`, and `Specialty.status`.
- [ ] T044 [US4] Implement scheduled and sign-in-triggered synchronization from `/registry/specialties/<slug>` groups, tracked by `data-model.md` `Specialty.source group id` so renames are distinguished from recreation, matching the `Specialty.source group path` slug only to reactivate a `retired` Specialty (display name and purpose from group attributes), applying the `data-model.md` `Specialty.status` transitions (`active`, `ownerless`, `retired`, reactivation) with audited changes, operator alerts and an administrator action to reassign a retired Specialty's Extensions, in `registry-control/src/registry_control/specialty_sync.py`.
- [ ] T045 [US4] Check current group membership on every Specialty approval, update and retirement action in `registry-control/src/registry_control/specialty_authorization.py`.
- [ ] T046 [US4] Document the group naming convention and administrator procedure for adding, changing and removing Specialties in `deployment/mcp-gateway-registry/platform-target.md`, and show owner and purpose in Specialty browsing via the supported upstream interface.

**Checkpoint**: Identity-service group membership controls Specialty lifecycle with no code
change; ownerless and retired Specialties cannot approve publication, and deleting a group
retires its Specialty without deleting content.

---

## Phase 7: User Story 5 - Operate the service with little manual effort (Priority: P2)

**Goal**: Developers run a self-contained local environment; verified changes reach OpenShift
through GitHub Actions and Argo CD; updates, monitoring, recovery and restoration are automated
and measured.

**Independent Test**: Start locally with the documented command and reset the demo; render and
validate the staged chart against restricted policy; simulate a failed health check, a poisoned
dependency and an unsafe rollback; verify alert, rollback or escalation, and data restoration.

### Tests

- [ ] T047 [P] [US5] Add operations acceptance tests in `tests/operations/test_registry_operations.py` for: local startup under 30 minutes (SC-010); deterministic demo reset; synthetic role journeys; health; restricted UID; persistence; rollback within 15 minutes (SC-008); unsafe-rollback escalation; restore; and inventory completeness.

### Implementation

- [ ] T048 [US5] Complete local Compose health checks, seed repeatable synthetic roles and content, and implement the documented clean-state reset in `deployment/mcp-gateway-registry/compose.yaml` and `scripts/registry/reset-demo.sh`.
- [ ] T049 [US5] Implement a GitHub Actions pipeline that tests and scans code, dependencies, images and deployment configuration, runs the inventory check, blocks critical findings, and publishes an immutable image with SBOM and provenance in `.github/workflows/registry-ci.yml`.
- [ ] T050 [US5] Configure Renovate to propose digest-pinned upstream, image and dependency updates and auto-merge them when all checks pass, with failure notifications, in `renovate.json` and `.github/workflows/registry-updates.yml`.
- [ ] T051 [US5] Stage the namespaced chart, Argo CD applications and environment values with `<LICENSE_PLATE>` placeholders in `gitops/registry/Chart.yaml`, `gitops/registry/argocd_manifests/` and `gitops/registry/values/{dev,test,prod}.yaml`, and validate rendering in CI.
- [ ] T052 [US5] Encode only verified settings for the platform-assigned non-root UID, restricted security policy and persistent-storage identity in `gitops/registry/values/{dev,test,prod}.yaml`.
- [ ] T053 [US5] Configure health-based rollout checks and last-known-good rollback. When rollback is unsafe or verification fails, stop rollout, preserve evidence and emit an `automation.failed` event; prevent Argo CD from silently undoing an emergency rollback. Implement in `gitops/registry/templates/` and `.github/workflows/registry-rollback.yml`.
- [ ] T054 [US5] Re-scan deployed image SBOMs on a schedule against current advisories and trigger containment or rollback for poisoned dependencies in `.github/workflows/registry-poison-watch.yml`.
- [ ] T055 [US5] Configure scheduled backups and automate restore verification for extension records, approvals, and audit history in `gitops/registry/templates/` and `scripts/registry/verify-restore.sh`.
- [ ] T056 [US5] Disable outbound telemetry and test the egress policy independently of application configuration in `deployment/mcp-gateway-registry/policies/network.yaml` and `tests/operations/test_telemetry_egress.py`.
- [ ] T057 [US5] Report automation success/failure, human interventions, update lead time, the share of updates applied without manual work (SC-009), the monthly shares of submissions scanned within 15 minutes and decided within 5 business days of entering review (SC-006), and business-hours availability (SC-007) in `scripts/registry/maintenance-report.py` and a scheduled job in `.github/workflows/registry-maintenance-report.yml`.

**Checkpoint**: The local quickstart and staged hosted path are reproducible; unsafe releases are
blocked, rolled back or escalated; restore evidence and maintenance metrics are recorded.

---

## Phase 8: User Story 6 - Use approved MCP servers through a governed gateway (Priority: P3; later gated phase)

**Goal**: In a separately approved release, authorized users can call approved MCP servers
through one governed entry point; unauthorized or quarantined calls are denied and audited.

**Independent Test**: With the later-phase gate explicitly enabled in an isolated environment,
register a test server, verify allowed and denied roles, prove denials never reach the server,
and confirm quarantine stops calls. With the gate disabled, registration and direct endpoint
retrieval remain denied.

### Tests

- [ ] T058 [P] [US6] Add gateway contract tests for disabled-phase registration denial, allowed/denied roles, no upstream call on denial, audit, quarantine, and enablement without migrating or re-approving existing registry content (FR-032) in `tests/registry-security/test_mcp_runtime.py`.
- [ ] T059 [P] [US6] Add separate tests for direct-endpoint bypass prevention, quarantined-server denial and disabled-gateway behavior in `tests/registry-contract/test_mcp_containment.py`.

### Implementation

- [ ] T060 [US6] Implement the MCP Server Listing model in `registry-control/src/registry_control/models/mcp_server_listing.py`, citing `data-model.md`: `MCP Server Listing.server id and endpoint/reference`, `MCP Server Listing.owner Specialty and approved revision`, `MCP Server Listing.allowed roles`, and `MCP Server Listing.approval, scan and quarantine state`.
- [ ] T061 [US6] Implement current-identity and allowed-role authorization for each gateway call in `registry-control/src/registry_control/mcp_authorization.py`.
- [ ] T062 [US6] Record each allowed and denied call with user, client, server/revision, requested tool, time and outcome, excluding unapproved sensitive payloads, in `registry-control/src/registry_control/mcp_audit.py`.
- [ ] T063 [US6] Enforce quarantine, server isolation and bypass prevention for gateway traffic in `registry-control/src/registry_control/mcp_distribution_guard.py`.
- [ ] T064 [US6] Add a release gate that keeps MCP registration and runtime disabled until authorization, refusal, audit, bypass and quarantine evidence passes in `.github/workflows/mcp-runtime-gate.yml`.

**Checkpoint**: MCP runtime remains unavailable in registry-first releases. Enablement requires
separate approval and passing evidence for every later-phase gate.

---

## Phase 9: Polish and Cross-Cutting Concerns

**Purpose**: Validate usability, accessibility, end-to-end acceptance and operational ownership
across the release scope.

- [ ] T065 [P] Update `specs/001-mcp-gateway-registry-deploy/quickstart.md` with verified local demo startup/reset, persona journeys, Specialty group administration, workstation, staged OpenShift and recovery commands, and expected outcomes.
- [ ] T066 [P] Run representative user and accessibility sessions for discovery, contribution, review, installation and withdrawal; measure the SC-001 time to install; record results and prioritized fixes in `research/registry-usability-trial.md`.
- [ ] T067 Run the full acceptance and security suite and map every success criterion to its passing test or measurement (for the post-launch outcome SC-011, record the measurement plan), with exact release-image and GitOps revisions, in `research/registry-release-evidence.md`.
- [ ] T068 When `<LICENSE_PLATE>` and `<TENANT_GITOPS_REPO>` exist, transfer `gitops/registry/` to the tenant GitOps repository, replace the placeholders, register the Pathfinder SSO client, and record the deployment evidence in `deployment/mcp-gateway-registry/platform-target.md`.

---

## Dependencies and Execution Order

### Phase Dependencies

- **Setup**: T001 is the mandatory product-feasibility gate. T002–T005 require a passing result;
  T006 and T007 can run in parallel with the spike. A failed gate stops the plan for
  product-choice review.
- **Foundational**: Requires the passing spike and Setup; blocks all six user stories.
- **User Stories 1 and 2 (P1)**: Both start after Foundational and can proceed in parallel.
- **User Story 3 (P1)**: Requires the delivery routes from US1 and the submission/revision lifecycle
  from US2.
- **User Stories 4 and 5 (P2)**: Start after Foundational and can proceed in parallel with US1/US2.
  T051–T055 need no provisioned namespace; only T068 waits for the platform target.
- **User Story 6 (P3)**: Requires US1–US5 and separate approval of the later gateway phase.
- **Polish**: Requires all stories selected for the release; T068 also waits for provisioning.

### User Story Dependencies

- **US1 (P1)**: Foundational only; independently testable with seeded approved assets.
- **US2 (P1)**: Foundational only; independently testable with synthetic contributors, owners,
  scanner outcomes and revisions.
- **US3 (P1)**: Depends on US1 delivery routes and US2 lifecycle/audit records.
- **US4 (P2)**: Foundational only; local realm groups from T004 provide Specialties for US1/US2.
- **US5 (P2)**: Foundational only; exercises the deployment of the other stories.
- **US6 (P3)**: Depends on US1–US5 and explicit release approval; not part of the registry-first
  launch.

### Parallel Opportunities

- During T001, T006 and T007 can proceed.
- After Foundational, US1, US2, US4 and most of US5 can proceed in parallel.
- Within each story, tasks marked `[P]` use separate files and do not depend on unfinished work.
- T028 scanner adapters can be built alongside T030 admission once T027 defines the interface.

### Parallel Examples

```text
US1: T015 discovery contract tests || T016 workstation installation tests
US2: T023 admission tests || T024 scanner contract tests || T028 trial scanner adapters
US3: T034 quarantine route tests || T035 incident-trace and retriever-export tests
US4: T042 ownership tests || T047 operations tests (independent test files)
US5: T047 operations tests || T042 ownership tests (independent test files)
US6: T058 gateway role tests || T059 bypass/quarantine tests (runtime remains gated)
```

## Implementation Strategy

### Demo MVP

1. Pass T001 and complete the Setup and Foundational phases.
2. Complete US1 with seeded approved content, plus the T048 demo reset.
3. Demonstrate discovery and installation; do not present contribution or unproven security
   controls as production-ready.

### Production Registry MVP

Production launch requires **US1–US5** plus T068: trusted discovery and installation,
admission with fail-closed required scans and exact-digest review, quarantine with a withdrawal banner,
retriever export and audit, group-driven Specialty ownership, and tested deployment, maintenance and recovery.
The US6 gateway phase stays disabled until its separate release gate passes.

### Notes

- Tasks citing `data-model.md` use it as the canonical source for field constraints; do not
  duplicate or weaken them.
- Keep the control service to the modules T001 deems necessary; if an all-route boundary is not
  feasible, stop instead of adding proxy layers or a fork.
- Do not commit credentials, rely on mutable image tags, or enable MCP runtime access in the
  registry-first release.
