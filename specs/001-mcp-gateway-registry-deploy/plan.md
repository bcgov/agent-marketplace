# Implementation Plan: Internal Agent Extension Registry and Governed MCP Gateway

**Branch**: `spike/mcp-gateway-registry` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-mcp-gateway-registry-deploy/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Deploy the trialed MCP Gateway & Registry as the internal extension registry rather than
rebuilding the catalogue. First delivery is the governed registry: BC Gov credential-based
access, specialist-owned extensions, fail-closed scanning and review, revision-bound approvals,
traceable distribution and rapid quarantine. Run locally with Docker Compose and on-premises in
OpenShift through GitHub Actions and Argo CD. The MCP runtime remains unavailable until its
authorization, audit, bypass-prevention and containment gates pass. Keep the upstream product
unforked unless a small, isolated compatibility change is necessary; if required security gates
cannot be met without a high-maintenance fork, stop and reassess the product choice before launch.

## Technical Context

**Language/Version**: Trialed upstream MCP Gateway & Registry release 1.39.0; implementation
language is upstream-owned, and the deployment pins an explicitly tested release. The registry
control service uses Python 3.12 to match this repository's supported runtime and tooling.

**Primary Dependencies**: MCP Gateway & Registry `1.39.0` as the pinned trial baseline,
MongoDB-compatible persistence, Pathfinder/Keycloak OIDC, replaceable full-bundle scanners,
Renovate for update automation, and verified workstation installation paths. A minimal Python
3.12 control service is expected because the upstream product lacks digest-bound approval and
direct-link denial; T001 may narrow its modules if upstream settings close a gap.

**Storage**: MongoDB-compatible persistent storage required by the trialed product; extension
content, audit data and backups need explicit retention and restore design.

**Testing**: Upstream tests plus acceptance, API/adapter contract, negative authorization,
revision-integrity, scanner-failure, quarantine, backup/restore, OpenShift deployment and
workstation installation tests.

**Target Platform**: Docker Compose for local development; on-premises OpenShift for production.

**Project Type**: Internally hosted web registry based on an existing upstream product, with
deployment configuration, security controls and workstation adapters.

**Performance Goals**: Meet the user-facing outcomes in the spec: 90% of new users find and
install an extension in under 5 minutes and quarantine prevents retrieval within 5 minutes.
Availability, scan turnaround and review time are measured during the pilot against the spec
targets rather than gated before it. Establish a capacity baseline during pilot
load testing; the spec does not yet state expected user or content volumes.

**Constraints**: Accept any credential the Government of BC identity service recognizes as a
valid Government of BC credential; role-gate contribution and review, including the required
IDIR contributor path. Fail closed on missing or failed scans. No unapproved outbound
telemetry. Verify operation under OpenShift restricted security constraints. Registry-only
deployment must not publish MCP server endpoints or permit direct runtime access. Use full
registry features for skills, instructions, prompts, agents and Plugins (T001 confirms how each maps to upstream records), but enforce MCP-server denial at the API
boundary; UI hiding alone is not a security control.

**Scale/Scope**: Initial internal pilot with at least four specialist Specialties, provisioned
dynamically from identity-service groups (`/registry/specialties/<slug>`). User volume,
concurrent use and extension count are unspecified; measure and set production capacity before
general availability. This plan covers registry delivery and future gateway compatibility, not
MCP server hosting or runtime enablement.

**Decisions from clarification (2026-11-30)**:

- Platform target: work proceeds with `<LICENSE_PLATE>` and `<TENANT_GITOPS_REPO>`
  placeholders. Chart, Argo CD and environment values are staged in this repository under
  `gitops/` and transferred to the tenant GitOps repository once it is provisioned.
- Repository: this becomes the dedicated application repository; legacy marketplace code on
  this branch is removed, and reusable content is kept as synthetic seed data.
- Specialties: provisioned from identity-service groups; no code change to add, change or remove. Deleting a group retires its Specialty (hidden, closed to new work, content kept for reassignment); recreating it reactivates.
- Incident communication (MVP): quarantine disables distribution (the listing stays visible, greyed out),
  raises a responder alert, shows a status banner in the app and at the next update check, and lets responders export who retrieved the revision
  for direct outreach. Push notification channels are a later iteration.
- MVP scope: keep it simple and iterate. There is no extension management today, so the MVP
  meets the constitutional minimums and improves security controls over time.
- Clients: VS Code/GitHub Copilot, Claude Code and Codex at launch; Agent Builder deferred.
- Scanners: none mandated. Trial several, with default action `inform` (findings shown to reviewers and responders); at least one scanner is
  `required` so admission still fails closed.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Constitution requirement | Plan gate | Post-design status |
