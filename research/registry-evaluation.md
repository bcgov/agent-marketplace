# Agent extension registry evaluation

**Assessed:** 2026-11-30. This evaluates the user's requested private, government-only marketplace for agent extensions, not just an MCP runtime gateway. Source discovery and alternatives are documented in [registry-alternatives-sources.md](./registry-alternatives-sources.md); the detailed gateway trial is in [gateway-registry-trial.md](./gateway-registry-trial.md).

## What the decision must satisfy

1. Governed sharing and maintenance of versioned skills, instructions, prompts, agent files and bundles; usable discovery through a UI and agents.
2. Central, extensible scanning with an enforceable admission policy, including failure handling for scanner outages.
3. Specialist ownership and review of their own content; revision-bound approval and attributable audit.
4. Incident withdrawal that blocks new delivery, plus a practical response for copies already installed.
5. Keycloak identity and least-privilege roles restricting submission and use to authorized government users.
6. Maintainable operations, updates and monitoring; the desired 90% automation level is an unverified target, not a feature claim.
7. Future governed MCP runtime access, including centrally managed server access and attributable user authorization.

**Security qualification:** a scanner cannot establish that an extension is safe. In a small controlled local trial the gateway's scanner missed one contextual policy-override fixture even under strict/behavioral options. Treat scans as signals, combine them with review, immutable provenance, least privilege and incident response, and evaluate against representative labelled cases. [OWASP's AI agent security guidance](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) also recommends controls outside the agent, scoped tools, human approval for high-impact actions and adversarial testing.

First-party documentation points to Agent Skills as a common payload across VS Code/Copilot, Claude Code and Codex, but discovery paths, native plugin layouts and lifecycle behavior differ. Portable plugins do not cover every instruction, agent or prompt format. See the [workstation integration report](./workstation-integration.md); its findings are documentation research, not live client certification. Cursor remains unverified because retrieved documentation redirected to a different product.

## Provisional recommendation

**Prioritize MCP Gateway & Registry for the next replacement pilot**, because governed MCP runtime access is now a confirmed future requirement and its local trial demonstrated Keycloak sessions, a synthetic authorized MCP call, and a denied initialization. Its skill and custom-entity trial also showed a possible shared catalogue and workstation adapter. A single platform could avoid operating two overlapping catalogues, but only if it meets the extension admission and delivery requirements: a disabled skill remained downloadable at a known URL, its scanner missed a contextual injection, and revision-bound approval was not established. This is a pilot priority, not a production decision or proof of end-to-end runtime governance.

Keep SkillHub as the skills-focused comparator: it demonstrated namespace ownership, separate review and custom scanner rules, but requires a separate solution for MCP runtime governance, an independently enforced delivery gate, and tests of Keycloak and OpenShift. If the combined gateway demands a large fork or cannot close the delivery and review gaps, compare SkillHub plus a dedicated MCP gateway on total operating cost and identity, audit and catalogue integration; two components need not mean two authoritative catalogues. Agentic Resource Registry remains a broader-asset challenger, but its live trial was blocked by organization policy.

### Comparison of attempts

