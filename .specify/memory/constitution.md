# BC Gov Agent Registry Constitution

## Core Principles

### I. Security First

- Every extension contribution and subsequent change MUST be scanned before distribution.
  Security checks MUST also cover application code, dependencies, images and deployment changes.
- Confirmed malicious content and affected releases MUST be automatically contained from new
  distribution, with an incident alert and an auditable record. The system MUST fail closed when
  required scans fail, time out or return an indeterminate result.
- Scanning is evidence, not proof of safety. Required controls MUST include review, least
  privilege and incident response. Scanner policies MUST be extensible and versioned so scanners
  can be added, changed or removed without bypassing admission.

### II. Government Identity and Least Privilege

- BC government staff with an IDIR credential MUST be able to submit extensions through an
  approved identity integration. Access to discovery, delivery, submission, review and
  administration MUST be limited to authorized users and service identities.
- Authorization MUST be enforced on every access path, including APIs and artifact delivery.
  Privileges MUST be scoped to the user's role and domain, and changes to access MUST be auditable.

### III. Specialist Ownership and Accountable Review

- Domain specialists MUST be able to own and maintain collections of extensions, including
  architecture, security, privacy and data architecture collections. Ownership MUST be explicit
  and independently manageable without granting global administrative access.
- Each distributable release MUST have an identifiable contributor, immutable content digest,
  scan results and an attributable approval by an authorized reviewer other than its author.
  A content change MUST require a new scan and approval of the changed digest.

### IV. Traceable Distribution and Incident Response

- Users MUST be able to discover and share versioned skills, instructions, plugins and other
  supported agent extensions through a human-facing interface and agent-accessible interface.
  The system MUST record provenance, version, ownership and review status.
- Incident response MUST block all affected versions and delivery paths, including direct links,
  and retain an attributable withdrawal record. It MUST notify affected users and provide a
  process for removing or replacing installed copies; offline or copied content cannot be
  assumed to be remotely recalled.

### V. Simple, Accessible User Experience

- Discovery, contribution, review, installation and updates MUST provide clear, actionable
  feedback and minimize unnecessary steps. Users MUST be able to inspect provenance and
  understand the trust state before installing or using an extension.
- Supported user journeys MUST be tested with representative users and for accessibility.
  Client-specific installation and compatibility limitations MUST be explicit.

### VI. Automated Maintenance and Recovery

- Every deployed software component and dependency MUST have an identified owner and an inventory
  entry. Updates MUST be detected and applied automatically through security checks and
  compatibility validation. Failed or blocked updates MUST alert an accountable operator.
- A detected poisoned dependency MUST trigger automatic containment and rollback to a verified
  known-good release when rollback is safe. If state, data or compatibility makes rollback
  unsafe or verification fails, automation MUST stop further rollout, preserve evidence and
  escalate to an operator. Rollback and recovery MUST be exercised regularly.
- Automation MUST be observable, auditable and least-privileged. Its effectiveness, failures,
  human interventions and maintenance effort MUST be measured rather than assumed.

### VII. Reproducible, Reliable Operations

- The registry MUST run locally with Docker and deploy on-premises to OpenShift using GitHub
  Actions and Argo CD GitOps. Deployment configuration, images and dependencies MUST be
  versioned and reproducible; secrets MUST NOT be committed to the repository.
- Changes MUST include tests appropriate to their risks, including negative authorization,
  scanner failure, containment, backup/restore and deployment recovery cases. Operational
  ownership, monitoring, alerting and recovery procedures MUST be documented and tested.

## Platform Constraints

- Use government-approved identity and access infrastructure, including Keycloak where applicable,
  and honor government network, privacy, retention and data-residency requirements.
- OpenShift deployments MUST work within approved security policies and restricted service
  identities; any required exception MUST be documented and approved before deployment.
- Future governed MCP runtime access MUST be supported by the architecture. A release MUST NOT
  expose that runtime until its authorization, audit, bypass prevention and incident controls
  have been tested.
- Prefer maintained existing products and native client capabilities when they meet these
  principles. Additional services, forks and duplicated catalogues require documented
  justification and an accountable owner.

## Delivery and Review

- Specifications and plans MUST state acceptance criteria for security, usability, identity,
  ownership, traceability and operations. They MUST identify unsupported clients and asset types.
- GitHub Actions MUST run required security and quality gates before promotion. Argo CD MUST
  reconcile approved, version-controlled deployment state; emergency containment and rollback
  MUST not be silently undone by reconciliation.
- Reviewers MUST verify security and reliability evidence for the exact release, including
  scanner failure and negative-path results. Exceptions MUST identify their scope, risk, owner,
  expiry and approval; they MUST NOT silently bypass mandatory admission.

## Governance

This constitution governs project specifications, plans, implementation and operational changes.
Each review MUST check compliance and document evidence or an approved, time-limited exception.
Conflicting project guidance MUST be updated to comply.

Amendments MUST document the proposed change, rationale, impact, migration or remediation plan,
and approval by the accountable project owner. Version changes follow semantic versioning:
MAJOR for incompatible principle removals or redefinitions, MINOR for new principles or material
expansion, and PATCH for non-semantic clarification. The original ratification date MUST be
preserved and the amendment date updated for each approved change.

**Version**: 1.0.0 | **Ratified**: 2026-11-30 | **Last Amended**: 2026-11-30
