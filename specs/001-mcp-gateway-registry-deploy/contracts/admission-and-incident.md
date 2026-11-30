# Admission, Scanning and Incident Contract

## Submission admission

1. The registry records a new Submission and immutable candidate Extension or Plugin revision.
2. Required scanners receive the same revision digest and complete content/manifest.
3. Each scanner result records its identity/version, policy version, outcome, findings and time.
4. A missing, failed, timed-out or indeterminate required scan blocks the Submission. It is not
   eligible for owner approval or publication. At least one scanner is required.
5. Findings follow each scanner's configured action: `inform` shows them to the reviewer,
   `notify` (the default) also emits a Notification Event to security responders, and `contain`
   quarantines the Revision automatically. A responder confirming content as malicious also
   contains it.
6. A Submission whose required scans completed proceeds to Specialty-owner review, with all
   findings visible to the reviewer.
7. Approval binds to the exact digest and is rejected if the reviewer submitted that Revision.
8. Publication makes only that approved digest retrievable.

Scanner policies can be added, removed or revised without changing the user submission workflow.
Changes to scanner configuration are versioned and audited. A scanner exception cannot silently
change a blocking result to a passing result.

## Quarantine and recovery

- An authorized responder records a reason and targets an Extension, Plugin or exact Revision.
- Quarantine immediately overrides publication state across web, API, direct link, download,
  install, agent and future MCP paths.
- A responder can identify users and client tools that retrieved the affected Revision.
- Quarantine, release and revocation emit a Notification Event naming the affected revision and
  its recorded retrievers. Events are retained and retried; channel delivery never blocks
  containment.
- Releasing quarantined content requires an explicit reason and satisfaction of the current
  scan/review policy. Permanent revocation is terminal and auditable.
- A later installer check reports withdrawal with clear removal guidance; the system does not
  claim to remotely remove already-copied offline content.

## Minimum negative-path evidence

- Scanner unavailable, timeout and malformed/indeterminate response all fail closed.
- A `contain` finding or a responder's malicious confirmation quarantines before publication.
- Approval for digest A cannot publish digest B.
- A submitter cannot approve their own Revision.
- Quarantine denies all independently exercised delivery routes within five minutes.
- Administrative scanner changes, quarantine, release and revocation are attributable and
  tamper-evident.
