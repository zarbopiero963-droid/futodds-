# First and last archived match rows

Run locally with the existing Linux FUTODDS environment and PyArrow, on an
already materialized **normalized** product whose SHA-256 comes from a trusted
manifest or verified copy. This does not fetch files, join fixtures, modify the
warehouse, or infer provenance from the name of a file.

```sh
umask 077
python -B ./audit/v6_parallel_prep/e20/e20_archive_chronology.py \
    --source PREMATCH_CSV_DERIVED_PL10 \
    --file /path/to/matches_prepared.parquet --expected-sha256 <64-hex-digest>
```

- **PREMATCH_CSV_DERIVED_PL10**: reads the configured `kickoff` column of the
  prepared product, not raw CSV. A zone-aware timestamp is shown as UTC from
  its encoded value, not as evidence that the upstream clock, actual kickoff
  or publication time is attested. A timezone-naive kickoff is not admitted
  for ordering. Nulls and timestamps outside the displayable range are
  counted separately.
- **LIVE_NORMALIZED_FIXTURES**: reads `first_captured_at` from the normalized
  fixtures product. This is the first capture for that fixture **within this
  archive**, not scheduled kickoff nor actual start. A naive capture value
  only orders its encoded wall-clock in this product and is rendered without
  a zone; it is not ordered against another source. The raw `source_time_unix`
  is not substituted unless independently qualified by a separate adapter.
- Equal clocks report the tie count and choose the smallest row ordinal of
  the pinned input for each endpoint. Results are archived rows, not merged
  or deduplicated canonical fixtures.

Default stdout contains aggregate counters/clock semantics and no endpoint
labels or exact timestamps. Use `--private-labels` only with authorized local
output to include the teams, competition, exact **stored** timestamp and row
ordinal. Do not copy that output into an unrestricted log or repository.
