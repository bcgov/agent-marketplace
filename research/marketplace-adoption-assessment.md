# Marketplace readiness and alternatives

**Assessed:** 2026-11-30. **Draft:** [PR #65](https://github.com/bcgov/agent-marketplace/pull/65), head `7446d21728e18c19687d15e9ad337f97f1b768ee`. The original local checkout is a different prototype; this assessment uses an isolated checkout of the draft. The live site is an older development preview, not the draft.

**Correction:** The earlier recommendation against using the gateway as a direct replacement was premature. Git-based review and native installation are implementation choices, not inherently required outcomes. A [live local trial](./gateway-registry-trial.md) demonstrated registry-backed skill installation with a small proof-of-concept adapter, and custom prompt and instruction records. It did not establish the full user or governance journey.

## Executive decision

**Updated recommendation:** pause expansion of duplicate catalogue and installer machinery. With governed MCP runtime access confirmed as a future requirement, prioritize **MCP Gateway & Registry for the next replacement pilot**; retain SkillHub plus a dedicated runtime gateway and a native-only approach as comparators. The [multi-product trials](./registry-evaluation.md) found material admission and withdrawal gaps in both products. Do not commit to a replacement or two authoritative catalogues until the same user tasks, review policy, runtime controls and operating costs have been tested.

1. **Smallest viable option:** GitHub repository and normal human-reviewed PRs, native client installation/discovery, and a minimal catalogue or landing page. Test whether this is sufficient before operating custom automated publication and merge routing.
2. **Draft marketplace:** retain its catalogue, source-specific evidence, validation and native placement only where users or governance demonstrably need them. Keep automated merge routes disabled until their live authorization is proved.
3. **MCP Gateway & Registry:** the first pilot candidate now that centrally governed MCP runtime access is a future requirement. The local trial shows that static skill distribution is adaptable and a mock MCP call can be authorized, but not that the whole user journey and security requirements are met. A hybrid must not become two disconnected catalogues with no owner.

These are recommendations, not measurements of demand. Do not commit to a production OpenShift deployment, privileged SCC, fork or dual-platform operating model before the comparison trial.

## Current status and what merging changes

- #65 is draft, review-required and blocked; its listed checks were green when inspected. No Security review was requested on this draft at that time. The draft's implementation was verified locally using `UV_PROJECT_ENVIRONMENT=/Users/lkraak/Repos/ai-marketplace/.venv UV_NO_SYNC=1 make verify`: **passed**, including 550 tests, nine skill validations, link checks and an isolated documentation build.
- #63's head is an ancestor of #65. #60 is a separate implementation superseded in substance by #65, but its five commits are not ancestors; preserve its branch and review any meaningful differences. Attempts to close #60 and #63 as superseded were denied by the permission gate, so both remain open and retain their Security review requests. No branches were deleted.
- GitHub identifies #38, #40, #42, #46, #47, #49, #51 and #62 as closing references for #65. They are expected to close on merge. This is completion of their implementation scopes, not proof of deployment or runtime safety. #48, #53, #43 and #7 are not closing references.
- After merge, publication and both automatic merge routes remain **disabled**. The previously deployed Pages site may still show the older preview. See the draft's [README](https://github.com/bcgov/agent-marketplace/blob/7446d21728e18c19687d15e9ad337f97f1b768ee/README.md), [configuration](https://github.com/bcgov/agent-marketplace/blob/7446d21728e18c19687d15e9ad337f97f1b768ee/config/marketplace.yaml) and [operations guide](https://github.com/bcgov/agent-marketplace/blob/7446d21728e18c19687d15e9ad337f97f1b768ee/OPERATIONS.md).
- The last observed run of the **old** release workflow failed on 2026-11-02 because its direct push violated main's rules. The draft replaces that workflow; this historical failure is not proof the new publisher fails, but the replacement needs a live, controlled test. [Failed run](https://github.com/bcgov/agent-marketplace/actions/runs/41542936420).

**MVP judgment:** the implementation is close to an internal pilot, but not demonstrably ready for public launch. No defensible percentage is available. The biggest remaining work is independent user trials, live repository controls and publication, operational ownership, and a decision on whether a simpler product suffices. Mocks and tests cannot establish these outcomes.

## Issue disposition

- **After #65 merges:** verify the eight implementation issues above actually close and their acceptance criteria remain met. Do not close them early.
- **Keep #48 open:** independent non-writer browser/fork submissions for all four types, including Specialty owner review, remain to be demonstrated.
- **Keep #53 open:** post-merge preservation and ref-cleanup evidence remains; never delete refs without first checking reachability and exact SHAs.
- **Keep #43 open:** administrator-controlled activation, positive and negative authorization tests, publication and credential retirement remain unproved.
- **Keep #7 open** as the umbrella until the outstanding acceptance and decisions are complete.
- **Keep #37, #50 and #55 open as v2:** they are distinct, explicitly deferred work, not completed or launch blockers. #7 already groups them; closing them solely to make the backlog look smaller would hide work.
- Earlier issue consolidations already include #39 into #38, #41 into #40, #44 into #43, #52 into #51 and #54 into #53. Update stale dependency lists when convenient, but do not infer completion from a closed dependency.

## Comparison with MCP Gateway & Registry

The upstream [README](https://github.com/agentic-community/mcp-gateway-registry/blob/main/README.md) describes an Apache-2.0 registry and runtime gateway with MCP servers, A2A agents, skills, custom entities, search, authorization and audit. Its control plane and gateway use an identity provider and MongoDB or DocumentDB. Its [skills guide](https://github.com/agentic-community/mcp-gateway-registry/blob/main/docs/agent-skills-operational-guide.md) supports registering hosted skills, optional full-SHA URLs, visibility, content access and ratings.

| Requirement | Draft #65 | MCP Gateway & Registry |
| --- | --- | --- |
| Skills | Git-backed packages; native VS Code placement and verified bytes | Live trial registered and searched a SHA-pinned skill; a disposable adapter verified and placed it with companion files. Client invocation and production install/update UX remain untested |
| Prompts and instructions | First-class file types | Live trial created custom entities and placed a synthetic instruction; client recognition and metadata compatibility remain untested |
| Agents | VS Code custom-agent files | A2A runtime agents; not the same format or lifecycle |
| MCP | Out of scope | Core registry, gateway and runtime authorization |
| Contribution and governance | PR diffs, owners and policy gates; live automatic routing disabled | With enforced draft registration and separate permissions, one user submitted a draft and was denied promotion; another promoted it, with actor/asset audit entries. In the default tested configuration an active source revision could change without returning to draft; revision-bound approval evidence and admission enforcement remain unproved |
| Operation | GitHub Actions, Releases and static Pages; live publication unproved | Always-on control plane, gateway, identity and storage, with substantially more platform operations |

The upstream [admission webhook](https://github.com/agentic-community/mcp-gateway-registry/blob/main/docs/registration-webhooks.md) supports fail-closed integration. That does not by itself prove it implements this project's specific human-review, ownership, revision and publication contract. Conversely, the draft's review and static analysis do not establish that a skill is safe, useful or compatible with a particular agent.

**OpenShift:** no first-party OpenShift support or successful OpenShift deployment was established. The upstream [registry chart](https://github.com/agentic-community/mcp-gateway-registry/blob/main/charts/registry/templates/deployment.yaml) hardcodes UID/GID and `fsGroup` 1000, which may conflict with a namespace's restricted SCC; this is a source-based risk, not a tested failure. Ingress, writable paths, the database, identity, storage, upgrades and backup/restore need testing. Its [telemetry documentation](https://github.com/agentic-community/mcp-gateway-registry/blob/main/docs/TELEMETRY.md) says startup and daily aggregate telemetry are enabled by default and can be disabled. Assess data flows and third-party component licences independently before any deployment.

## Other products and adoption

- [GitHub Copilot skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) document native project/personal paths and the public-preview `gh skill` search, preview, install, pin and update flow. GitHub explicitly warns that skills are not verified. Test whether native tooling can replace the custom finder or installer for supported clients.
- [VS Code agent plugins](https://code.visualstudio.com/docs/agent-customization/agent-plugins) bundle skills, agents and MCP integrations and provide marketplace/source installation. Plugins can run local code; trusting a marketplace does not replace reviewing individual content. Compare a native plugin path rather than assuming a custom UI will attract users.
- The [official MCP Registry](https://modelcontextprotocol.io/registry/about) is a preview metadata source for public MCP servers, intended for downstream aggregators; it is not a private skills distribution product. Its security model delegates scanning to registries and downstream aggregators.

**Usability assessment:** the draft offers clear browse/install/contribute routes, labelled controls and explicit trust limits. The actual installation remains technical: identify the revision, download, verify, resolve collisions and copy into a client-specific location. Contribution through a browser requires multiple branch and file steps. The documented evidence proves placement and byte checks, not authenticated Copilot discovery or agent execution; compatibility with other workstation products and agent builders is not established. The draft search overlay's modal focus handling and result announcements require accessibility testing; contrast, zoom, screen readers and mobile layouts were not verified in this assessment.

**Prediction, not evidence:** adoption is likely to start with a small group of Copilot/VS Code champions sharing high-value, maintained skills. Native, low-friction discovery and update paths may determine whether use spreads. Expect resistance to manual installation, unclear trust labels, stale examples, login or policy friction, unsupported tools and lack of useful content. A centrally hosted gateway may attract platform and security teams with MCP needs but deter teams unwilling to operate identity, database and gateway infrastructure. No usage data or representative user interviews were available; do not treat these predictions as measured adoption.

## Trials before launch

1. **Choose and measure the baseline:** have representative developers and non-developers perform the same find, assess, install, invoke, update and remove tasks using native GitHub/VS Code tooling and the draft. Record completion, time, errors, trust understanding and support needed. Include agent-builder and other workstation products only where actual host integration can be tested.
2. **Real contribution:** non-writers submit through browser and fork paths for all four types; include a Specialty submission and verify reviewer delivery, rejected cases and clear recovery. Record #48 evidence.
3. **Client behavior:** on supported workstation configurations, test clean install, existing-file collision, changed bytes, offline/error conditions, invocation in an authenticated client, update and removal. Separate placement from actual runtime discovery. Include keyboard, screen reader, contrast, zoom and mobile checks of the site.
4. **Operations and trust:** complete #43's staged live positive and negative ruleset, signature, fork, identity and publication tests. Prove exact release-to-Pages bytes, stale/retry recovery, quarantine/removal and incident ownership. Do not enable either automated merge route until the documented bypass and hard checks are proved.
5. **Gateway spike:** build on the [local trial](./gateway-registry-trial.md); render pinned Helm charts and review SCC, images, licences and egress. In an approved isolated OpenShift project with non-production data, test restricted security, Route/TLS, approved OIDC groups, storage backup/restore, telemetry disabled, an MCP call and denied access, skill registration by immutable URL, scanning, audit, upgrades and the same user journeys. Capture operating cost and modifications. Do not grant `anyuid` merely to make the trial pass.
6. **Decision gate:** compare pilot results and total ownership cost for native-only, trimmed draft, SkillHub and gateway/hybrid. Choose a single authoritative catalogue and an accountable owner. Launch only the supported clients and asset types for which the evidence exists.

## Simplify or remove

- Defer automatic Community and dependency merging, quota and exception machinery unless measured throughput requires them; a human-reviewed MVP avoids a large live-authorization proof burden.
- Prefer existing client-native install, search and update mechanisms where a trial verifies they work; remove overlapping custom helpers only after equivalent functionality and trust evidence are demonstrated.
- Reduce first-run pages to one recommended path per audience, moving policy detail behind contextual links without hiding trust limitations.
- Do not add a full MCP gateway merely to list static skills, or build a custom MCP gateway when an existing platform satisfies the actual requirement.
- Avoid popularity, telemetry, additional extension types and multiple catalogues until there is an owner, evidence and a clear user need.