| Candidate | Evidence from this evaluation | Decision-relevant limitation |
|---|---|---|
| **SkillHub** | Live namespace, separate contributor/reviewer, package delivery and yank. | Privileged publish preceded scan; `latest` fell back after yank; SSO and OpenShift not tested. Skills-focused comparator; needs a separate MCP runtime solution. |
| **MCP Gateway & Registry** | Live Keycloak roles, discovery, submission, skill adapter and mock MCP call. | Disabled skill remained accessible by known URL; scanner missed a contextual fixture. **First pilot** given future MCP runtime need. |
| **MySkills** | Live skill discovery and digest-matching bundle download. | Beta; Keycloak not established, managed installer focused on Codex; review not trialled. |
| **ToolHive Registry Server** | Live discovery of synthetic MCP, skill and plugin metadata. | Actual Git/OCI bytes, SSO, web UI and enforced scanning/review untested. |
| **AgentRegistry** | Live anonymous creation/retrieval/deletion of synthetic records. | OSS test had no effective default auth/audit; package installation and governance untested. |
| **Bifrost** | Live version management and file download/deletion. | Tested file and ZIP downloads were anonymous; enterprise identity not tested. |
| **Vercel skills CLI** | Live local skill discovery, install, update attempt and removal. | Client, not a private registry; noninteractive removal deleted an edited skill. |
| **Agentic Resource Registry** | Source review only; live startup blocked by content policy. | Broad asset candidate; identity, review, scanning and UI untested. |
| **Obot** | Source review only; runtime blocked by prohibited startup constructs. | Keycloak entitlement and user/device limits need evaluation; skill admission untested. |
| **Agentver** | Source review and incomplete scanner attempt. | No scanner verdicts or platform runtime; Keycloak and mandatory admission unproven. |

These are small, synthetic trials of specific versions, not an exhaustive product or security certification. Source-only and blocked results must not be compared as if they were live pass/fail results. The [survey](./registry-alternatives-sources.md) records the bounded searches; no search can prove there are no other reputable projects.

### Pilot design and hard gates

The first pilot should use one private gateway catalogue, a government-approved Keycloak instance, a workstation adapter, and whatever admission/delivery controls are needed to meet the hard gates below. If a separate release ledger is needed, it records exact package digests, per-file hashes, scanner/policy versions, named contributors, specialist decisions and revocation state; it is an enforcement boundary, **not a second catalogue**. The installer verifies that evidence before placing files. Apply equivalent controls when comparing SkillHub.

This design is conditional: an external gate cannot enforce policy if users can reach native downloads, storage URLs, alternate APIs, in-cluster services or cached copies around it. Inventory and test every route; restrict the backend and storage to trusted identities and networks. Privileged direct publication must not make unscanned bytes deliverable. Infrastructure administrators remain a separate trust boundary, with independent access controls and audit.

Before any real content is admitted:

1. Verify Keycloak login and government-only membership, specialist namespace permissions, offboarding and direct-route denials with separate real test identities.
2. Require all configured scans and a different specialist's approval of **the same immutable digest**. A byte change, scanner outage, timeout or malformed result must prevent delivery pending fresh evidence. Demonstrate that this holds for privileged publication and known URLs.
3. Revoke a whole package, not just its latest version; block every version and direct delivery path, preserve an attributable tombstone, and test restore. The gateway's tested disabled skill was still available at a known URL; SkillHub's tested `latest` fell back to an older version after one yank.
4. On a real supported workstation, verify inspect, confirm, hash check, safe extraction, install, local-edit preservation, update, rollback, incident warning and removal. Already downloaded, copied or offline files cannot be recalled without separately managed endpoint controls.
5. Demonstrate restricted-UID OpenShift deployment, secrets and egress controls, backups/restore, upgrades and named on-call ownership. Test the monitoring agent with hostile synthetic logs; it must not be able to approve, sign or change policy through instructions in those logs.

Before launching governed MCP runtime access, additionally test a real workstation client against an approved server: authorized and denied users and tools, group removal and token/session expiry, direct-server bypass, server disablement including existing sessions, attributable call audit, credentials, and upstream outage behavior. The previous mock call does not prove these controls. This future-runtime gate need not block an earlier extension-only pilot if that pilot does not expose MCP runtime access.

If route bypass cannot be closed, exact-byte approval cannot be recorded, or the integration demands a large fork, stop and compare a small upstream-supported change, SkillHub with a dedicated runtime gateway, or the existing draft with private authenticated delivery. Do not rely on policy wording alone.

## Gateway: key observed trade-offs

