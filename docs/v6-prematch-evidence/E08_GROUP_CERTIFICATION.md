# E08 · Same-candidate grouped review

The batch evaluator deduplicates hash-addressed evidence across components and can
verify two independently pinned files concurrently. A single independently
approved envelope may cover multiple exact per-ID bundle hashes, only for one
candidate. Each ID must pass the same existing evaluator: same reviewed evidence,
fully closed gates, exact fingerprint and separate reviewer. Unreviewed and
incomplete IDs remain open even if neighbors pass. No approval is inferred.

Use the reviewed JSON input (candidate, independent_reviewers, assignments);
each assignment has the same profile, candidate, fingerprint and evidence
fields as the single evaluator. The separately authenticated review envelope
includes candidate_sha, reviewer_id, decision and approved_bundles. Each
approved bundle lists id, bundle_sha256 and dependency_fingerprint. Pin and
store the exact review bytes in the SHA-addressed artifact directory. The evaluator
checks evidence integrity and eligibility, not reviewer identity authentication;
the caller must separately authenticate it.

With no --state, the CLI only evaluates. --state selects an owner-only
directory and commits success receipts transactionally under the existing #43
lock. Identical receipts are not inserted again. If a candidate or dependency
fingerprint changes, old records remain available but are not approvals of the
new candidate. Current-window progress counts distinct certified IDs, not jobs or
receipts. Synthetic unit tests demonstrate the grouped approval path, not two
new scientific certificates. The selector and verifier can be reused by future
catalog PRs; production and 511-slot runtime coverage remain outside this phase.

The ID21/22 cross-layer suite establishes native factory → finite score grid →
signed differences or exact score points. Negative/outside-grid handling, member
orientation and retained raw tail are checked separately from calibration or
forecast accuracy. Dated exact-candidate CI and independent evidence review
are still required before either component can be registered.
