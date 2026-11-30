# Registry Interface Contract

This contract defines user-visible behavior independently of upstream URL and payload choices.
The deployment plan must map it to supported upstream interfaces or provide a narrowly scoped
adapter. No caller may bypass the authorization and distribution rules by using an upstream
administrative or content URL.

## Actors

- **Marketplace user**: Any person with a valid Government of BC credential.
- **Contributor**: A marketplace user with contribution permission.
- **Specialty owner**: A contributor authorized by the Specialty's current owning group to
  review and manage its Extensions.
- **Security responder**: A user authorized to quarantine, release or revoke content.
- **Agent/client**: A workstation tool acting with the same effective identity and permissions
  as its signed-in user.
- **Platform administrator**: An operator with explicitly assigned platform-level permissions.

## Required operations

| Operation | Preconditions | Required result |
|---|---|---|
| Browse/search | Valid Government of BC credential | Return only published, non-quarantined Extensions and visible provenance/review state. |
| Read/download/install | Valid credential; Extension is published and not quarantined | Deliver the exact approved Revision; verify its digest before install. |
| Install Plugin | Valid credential; Plugin manifest and all included Extensions are approved and not quarantined | Install exactly the Extension revisions pinned by the approved Plugin manifest; reject the whole install if any component is unavailable. |
| Submit | Valid credential and contributor role | Create an isolated Submission and start required scans; do not make it discoverable. |
| Review | Active Specialty-owner membership; reviewer differs from submitter | Record approve/reject decision against the exact Revision digest. |
| Quarantine | Security-responder role and reason | Grey out the listing with its status; deny content, direct-link, download, install, update and agent routes for target; raise a responder alert; record event. |
| Release/revoke | Security-responder role and reason | Record the resolution; release only after required re-scan/review policy is satisfied. |
| View incident trace / usage | Security-responder or platform-administrator role | Show revisions, scan/approval history, and the users and tools that retrieved each revision or last reported it at an update check; export as CSV/JSON. |

## Invariants

1. Anonymous and non-Government-of-BC identities receive no content or metadata.
2. A credential grants baseline marketplace access, not contributor, owner or responder rights.
3. Agent and workstation requests are authorized as the associated user; no shared anonymous
   distribution token grants broader access.
4. Only approved immutable revisions are downloadable. The returned bytes must match the
   approved digest.
5. Any changed bytes create a new revision and require new scans and approval.
6. A Plugin manifest is scanned and approved like other contributed content; its component
   Extensions must each remain approved at the pinned digest.
7. Quarantine overrides every published state and invalidates direct links and cached retrieval
   routes as quickly as the five-minute spec target.
8. Every operation records the actor, action, result, time, target and revision digest where
   relevant.
9. Errors distinguish authentication, authorization, unavailable content, quarantined content,
   digest mismatch and temporarily unavailable registry/scanning without exposing protected
   content.

## Contract verification

Exercise every operation through the web UI, agent query path, workstation installer and direct
content URL. Tests must include an uncredentialed user, each supported Government of BC
credential class, an IDIR-credentialed contributor, wrong-role users, stale owner membership,
changed content, scanner failure, quarantine and released/revoked content. The product-specific
route and response mapping is captured after upstream interface discovery during implementation.