- **Works locally:** Keycloak login and separate role checks, browser/API skill discovery, pinned content and SHA-256 metadata, synthetic prompt/instruction records, separate draft submission and promotion, and an authenticated mock MCP call. A disposable adapter installed a skill and its companion files; real client invocation was not established.
- **Incident gap:** disabling a skill hid it from search and the contributor's browser, but that same user could retrieve its known content URL, and an installed local copy was unchanged. Do not equate catalogue hiding with blocking distribution or recall.
- **Scanner gap:** the bundled scanner caught an explicit injection but missed a contextual one; a custom CLI YARA rule matched the latter as medium yet the summary still read SAFE. The tested gateway integration does not expose that custom rule option or a configurable unsafe-severity threshold, and scanning of custom prompt/instruction records was not established.
- **Governance gap:** human roles and audit actions were demonstrated, but the inspected event did not bind the approval decision to a revision. The default tested workflow allowed an active source revision to change without returning to draft.
- **Operating trade-off:** Keycloak, database, registry/auth services, secrets and updates need ownership. No restricted-OpenShift deployment, comprehensive egress measurement, recovery test or 90% upkeep measurement was performed.

See the [complete gateway features and gaps](./gateway-registry-trial.md#features-advantages-and-gaps-against-the-requested-role) for evidence and source links.

## Agentic Resource Registry: attempted live trial

The public source was pinned at [`d587d73`](https://github.com/AgenticResourceRegistry/AgenticResourceRegistry/tree/d587d73df6bbdde4be2adcf4f834dca89c2902d9). **The live trial did not start:** organization content-exclusion policy denied Compose access to a trial environment file. The restriction was not bypassed; no UI, auth, scan, review or publishing behavior was exercised, and no trial services started.

Source and [test](https://github.com/AgenticResourceRegistry/AgenticResourceRegistry/blob/d587d73df6bbdde4be2adcf4f834dca89c2902d9/tests/test_ard_routes.py) inspection—not a live test—shows `/.well-known/ard.json` has no authentication dependency and still publishes a registry descriptor when public registry mode is off. When public mode is enabled, approved public resources can be anonymously discovered and eligible artifacts retrieved. For government-only use, keep public mode disabled and verify an authenticated ingress/private network boundary around all discovery and delivery routes. The source also defaults a usage-ping worker on; assess its data and disable it for any approved trial. Evidence and limits are in the session trial notes; the separate [source survey](./registry-alternatives-sources.md#2-agentic-resource-registry--broad-coding-agent-resource-governance) describes features.

## SkillHub: live trial

[SkillHub v0.2.29](https://github.com/iflytek/skillhub/releases/tag/v0.2.29), commit `f605f3a07fc96835583dcb8b9b40476d5e8ead56`, ran with the server, web, scanner, PostgreSQL and Redis on isolated trial networks. Browser HTML returned 200; an interactive UI, Keycloak and OpenShift were **not** tested. The trial used synthetic data and separate local contributor and admin accounts.

- A team namespace and membership worked; the contributor's unauthorized membership change returned 403. A contributor submitted a version that entered scanning and a pending review; self-approval was denied (403), and admin approval was denied while scanning (400). After a clean scan, a different admin approved (200), with submitter, reviewer and `HUMAN` decision recorded. This demonstrates one review path, not all role policies.
- A skill package carrying synthetic `.instructions.md`, `.prompt.md` and `.agent.md` files returned all three byte-for-byte; a narrowly scoped proof copied them to disposable client paths. That proves a viable adapter path, **not** first-class type search, a safe general installer, runtime activation or update/rollback semantics.
- Publishing a new version and downloading an old version worked. Yanking version 1.1.0 made its explicit download fail (400), but `latest` fell back to 1.0.0. Incident handling must identify and yank every affected version, and installed files remain outside demonstrated control.
- An admin's direct publication returned `PUBLISHED` before its asynchronous scan completed. Do not assume all publisher roles are subject to scanning and separate review. A contributor could withdraw a pending update only after scanning finished. Full-stack scanner-outage behavior was not tested.
- Documentation and source provide a scanner interface and OIDC integration, but replacement scanner integration, Keycloak group mapping, revision-bound audit retention and arbitrary-UID OpenShift deployment remain unverified. A configuration example was restricted by the organization content-exclusion policy and was not accessed via another route.

The trial container services and networks were stopped; synthetic data and generated trial credentials remain in isolated, Docker-privileged-accessible volumes. No general production-readiness conclusion follows from this local API trial.

### SkillHub scanner: separate live trial

The pinned scanner service completed 57 sequential synthetic requests plus a concurrency check, using an offline deterministic configuration rather than all default deployment analyzers. It detected the explicit injection but missed the contextual one in balanced, strict and permissive modes. It inspected bundled `.instructions.md`, `.prompt.md` and `.agent.md` files, but balanced-policy documentation filename suppression caused identical injected text in an `example` file to be missed; a neutral filename was detected. These few fixtures do not measure real-world detection rates.

Custom YARA rules and YAML policy loaded without rebuilding and caught the contextual fixture after correct category/severity configuration. The stock registry adapter does not forward arbitrary custom-rule options, so a compatible scanner service or request-enriching gateway is a possible integration, **not an implementation demonstrated here**. Scanning alone is not a universal admission gate: in addition to observed privileged early publication, source inspection indicates ordinary human approval is not hard-gated on a SAFE verdict; unsafe approval was not tested end-to-end. Four simultaneous requests produced one 200 and three 503 responses with retry guidance. Full-stack outage recovery and required-engine completeness remain untested.

## Obot: inspected, runtime trial blocked

[Obot v0.28.2](https://github.com/obot-platform/obot/releases/tag/v0.28.2) combines Git-backed skill discovery with MCP/LLM gateway policy and audit. The standard image's bundled database startup script contained shell constructs prohibited in this environment, so it was inspected but **not executed**. No Obot service, UI or Keycloak login was tested.

The [MIT-licensed distribution](https://github.com/obot-platform/obot/blob/19d7b41ef85b2ab67bd85e997ac14436e7818896/docs/versioned_docs/version-v0.28.0/enterprise/overview.md) uses license entitlements: its free Community edition is limited to 100 users and 100 devices, and the named Keycloak provider requires registered Community or Enterprise entitlement. Registration was not performed. Source/docs describe skill source/group grants and Git commit references, but a custom skill prepublication scanner, delegated specialist review and complete install/approval provenance were not established. Removing source access does not remove already installed files. Gateway message filters are not equivalent to scanning skill packages before publication.

## AgentRegistry: live trial

[AgentRegistry v0.4.0](https://github.com/agentregistry-dev/agentregistry/releases/tag/v0.4.0), commit `aef65635f1dd71ecb279218a04b948801a801f84`, ran on a private trial network with synthetic data. Its tested OSS defaults accepted anonymous skill, prompt and plugin records; anonymous prompt version retrieval and deletion worked. The skill and plugin source addresses were deliberately unsupported, so they remained not ready and were **not** installed or downloaded.

Anonymous create, read and delete succeeded, and an invalid bearer token also received 200. This is the tested default, not proof that an integrated authentication provider would fail. The [OSS startup](https://github.com/agentregistry-dev/agentregistry/blob/aef65635f1dd71ecb279218a04b948801a801f84/internal/registry/registry_app.go#L62-L72) omits default authentication; the [default audit implementation](https://github.com/agentregistry-dev/agentregistry/blob/aef65635f1dd71ecb279218a04b948801a801f84/pkg/types/types.go#L147-L168) is a no-op. Keycloak, authorization providers, scanner gates, real review, attributable audit and workstation installation therefore remain integration work. The organization content-exclusion policy blocked a browser-cache path; the restriction was not bypassed and no interactive UI trial was completed.

## Bifrost: live trial

[Bifrost v2.7.0](https://github.com/maximhq/bifrost/tree/d979e72f205e5ae445002af5cd60d37ee09d22da) ran in an isolated container with synthetic data; actual requests used container loopback because the requested host port did not become reachable. Admin create, search, version shift and delete worked. Anonymous management calls returned 401, but anonymous attached-file and ZIP downloads returned 200; after deletion the tested file URL returned 404. A private authenticated proxy or network could restrict access, but per-user and specialist-group delivery enforcement was not demonstrated.

The OSS management API does not provide per-endpoint permissions; the project's Enterprise documentation describes Keycloak, roles and audit, which were not tested. No enforced independent review or skill-package scanner was established. The tested image lacked Git, so Claude marketplace routes returned 404; this does not prove a correctly configured Git-enabled deployment fails. URL-sourced attachments can be fetched when served, so version metadata alone does not establish immutable attachment bytes. Git client integration, user workflows and installed-copy removal remain untested. See the [skill repository documentation](https://github.com/maximhq/bifrost/blob/d979e72f205e5ae445002af5cd60d37ee09d22da/docs/features/skills-repository.mdx).

## Vercel skills CLI: local trial

The [source CLI at `2816232`](https://github.com/vercel-labs/skills/tree/281623211e5a315d8c60dc08bf5cd911c1d8fd46), reporting version 1.9.1, discovered a synthetic local skill, installed it and companion files into a disposable workspace, detected a local edit, and removed it. A separate instruction file was ignored. This is a useful possible **client**, not an evidenced self-hosted registry with Keycloak, centralized scanning or specialist review.

The local-source `update` reported no updates after the source changed; re-running `add` installed the new bytes. This does not establish remote updates fail. A noninteractive remove deleted a locally modified skill. Network-blocked `find` reported no results with exit 0 rather than clearly distinguishing a failed search. No actual agent invocation or remote installation was tested; the source CLI used separately fetched dependencies rather than the published package's verified lockfile.

## Agentver: scanner trial incomplete

The [source snapshot `ad37bc6`](https://github.com/agentver/agentver/tree/ad37bc6716f44f2e6d1cea0fd67ddcede87b2d19) describes a cross-agent client, team packages, change proposals and a local deterministic scanner. Its platform is AGPL-3.0; the CLI is MIT. The scanner was not run: its source contained execution constructs prohibited in this environment, and a bounded component test hit a filesystem access denial. Neither restriction was bypassed; no fixture verdict or distribution result can be claimed.

Source inspection indicates client scan controls can be skipped and that reviewed server routes do not by default require scanning or mandatory review for every write. Keycloak, restrictive specialist-team permissions and server-side admission remain unproved. See the [proposal workflow](https://github.com/agentver/agentver/blob/ad37bc6716f44f2e6d1cea0fd67ddcede87b2d19/apps/dashboard/src/trpc/routers/proposals.ts) and [skills API](https://github.com/agentver/agentver/blob/ad37bc6716f44f2e6d1cea0fd67ddcede87b2d19/apps/dashboard/src/app/api/v1/skills/route.ts). These are source observations, not live security tests.

## ToolHive Registry Server: live metadata trial

[Registry Server v1.5.4](https://github.com/stacklok/toolhive-registry-server/tree/21a1993fa2ab7be4c83ed961acb1b004e421b97c) ran on an isolated network with PostgreSQL. It accepted and returned synthetic MCP, skill and plugin metadata; an unsupported prompt entry returned 400. Referenced Git and OCI artifacts deliberately did not exist, so acceptance did **not** establish installation or scanning of bytes. Anonymous trial audit events recorded success and failure.

The [documented Keycloak/OIDC and claim-based authorization](https://docs.stacklok.com/toolhive/guides-registry/authentication) and the separate ToolHive client are promising for MCP plus skills, but identity, actual artifact fetch, UI and real client use were not tested. Skill/plugin files live in external Git/OCI storage; admission scanning, second-person review, content integrity and incident containment across those stores need a complete design. No native arbitrary instruction/prompt record was established; packaging and an adapter may address this. Its former Cloud UI is retired; a developer-facing web marketplace was not demonstrated.

## MySkills: live read and bundle trial

[MySkills v0.1.0-beta.21](https://github.com/jremick/myskills/tree/1872a88dbd9a792589190376fecfb5d91071d278) built and ran with synthetic seed data in an isolated network. Health, skill discovery, release listing and exact bundle retrieval returned 200; the downloaded bundle matched its advertised SHA-256. A web preview responded within the network, but no host browser interaction, new submission, review or workstation install was tested.

Its source describes digest-bound review, scanning, withdrawal and transactional updates, but some privileged authors can review their own submissions. Its managed install target is currently Codex; Keycloak login was not established. It is an Apache-licensed public beta with a small observed adoption footprint and disabled public workflows at inspection. It is a useful skills-focused challenger, not a proven drop-in private multi-client registry.

## Existing draft baseline

The [draft at `7446d217`](https://github.com/bcgov/agent-marketplace/tree/7446d21728e18c19687d15e9ad337f97f1b768ee) has explicit formats for four extension types, a static catalogue, specialty ownership and Security-owned policy. Generated [CODEOWNERS](https://github.com/bcgov/agent-marketplace/blob/7446d21728e18c19687d15e9ad337f97f1b768ee/.github/CODEOWNERS) routes all four Security paths to the specialist team, though the live review journey is unproved. Its [blocking policy](https://github.com/bcgov/agent-marketplace/blob/7446d21728e18c19687d15e9ad337f97f1b768ee/config/security-policy.yaml) lists secret patterns, hidden Unicode and undeclared network/environment/scripts; it does not list a general malicious-instruction classifier. Its [incident runbook](https://github.com/bcgov/agent-marketplace/blob/7446d21728e18c19687d15e9ad337f97f1b768ee/OPERATIONS.md#incident-response) describes reviewed removal, tombstones and notices, and explicitly says installed copies cannot be remotely revoked.

The draft's `scan_package` was also run on the same four synthetic scanner fixtures used for the gateway. The explicit injection produced an `instruction-override` **advisory** but the scan outcome was `passed`; the contextual override passed with no findings, as did the benign and defensive examples. Results were the same with no declared capabilities and with the fixture's test network/environment capabilities declared. This directly tests the scan function, not the whole contribution or publication pipeline; it does not prove a submission would bypass other controls.

The draft's repository tests and build passed, but publication and automatic merge remain disabled, real contributor/reviewer journeys are unproved, and the static public-site/GitHub design does not by itself provide the requested government-only Keycloak access. It would need a private delivery/access design and stronger scanning, not just activation of the existing site.

## What “90% automated upkeep” would mean

Define the numerator as routine, eligible operational work actually completed without human intervention; define the denominator as all routine operational work received in the same period, including failed, retried and escalated work. Count human review, incident handling, upgrades, failed scans and on-call response explicitly rather than hiding them as out of scope. Instrument a representative pilot over an agreed interval, then report task counts, elapsed human time, failure/retry rates and escalation outcomes. No candidate has demonstrated that threshold here.

An agent may propose dependency updates, collect health and scan results, open remediation tickets, retry safe work and prepare incident notices. Authorization enforcement, signing, audit retention, promotion, destructive withdrawal and policy decisions must remain independently enforced; high-impact actions need appropriately scoped human approval. Test outage and fail-closed behavior, rollback, noisy-alert rates and prompt-injection attempts against the monitoring agent itself.

Separate three update loops: platform/dependency security patches, new source revisions in the registry, and installed files on users' workstations. For each, record who proposes and approves changes, the tested immutable revision, scan results, rollout and rollback, failed-update behavior, and whether local edits are preserved. A registry health check or version feed alone does not demonstrate automatic workstation updates.

## Search coverage

The [source survey](./registry-alternatives-sources.md#search-coverage-and-limitations) records 15 GitHub searches, targeted first-party sources and screened candidates. Search indexes and project descriptions are incomplete; no finite crawl can establish that no further reputable solution exists. Stars and recent commits are discovery signals, not security or sustainability guarantees.
