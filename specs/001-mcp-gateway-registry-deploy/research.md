# Phase 0 Research: Internal Agent Extension Registry

**Date:** 2026-11-30
**Scope:** Close product, identity, security, deployment and operational decisions needed to
plan the registry-first delivery. Product-source audit used upstream commit `98d2407` (latest
release observed: `1.39.0`); the local trial was pinned to `1.39.0`.

## Summary decision

Proceed with a **conditional registry pilot** of MCP Gateway & Registry using
`DEPLOYMENT_MODE=registry-only` and initially `REGISTRY_MODE=full` to retain the required
registry features for skills, instructions, prompts, agents and Plugins. Do not publish MCP server records or endpoints, and do not
enable its MCP runtime in the first release. Its identity integration, UI, agent access,
lifecycle permissions and installation adapters are valuable reuse, but the upstream product
alone does not meet the security admission and distribution requirements.

The pilot must implement and prove a narrow BC Gov-owned admission and distribution boundary:

1. Accept immutable source references only, calculate the content digest itself, scan the
   complete submitted bundle with replaceable scanners, and fail closed before review.
2. Record owner approval against that exact digest and prevent promotion of changed content.
3. Ensure all human, agent and direct-content delivery paths pass an authorization and
   quarantine check; isolate upstream routes so users cannot bypass that boundary.
4. Prove the upstream product and any narrowly scoped control component run under OpenShift's
   assigned non-root UID, with telemetry disabled and egress controlled.

Before feature implementation expands, run a focused feasibility spike for these four
conditions. If the distribution boundary requires a broad fork, duplicated authorization
system, or an unmaintainable parallel registry, stop and compare a different product rather
than waiving the security gates. The remaining user-facing MVP is a registry; the gateway is a
later, separately gated phase.

## Decisions and rationale

