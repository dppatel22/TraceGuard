# TraceGuard local verification

Date: 2026-11-19

## Functional and access control

The final local backend regression run reported 14 passed tests. It covered organization and role boundaries, password hashing, invalid and expired sessions, logout, account deactivation, identifier validation, movement reconciliation, concurrent stock reservation, transaction rollback, linked reversals, recall evidence, scoring, readiness and Auditor write denial. The frontend client tests and Vite build passed. TestClient emitted one HTTP client deprecation warning.

Chrome walkthroughs exercised sign-in and account management, test GS1 code generation and lookup, warehouse custody, findings, bidirectional trace, cases, unusual activity review, illustrative readiness and Auditor evidence. An independent decoder verified the DataMatrix and GS1-128 symbology identifiers and encoded content. See [the Edge mobile workflow timings](local-walkthrough.json) for the timed synthetic task walkthrough. These timings describe automated interactions in a local browser.

## Performance and recovery

The [local performance report](local-performance.json) covers 60 and 240 products/batches, with one and four simulated clients per dataset size. Each configuration made 40 requests for each of product listing, event capture, forward trace and backward trace. All 640 returned success. The trace target had six custody events in each configuration. The scoring workload reports its own duration and throughput. The measurements describe a local prototype running on loopback against PostgreSQL.

A separate local database was created from a PostgreSQL custom archive. The original and restored datasets both contained 213 custody events, 1,031 audit entries and seven applied migrations. Matching these counts checks the local restore procedure. Managed hosting recovery is pending.

## Security and hosted checks

Local defensive tests checked approved and disallowed CORS origins, restrictive response headers, secret redaction, tenant boundaries and read-only access. The npm runtime and full dependency advisory scans returned zero known vulnerabilities. The Python scan checked 43 installed packages and reported no known vulnerabilities. These results reflect published advisories available to the scanners at execution time.

Hosted deploy, HTTPS/browser-origin validation, hosted sign-in and managed recovery are pending the owner setup recorded under HT03–HT05 and HT08 in [HUMAN_TASKS.md](../../HUMAN_TASKS.md).
