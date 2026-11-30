# Quickstart: Registry End-to-End Validation

This is the implementation-phase validation path. The deployment and validation commands below
are planned deliverables; they become runnable when the implementation tasks create them.
Use only the isolated local identity service and synthetic fixtures. Do not use real credentials
or production content for local acceptance testing.

## Prerequisites

- Docker Engine with Docker Compose v2.
- Git checkout of this repository.
- Network access to fetch the pinned, approved container images on first startup.
- No Government of BC credentials are needed locally; test identities are provided by the
  isolated local identity service.

## Start the local environment

From the repository root:

```sh
docker compose -f deployment/mcp-gateway-registry/compose.yaml up --wait -d
docker compose -f deployment/mcp-gateway-registry/compose.yaml ps
```

Expected: the registry, local identity provider, database and required scanner services report
healthy. The local environment uses synthetic users for a reader, contributor, Specialty owner,
security responder and platform administrator.

## Demo and user-testing mode

Use the isolated synthetic personas listed above to demonstrate reader, contribution, Specialty
review and security-response journeys. Do not enter real Government of BC credentials or use
production identity services in the local environment.

Before each demo or moderated user-testing session, restore the documented fixture state:

```sh
./scripts/registry/reset-demo.sh
```

Expected: the local registry returns to its known sample content and synthetic identities. The
reset must not change hosted environments or contact production identity services.

## Run the acceptance suite

```sh
./scripts/registry/verify-local.sh
```

Expected: all contract and acceptance checks pass, including:

1. A local user can search an approved Extension and verify its owner, Specialty, revision and
   trust status.
2. A reader can retrieve and install the approved digest, but cannot submit, approve or
   administer content.
3. A reader can install an approved Plugin and verify that it installs exactly its pinned
   Extension revisions.
4. A contributor can submit a candidate; it remains private while scanning and review are
   pending.
5. A simulated scanner failure blocks admission; a passing candidate requires approval by a
   different Specialty owner.
6. A changed revision cannot reuse a previous scan or approval; a Plugin with a quarantined
   component is not partially installed.
7. Quarantine greys out the listing and blocks content, direct-link, agent and installer-update
   routes within five minutes, raises a responder alert, shows a status banner, and lets a
   security responder export who retrieved or still reports the revision.
8. Unsupported identity and incorrect-role requests are denied without revealing metadata or
   content.
9. Local telemetry is disabled; audit events identify the synthetic actor and exact digest.
10. MCP server registration and direct endpoint retrieval are denied; no server URL is exposed
   while the governed gateway phase is disabled.

## Validate workstation installation

Using the local registry URL and an isolated client profile:

1. Select one supported client adapter and install the approved sample Extension.
2. Compare the installed content digest with the registry's approved digest.
3. Publish a new approved revision and confirm the client reports an update.
4. Quarantine the installed revision and confirm the next update check reports withdrawal and
   gives removal guidance.

Expected: the adapter installs only approved content, detects updates and refuses quarantined
content. Repeat for each client listed as supported in the registry.

## Validate OpenShift promotion and recovery

Promote a reviewed deployment change through the GitHub Actions and Argo CD test-environment
path. Before production promotion, verify:

- Image, dependency and configuration security gates pass.
- The workload runs under the cluster's restricted security policy without an unapproved UID,
  privilege or storage exception.
- Health checks pass and audit/backup data persists across pod replacement.
- A controlled failed health check returns to the last known good release within the spec's
  15-minute limit and produces an operator alert.
- Backup restore recovers extension metadata, revision digests, approvals and audit history.

Expected: only a scanned and verified image is promoted; failed verification stops promotion or
rolls back safely. Record evidence with the exact image digest and deployment revision.

## Stop the local environment

```sh
docker compose -f deployment/mcp-gateway-registry/compose.yaml down
```

Expected: local containers stop. Persistent test data remains unless a developer deliberately
removes the local test volume.

## MCP runtime status

The registry-first local environment must not route calls to registered MCP servers. Gateway
listings and runtime checks are not part of this quickstart; use the separate gated test suite
only after the future MCP phase is approved.