| Topic | Decision | Rationale | Alternatives considered |
|---|---|---|---|
| Product | Pilot MCP Gateway & Registry, conditionally; do not make an unconditional adoption decision. | Trialed features reduce time-to-value, but the source audit confirms gaps in exact-revision admission, complete fail-closed scanning and disabled-content delivery. | Build the old custom catalogue; adopt product without controls; select another product. Native-only fails requirements; rebuilding is premature; alternative selection remains the fallback if the feasibility spike fails. |
| Registry deployment mode | Use `DEPLOYMENT_MODE=registry-only` and initially `REGISTRY_MODE=full` to retain the Skills and Agents registry features. Do not publish MCP server records/endpoints before the gateway phase; block MCP server registration/retrieval at the API boundary, and hide unusable MCP UI actions for clarity. | Upstream registry-only mode disables gateway proxying, not direct connections. `REGISTRY_MODE=full` is needed for multiple catalog features, but its flags are UI-only and APIs remain active. The server API guard and hidden UX are separate acceptance tests; hiding navigation alone is not security. | Enable gateway now; allow direct MCP discovery while waiting for the gateway; use skills-only mode and lose required agents/other extension support. |
| Admission | A BC Gov-owned admission service or equivalent gate is authoritative; built-in scanning is secondary. Accept full immutable source revisions only, scan all files and bind results/approval to the digest. | The registration gate is pre-persist but does not receive a content hash. Upstream scanning is asynchronous, only downloads `SKILL.md` for URL-based skills, and scanner failure does not block by default. | Trust built-in scanner; scan only `SKILL.md`; accept mutable branch URLs. These fail coverage, fail-closed or reproducibility requirements. |
| Approval | Maintain an approval record keyed to the computed digest; reject changed bytes and require a new scan and review. Restrict publish permissions to the separate owner role. | Upstream status promotion is separate from registration, but approval does not bind to a content revision; updates do not reset approval or rescan. | Treat lifecycle status as sufficient approval. This permits changed content to retain its prior approval. |
| Distribution containment | Require a tested all-route guard or a minimal upstream content-route fix, with network isolation preventing direct access around it. Keep adapter-side digest and lifecycle checks as defence in depth. | The content route ignores `is_enabled`; hiding an item from search is not quarantine. The chosen enforcement approach is a feasibility question, not yet proven. | Trust disable/hide state; use only client adapter checks; expose upstream direct routes. Each leaves a direct retrieval bypass. |
| Identity | Use Pathfinder/BC Gov shared SSO in hosted environments; accept every credential type the service identifies as a valid Government of BC credential. Map current identity groups/client roles to marketplace actions, and verify an IDIR-credentialed staff member can receive contributor access. Use isolated synthetic identities locally. | Matches the user clarification and supports credential diversity while separating baseline access from contribution/review privileges; the constitution specifically requires an IDIR staff contribution path. The tenant reference uses the `standard` realm and `client_roles` claim. | IDIR-only access; user-managed local role files in production. IDIR-only is narrower than requested; local role assignment is not an authoritative production source. |
| Local development | Docker Compose with product, persistence, scanner/control component and isolated test identity provider; no external credentials. | Spec requires one-command local operation without external accounts. A local Keycloak setup was exercised in the product trial; a private Keycloak is not the hosted production identity service. | Depend on Pathfinder for every local run; hard-code sample accounts in production config. |
| Hosted deployment | GitHub Actions builds/scans and proposes immutable image references; Argo CD reconciles namespaced manifests from the approved GitOps repository. Use dev→test→prod review and Git-based rollback. | Developer Hub recommends Actions for build and Argo CD for deployment; the tenant reference uses environment branches and promotion PRs. CI should not run cluster deployment commands. | CI directly deploys with cluster credentials; mutable `latest` tags; unmanaged manual Helm release. These weaken separation, reproducibility or rollback. |
| OpenShift identity | Do not hard-code UID or `fsGroup`; test the actual image with an arbitrary non-root UID and platform-assigned storage identity in a dev namespace. | The upstream chart pins UID/GID 1000, and runtime entrypoint writes to paths owned by that user. DevHub describes random OpenShift UIDs. The existing tenant repo disables subchart security contexts but is not proof of product compatibility. | Assume `runAsNonRoot` is enough; request a broad `anyuid` exception. Neither proves secure compatibility. |
| Telemetry | Set `MCP_TELEMETRY_DISABLED=1` and verify outbound egress is blocked or explicitly allowlisted. | Telemetry is enabled by default and sends a startup ping and heartbeat. A config flag exists, but network egress provides an independent check. | Rely on default behaviour or an unverified env setting. |
| Updates and rollback | Pin images by digest or immutable version; Renovate proposes updates and auto-merges them when all scans and checks pass; Argo CD Git history is the release state. Roll back automatically to the last known good release on failed health checks or poisoned dependencies; when rollback is unsafe, stop rollout, preserve evidence and escalate. Keep migrations backward-compatible and test restore. | The constitution requires automatic application and safe rollback. Tenant GitOps demonstrates staged promotion and Git-based recovery; its reusable scan workflows are not wired into the workflow and several provided templates are old or non-blocking. | Blind auto-deploy `latest`; manual-only update merges; copy tenant workflow without review; claim rollback can restore incompatible database state. |
| Product-facing terminology | Use **Specialty** for a domain-owned group; map an upstream “collection” to Specialty in UI and documentation. | The repository glossary defines Specialty as a domain area with domain-team ownership. | Use “collection” everywhere and create a second term for the same governance concept. |
| Specialty provisioning | Provision Specialties from identity-service groups named `/registry/specialties/<slug>`, with owners in an `owners` subgroup and display name/purpose from group attributes. Sync on a schedule and at sign-in; renames update, losing the last owner marks it ownerless, deleting the group retires it (hidden, closed to new work, content retained for reassignment) and recreating the group reactivates it. | The user requires dynamic add/remove/modify without code changes. Group membership is already the authoritative source for owner rights. | Static Specialty YAML; an administrator UI separate from identity groups. Both create a second source of truth. |
| Incident communication | MVP: disable distribution, show an in-app withdrawal banner and update-check warning, and let responders export retrievers for direct outreach. Push channels come later. | The user wants a simple MVP; containment is achieved by stopping new pulls, and the retriever list allows direct outreach. Audit records keep enough detail to add a notification integration later. | Notification outbox and pluggable sinks now (over-engineered for the MVP); hard-coded email or chat. |
| Scanners | Use several pluggable scanners with modes `required`/`advisory` and actions `inform`/`contain`; default `inform`, at least one `required`. Trial the upstream skill scanner, custom YARA/regex prompt-injection rules and secret scanning. | The user does not require specific scanners or strict thresholds; the constitution still requires a completed scan and automatic containment of confirmed malicious content. | Single scanner; block on every finding; no required scanner. |
| Platform target | Use `<LICENSE_PLATE>` and `<TENANT_GITOPS_REPO>` placeholders and stage GitOps content under `gitops/` in this repository. | Neither is provisioned yet; staging enables chart rendering and policy checks now. | Wait for provisioning; deploy from this repository directly, which the platform Argo CD does not allow. |

