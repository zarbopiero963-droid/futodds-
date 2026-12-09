# Historical PRE-MATCH coverage gap: offline intake plan

Status: SOURCE_ABSENT, no recovery performed. The 25 monthly ZIP manifests list
742 unique daily CSVs between 2024-11-11 and 2026-11-30 inclusive. Exactly
eight dates are absent: 2026-10-11, 2026-10-12, 2026-10-13, 2026-10-14,
2026-10-15, 2026-10-16, 2026-10-17 and 2026-10-18. This is not a PL10
normalization loss and does not establish that no matches happened.

If an authorized owner-provided original ZIP or future explicit provider
approval becomes available:

1. Inventory its declared source and coverage, preserve bytes unchanged, and
   compute SHA-256 per archive and per exact dated member before importing.
2. Check archive validity, unique members and provenance keys, schema,
   header versions, row width, observed clock provenance if supplied, and
   requested dates. Keep adjacent days as independent controls, not sources
   to fill the gap.
3. Build a private staging partition in isolation, record row counts and
   input/output hashes, and compare original/normalized values by explicit
   ZIP/member/row provenance. Quarantine ambiguous fixture identity matches;
   do not reinterpret a correction or a duplicate as a new fixture.
4. Replay only the affected chronological cohort with a new lineage SHA;
   preserve previously registered predictions. When published-at clocks are
   unavailable, tag outputs exploratory and do not release labels to certified
   training or count them in a formal holdout.
5. Produce aggregate evidence and seek authorization for any production
   change. No external API, purchase, data synthesis, or MASTER write under
   this plan alone.
