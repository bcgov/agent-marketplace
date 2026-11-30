# Deployment / auth integration requirements — BC Gov internal agent registry

Date: 2026-11-30. Scope: primary sources only.
- **DevHub** = `bcgov/platform-developer-docs` markdown (source of developer.gov.bc.ca; the site itself is a JS SPA and cannot be fetched as text), `main` branch, read 2026-11-30. Cited as `devhub:<file>:<line>`.
- **TG** = `/Users/lkraak/Repos/tenant-gitops-461a32` (read-only; HEAD `0ee8184`). Cited as `TG:<path>:<line>`.
- **SPT** = `bcgov/security-pipeline-templates` @ `62fced1`, the repo DevHub links to for reusable workflows.
- No changes were made to TG and no deployment actions were run.

## 1. OpenShift restricted SCC / non-root

**Verified**
- DevHub says only that OpenShift assigns a **random UID** to containers. It advises setting `USER 1001` and ensuring tools run unprivileged (`devhub:kyverno.md:106-119`, example in the go-crond Dockerfile). The only other mentions are in `kyverno.md`. DevHub does **not** state the cluster SCC name or policy (searched "SCC", "restricted", "non-root", "securityContext", "anyuid", "privileged" across the fetched pages).
- TG's own Dockerfiles do not set `USER`: `TG:fett/modules/consumer/Dockerfile:1-17`, `TG:services/nrm/modules/status-update/Dockerfile:1-9` (`FROM python:bullseye`). They work in TG, which implies GID-0-writable paths are not needed or that these images only write to mounted volumes. This is inference, not documented.
- TG templates set **no** pod/container `securityContext`. The one attempt in `TG:fett/templates/postgres.yaml:60-62` is commented out ("keep OpenShift happy"). Bitnami/DefectDojo subcharts explicitly disable security contexts so the platform assigns UID/fsGroup: `TG:fett/values.yaml:56-57`, `:73-74`, `:192-195`; `TG:monitoring/values.yaml:4-8`.
- TG uses Red Hat images for Postgres (`TG:fett/values.yaml:29`, `registry.redhat.io/rhel8/postgresql-15`). DevHub steers teams to the Red Hat registry via Artifactory because it is more likely to be OpenShift-compatible (`devhub:build-an-application.md:145`).
- Kyverno (DevHub) restricts CronJobs: at least every 5 min, and PVC-mounted jobs at least hourly (`devhub:kyverno.md:29-45`). This is relevant if the registry schedules sync/indexing jobs.