## Upstream evidence

The upstream code/docs audit confirmed the local trial findings and established additional
limits. The local interactive trial record is [gateway-registry-trial.md](../../research/gateway-registry-trial.md).

### Revision approval and content integrity

- The product calculates per-file and composite SHA-256 integrity values, but does not use them
  as approval identity. The content version is a truncated hash of `SKILL.md`
  ([skill_service.py](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/registry/services/skill_service.py#L1050-L1112)).
- Updating a skill refreshes its content hashes without resetting active status or forcing a
  rescan/review ([skill_routes.py](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/registry/api/skill_routes.py#L1307-L1448)).
- URL-backed content is fetched live from its source; branch URLs are mutable. A registration
  gate runs before persistence but receives sanitized metadata, not the fetched digest
  ([registration-webhooks.md](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/docs/registration-webhooks.md)).
- Therefore the pilot must reject mutable refs, calculate and store a BC Gov digest, and prove
  that bytes served later match that digest. The difference between the gate's fetch and
  registry's fetch is a time-of-check/time-of-use risk unless references are immutable and
  delivery verifies content.

### Scanning and containment

- The built-in scanner calls a fixed `skill-scanner` CLI; it has no custom YARA/policy threshold
  passthrough. For URL-based Skills, the scan path downloads `SKILL.md`, not the complete
  extension bundle ([skill_scanner.py](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/registry/services/skill_scanner.py#L194-L277)).
- Upstream scans asynchronously after persistence. Scanner failure does not block by default;
  configuration exists to block on scan failure. The built-in verdict treats medium findings as
  safe ([skill_routes.py](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/registry/api/skill_routes.py#L1806-L1870),
  [config.py](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/registry/core/config.py#L811-L854)).
- A disabled Skill's content route does not check `is_enabled`; the product can hide it from
  listings yet still serve a direct content URL
  ([skill_routes.py](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/registry/api/skill_routes.py#L665-L735)).
- Consequently, built-in scanning is a secondary signal, not the admission gate. Quarantine
  must be enforced at every delivered content route, with direct-route and bypass tests.

### Identity, mode, telemetry and deployment

- Keycloak supports group-to-scope mappings and asset-level permissions
  ([auth.md](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/docs/auth.md#L100-L134)).
  Keep the API auth-request check enabled; an upstream setting can disable it.
- Upstream supports `DEPLOYMENT_MODE=registry-only`; MCP proxy/gateway access is unavailable in
  that mode. The UI exposes a direct `proxy_pass_url` and clients are expected to connect
  directly to MCP servers. `REGISTRY_MODE` choices include `full`, `skills-only`,
  `mcp-servers-only` and `agents-only`; the docs state they are informational UI flags and all
  APIs remain active regardless. Use full mode to retain multiple registry features, but block
  MCP server registration/retrieval through authorization or the guard and test direct API
  calls. Hide the MCP UI action for clarity; do not treat that as a security control
  ([registry-deployment-modes.md](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/docs/registry-deployment-modes.md)).
- Telemetry is enabled by default; `MCP_TELEMETRY_DISABLED=1` disables it
  ([TELEMETRY.md](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/docs/TELEMETRY.md#L36-L52)).
- The chart sets UID/GID 1000 and the image/entrypoint writes to paths owned by that user. An
  arbitrary OpenShift UID is not demonstrated
  ([deployment.yaml](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/charts/registry/templates/deployment.yaml#L95-L108),
  [registry-entrypoint.sh](https://github.com/agentic-community/mcp-gateway-registry/blob/98d2407/docker/registry-entrypoint.sh#L138-L211)).

## BC Gov platform integration evidence

Detailed line references and source snapshot limitations are recorded in
[deployment-auth-integration.md](../../research/deployment-auth-integration.md). The developer
portal is a JavaScript application; research used its markdown source in
`bcgov/platform-developer-docs` and may lag the rendered site.

- Developer Hub describes OpenShift as assigning random UIDs and recommends unprivileged
  containers. It recommends GitHub Actions for builds and Argo CD for deploys.
- Argo CD consumes the tenant GitOps repository and is namespace-scoped. The registry deployment
  must not expect CI to run cluster commands or manage cluster-scoped resources.
- The tenant reference uses dev/test/prod environment branches and reviewed promotion to prod.
  Pin image references; `latest` makes rollback ambiguous. Database rollback requires compatible
  migrations and separate data recovery.
- Pathfinder SSO supports OIDC and multiple Government of BC credential paths. The tenant
  example uses environment-specific issuers, the `standard` realm and `client_roles` for roles.
  Required app roles and local redirect URI support are not yet established.
- The tenant repository's reusable security workflows are not wired into its promotion pipeline;
  some referenced scans are commented out or non-blocking. Review and pin adopted actions,
  require blocking security results, and cover every actual project directory.
- Exact SCC, PVC `fsGroup` behaviour, SSO role claims and whether this workload needs a new
  license plate/project set require confirmation with platform owners.

## Open assumptions that become explicit validation work

1. **Distribution guard feasibility:** enumerate every browser, API, direct URL, agent and
   workstation delivery path and demonstrate that quarantine blocks each without a bypass.
2. **Admission service maintenance cost:** estimate scanner integration, owner approval and
   content-verification effort. Reject a design that duplicates the registry or needs ongoing
   broad upstream merges.
3. **Credential and role mapping:** test supported Government of BC credential classes and
   agree the role/group claims for contributor, Specialty owner, responder and operator.
4. **OpenShift compatibility:** run the product and control component with arbitrary UID,
   persistence and probes in a representative namespace; no `anyuid` exception is assumed.
5. **Operational scale:** the spec lacks expected user count, concurrency and content volume.
   Establish a pilot baseline and capacity envelope before general availability.
6. **Client matrix:** verify each promised workstation installation route and identify clients
   that require manual installation or are unsupported.

## Alternatives retained

- **Use upstream without an admission/distribution layer:** lowest initial work, rejected for
  launch because revision approvals, scanner blocking and quarantine are not enforced.
- **Fork the product broadly:** can modify all internals but risks upstream update burden and
  conflicts with automatic maintenance; not selected unless a small upstreamable fix is proven
  necessary.
- **Front the product with a separate guard:** preserves upstream release flow and centralizes
  policy, but adds a service and may not see every route. Selected for feasibility testing, not
  assumed secure until route/bypass tests pass.
- **Replace it with a new custom registry:** full control but duplicates mature product UX,
  identity and adapters; fallback only if product hardening proves disproportionately complex.
- **Use registry-only while exposing direct MCP connections:** rejected. A catalogue that hands
  out server endpoints enables ungoverned runtime access and would contradict the future gateway
  requirement.
- **Use the skills-only UI flag as the MCP security boundary:** rejected. The upstream docs say
  API routes stay active regardless of `REGISTRY_MODE`; server registration/access must be
  enforced independently.