|---|---|---|
| Security-first admission and containment | Fail-closed extensible scans, exact-revision approval, no pre-gateway MCP endpoints, and quarantine across every delivery route are launch gates. | CONDITIONAL: the design defines a narrow gate and rejects native-only controls; route-complete enforcement and scanner behavior remain to be demonstrated. |
| Government identity and least privilege | Government of BC credentials accepted; permissions enforced on every human, agent and content route; least-privileged service identities. Include an IDIR contributor path as required by the constitution. | CONDITIONAL: SSO pattern is evidenced; app role mapping, supported credentials and each negative path require acceptance tests. |
| Specialist ownership and independent review | Specialty ownership maps to domain groups provisioned from the identity service; submitter cannot approve; approval binds to immutable content digest. | CONDITIONAL: approval must be implemented outside native status alone and proven against changed content and self-approval. |
| Traceability and incident response | Audit actor, action, timestamp, outcome and digest; withdrawal blocks all direct and indirect distribution paths; an in-app withdrawal banner and update-check warning inform users, and responders can export retrievers for direct outreach. | CONDITIONAL: product audit fields and all retrieval routes need verification; quarantine guard is a release blocker. |
| Simple and accessible experience | Validate discovery and installation with representative workstation users; disclose client limitations and trust status. | CONDITIONAL: acceptance criteria exist; usability, accessibility and client coverage need trials. |
| Automated maintenance and recovery | Owned component inventory; automated, auto-merged dependency and image updates when checks pass; security gates; safe rollback, or stop/preserve evidence/escalate when unsafe; alerting; maintenance metrics; tested backup/restore. | CONDITIONAL: promotion and rollback pattern is identified; pipeline pinning, blocking scans, restore and recovery still require implementation evidence. |
| Reproducible, reliable operations | Local Docker Compose and OpenShift via GitHub Actions and Argo CD; restricted identity/security policy; no committed secrets. | CONDITIONAL: hosted pattern is known; arbitrary-UID image operation, persistence, SCC and secret integration are untested. |
| Future governed MCP runtime | Registry remains useful without runtime enablement; no server registrations/endpoints or calls until identity, authorization, audit, bypass prevention and containment tests pass. | PASS FOR REGISTRY SCOPE: registry-only mode is selected, and server registration/runtime are explicitly denied until the separate gateway phase. |

No constitutional exception is proposed. “PASS WITH CONDITIONS” items are release blockers,
not waivers; resolve them through a supported product setting or minimal owned adapter, or
reassess the product before launch.

**Post-design gate re-evaluation:** The Phase 1 design preserves all seven principles and the
platform constraints. There are no planned waivers. Security, digest-bound approval, route-wide
quarantine, IDIR contribution, arbitrary-UID OpenShift operation and backup/rollback remain
unverified release gates: the plan is constitutionally aligned, but production promotion is
blocked until the named acceptance evidence exists. Denial of unmanaged MCP server routes is
also a required pre-gateway control.

## Project Structure

### Documentation (this feature)

```text
specs/001-mcp-gateway-registry-deploy/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── registry.md
│   ├── admission-and-incident.md
│   └── mcp-runtime-later-phase.md
└── tasks.md             # Created by /speckit-tasks, not by this command
```

### Source Code (repository root)

```text
deployment/
├── inventory.yaml             # Owned component and dependency inventory (FR-039)
└── mcp-gateway-registry/
    ├── compose.yaml           # Local stack with synthetic identity and personas
    ├── keycloak/              # Local realm: personas, roles, Specialty groups
    ├── seed/                  # Synthetic demo content
    ├── platform-target.md     # Placeholders for license plate, GitOps repo, SSO client
    └── policies/              # Scanner, telemetry, network and immutable image settings

registry-control/              # Minimal admission, distribution and Specialty guard
├── pyproject.toml
├── src/registry_control/
└── tests/

client-install/                # Thin integration only where upstream/native paths fail
scripts/registry/              # reset-demo.sh, verify-restore.sh, maintenance-report.py
tests/
├── registry-contract/
├── registry-security/
├── workstation/
└── operations/

.github/workflows/             # Build, blocking scans, updates, rollback, promotion evidence
renovate.json                  # Automated, auto-merged updates when checks pass

gitops/registry/               # Staged here; moves to <TENANT_GITOPS_REPO> when provisioned
├── Chart.yaml
├── templates/                  # Namespaced resources only
├── argocd_manifests/
└── values/{dev,test,prod}.yaml
```

**Structure Decision**: Keep the upstream registry as a pinned container dependency; do not
copy its application source into this repository or maintain a broad fork. This repository
becomes the dedicated application repository and replaces the legacy marketplace layout. It owns
the Docker Compose setup, security policies, acceptance evidence, the minimal control service
and only the installation integration required to close documented gaps. The platform's Argo CD
reads only the tenant GitOps repository, so the chart, Argo CD applications and environment
values are written under `gitops/` with `<LICENSE_PLATE>` placeholders and moved there once it is
provisioned. GitHub Actions proposes immutable image references; Argo CD performs deployment. If
the guard cannot safely protect every route, the pilot pauses for a product-choice review rather
than accumulating proxy layers or a second catalogue.

## Complexity Tracking

The upstream product has three security gaps that justify one narrowly bounded integration
component: its admission hook lacks a content digest, its built-in scan is asynchronous and
incomplete for URL-based bundles, and its content route can serve disabled content. A guard may
be added only if a feasibility test proves it can gate every access path; no parallel catalogue
or broad fork is justified.

| Added complexity | Why it is needed | Simpler alternative rejected because |
|---|---|---|
| Minimal registry admission/distribution guard (expected; T001 may narrow its modules) | Enforce exact-digest approval, complete fail-closed scans and quarantine across direct and indirect delivery. | Native product settings and UI state do not enforce these controls; upstream-only would violate security-first admission and incident containment. |
| Narrow client adapter only where necessary | Deliver verified content to supported workstation tools and report withdrawals. | Native installation can be reused where it meets the exact-digest and quarantine contract; duplicating adapters without a demonstrated gap is excluded. |

No separate catalog database, general-purpose gateway service, broad product fork or MCP runtime
is included in the registry-first release.