**Recommendations (for the registry image/chart)**
1. Build the image to run as an arbitrary non-root UID. Use `USER 1001`, `chgrp -R 0` plus `chmod -R g=u` on writable dirs, listen on a port above 1024, and do not hard-code a UID or fsGroup in the chart.
2. Leave `runAsUser`/`fsGroup` unset in the chart. Set only `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, and drop all capabilities. These are standard Kubernetes fields and are consistent with how TG's subcharts rely on platform-assigned IDs. This was not verified against a live cluster.
3. Use persistent volumes only via PVC and keep temp/cache dirs on `emptyDir`.
4. Do not copy TG's pattern of unset securityContext as a hardening baseline. It works only because of platform defaults.

**Not determinable from evidence**
- The exact SCC (e.g. `restricted-v2`), its seccomp requirements, and whether PVC storage classes apply fsGroup.
- Whether read-only root FS is enforced.
- Confirm with a dry-run in the 461a32-dev project or with Platform Services.

## 2. GitHub Actions vs Argo CD responsibilities; promotion and rollback

**Division of labour (verified)**
- DevHub recommends GitHub Actions for build and Argo CD for deployment, since Argo CD adds observability, stability and a better security model (`devhub:cicd-pipeline-templates-for-private-cloud-teams.md:49-57`).
- Argo CD is GitOps. Changes are Git commits, and rollback is a revert to a previous commit (`devhub:argo-cd-usage.md:52`). It polls every 3 min, and an optional webhook gives immediate refresh (`devhub:argo-cd-usage.md:377-395`).
- Shared Argo CD constraints (`devhub:argo-cd-usage.md:350-366`):
  - The source repo may only be `bcgov-c/tenant-gitops-<licenseplate>`.
  - Destinations are limited to the project set's namespaces.
  - ClusterRole, LimitRange, Namespace, Node and ResourceQuota cannot be managed.
  - Therefore the registry must ship only namespaced resources.
- Optional CI write access to the GitOps repo is via an SSH deploy key stored as a GitHub secret (`devhub:argo-cd-usage.md:88-102`).
- Access is controlled by a `GitOpsTeam` CR in the tools namespace (`devhub:argo-cd-usage.md:60-86`; TG:`config/gitopsteam.yaml:1-14`).

**Working pattern in TG (verified)**
- Branch = environment: `dev` → `test` → `main` (prod). A merge is the deploy; the pipeline runs no `kubectl` or `helm upgrade` (`TG:.github/workflows/README.md:8-17`).
- Argo CD apps point at a branch and Helm values files: `TG:fett/argocd_manifests/dev.yaml:1-23` (`targetRevision: dev`, `valueFiles: values/dev/values.yaml, values.yaml`, `prune: true`, `revisionHistoryLimit: 3`).
- GitHub Actions CI (`TG:.github/workflows/promote.yml`):
  - Builds and pushes images to `artifacts.developer.gov.bc.ca/f461-gen-docker-local` (lines 249-264).
  - Waits on the Argo CD badge API (`wt-deployment-check.yml:46`, 30-minute timeout and 50-attempt cap per README).
  - Opens a dev→test PR, which is auto-merged via label `automerge` (lines 385-445).
  - Opens a test→main PR for human merge (lines 484-491). The prod environment is meant to need a required reviewer and a 1-minute wait (`TG:.github/SINGLE-MAINTAINER-SETUP.md:20-40`).
- Rollback: `emergency-rollback.yml` (`workflow_dispatch`) builds a `rollback/<env>-<ts>` branch from a chosen or previous SHA and opens a PR. Merging the PR completes the rollback (lines 14-21, 94-117, 151-154).
  - **Caveat:** `git checkout -b <branch> <old-sha>` followed by a PR to the same base restores old content only if history permits. For squash or merge-commit flows, `git revert` is safer. This is my assessment, not tested.

**Recommendations**
1. Adopt the same split. GitHub Actions builds, scans and pushes an immutable-tagged image to Artifactory and updates the version in the GitOps repo. Argo CD reconciles. CI should not hold `oc` credentials.
2. Pin images by tag or digest in the values files, not `latest`. TG's builds also push `latest` (`promote.yml:264`), which makes rollback by Git revert ambiguous when manifests reference `latest`.
3. Make prod a PR with a required reviewer. Do not copy TG's hard-coded reviewer or assignee (`promote.yml:490-491`) or the single-maintainer model.
4. Rollback means a Git revert PR on the env branch. Add an Argo CD `revisionHistoryLimit`, and plan DB migrations to be backward-compatible, since Argo cannot roll data back (design inference).

## 3. Local Keycloak / IDIR integration

**Verified**
- DevHub: Pathfinder SSO (Keycloak/Red Hat SSO) is provided through the Common Hosted Single Sign-On app. It supports OIDC, IDIR / Azure AD IDIR, BCeID, and GitHub BC Gov org logins. Integration begins with an SSO request (`devhub:reusable-services-list.md:213-229`). Cluster logins use IDIR with MFA, and platform SSO is Keycloak (`devhub:platform-security-compliance.md:143-153`).
- TG pattern, per-environment issuer in values: `loginproxy.gov.bc.ca/auth` (prod), `test.loginproxy…`, `dev.loginproxy…` (`TG:fett/values/prod/values.yaml:33`, `test/values.yaml:17`, `dev/values.yaml:17`). The realm is `standard`.
  - Dependency-Track (the API) config: `ALPINE_OIDC_ISSUER: <url>/realms/standard`, one client ID, `USERNAME_CLAIM: name`, `TEAMS_CLAIM: client_roles` (`TG:fett/templates/api-deployment.yaml:16-26`).
  - UI: `OIDC_LOGIN_BUTTON_TEXT: IDIR` (`TG:fett/templates/ui-deployment.yaml:3-9`).
  - DefectDojo gets its client secret from a Secret `defectdojo-oidc-secret` (`TG:fett/values/dev/values.yaml:40-50`) and auto-redirects login.
- Roles are mapped from Keycloak client roles to teams/groups (`client_roles` claim).

**Recommendations**
1. Request separate SSO integrations per environment (dev/test/prod). Use a confidential client for server-side apps and keep the client secret in Vault or an existing Secret. Do not commit it.
2. Authorize on a role/group claim (e.g. `client_roles`) rather than IDIR identity alone.
3. "Local" Keycloak: for developer machines use the Pathfinder dev realm (`dev.loginproxy.gov.bc.ca`, the approach in `TG:fett/values/local/values.yaml:12`). Running a private Keycloak container is not documented in the sources and is untested.

**Not determinable**
- Which client roles and claims the registry needs.
- Whether Pathfinder dev accepts `localhost` redirect URIs (configured in the SSO request app, not documented in DevHub).
- Token lifetimes, and whether the registry needs service-to-service tokens (SSO service accounts).
- The `bcgov/sso-keycloak` wiki was not fetched, so this is unverified.

## 4. Secrets hygiene — issues found in TG (do not replicate)
- `TG:fett/templates/api-deployment.yaml:6-12` and `TG:fett/templates/postgres.yaml:13-15` commit base64 credentials in Secret manifests. Base64 is not encryption (`devhub:platform-security-tools.md:~96`). DevHub says Vault is preferred (`devhub:platform-security-tools.md:100`, `vault-secrets-management-service.md:63-66`).
- Use Vault with the Vault injector or External Secrets. TG's workloads already mount `/vault/secrets/...` (e.g. consumer Dockerfile CMD). Argo CD `ignoreDifferences` on Secret `/data` (`TG:fett/argocd_manifests/dev.yaml:19-22`) supports out-of-band secrets.
- Rotate the committed values if they are real credentials. I have not reproduced them here.

## 5. Reusable security / update workflows

**TG (internal)**
- `reusable-docker-build.yml`, `reusable-promotion.yml`, `reusable-security-scan.yml` and `wt-image-cleanup.yml` are **not wired into the pipeline**. They have drifted from `promote.yml` (`TG:.github/workflows/README.md:70-79`, `:103-118`).
- The Trivy and Terrascan scans are commented out (`TG:.github/workflows/reusable-security-scan.yml:62-109`), yet promotion PRs claim scans passed. Do not rely on them.
- Dependabot weekly for `docker` and `pip` at `/`, targeting `dev` (`TG:.github/dependabot.yml:6-17`). It only covers the root directory, so per-module Dockerfiles and requirements are not covered.
- Floating action refs (`@main`/`@master`) are an open issue (README:117-118).

**BC Gov-provided**
- `bcgov/security-pipeline-templates` (linked from DevHub) offers `workflow_call` workflows:
  - build-push
  - codeql
  - trivy-container (CRITICAL, `ignore-unfixed`, `exit-code: '0'`, so non-blocking)
  - trivy-repo
  - owasp-scan (ZAP)
  - sonar-scanner
  - helm-deploy (uses `oc-login` and tailscale, which conflicts with the Argo CD deploy model)
  - Plus pre-commit, release, version and testing.
  - References: `spt:.github/workflows/trivy-container.yaml:1-22`, `helm-deploy.yaml:47-116`.
  - They use outdated actions (`checkout@v2`, `codeql-action@v1`) and `@master`/`@main` refs, so pin and update before adopting.
- Image scanning on the platform: ACS (active, access by request) and Xray in Artifactory (passive) (`devhub:platform-security-tools.md:55-85`).
- Artifactory remote repos proxy public registries and Red Hat (`devhub:image-artifact-management-with-artifactory.md:46`; `devhub:build-an-application.md:145`).

**Recommendations**
1. Fork or vendor the SPT workflows, pin to SHAs, make the Trivy image scan blocking (`exit-code: 1` on HIGH/CRITICAL fixed), and run CodeQL plus secret scanning.
2. Extend Dependabot to the registry's actual directories: pip/npm/docker/github-actions, plus the Helm chart.
3. Rely on Xray and ACS as platform-side backstops; Xray visibility needs Artifactory access.

## 6. Open items / flags
- SCC policy details: see §1.
- Keycloak client-role design and redirect URIs for local dev: see §3.
- Whether the registry will share the 461a32 license plate or need its own project set and `GitOpsTeam` (not decided in any source).
- DevHub rollback guidance for Argo CD is a single sentence (`argo-cd-usage.md:52`); `deploy-an-application.md:262` is generic. TG's rollback workflow is untested by me.
- Pages on developer.gov.bc.ca were read via their markdown sources in `bcgov/platform-developer-docs`, not through the rendered site. Content may lag the live site.
