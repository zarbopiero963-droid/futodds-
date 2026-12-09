# LIVE snapshot completeness (raw-mirror QA)

This read-only audit takes a privately available original Parquet and the restored
normalized `match_snapshots` product. Retrieve expected hashes independently
from the archive inventory and verified product manifest. Do not copy private
source rows or join keys into public evidence.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B e20_live_completeness.py \
  "$ORIGINAL_PARQUET" "$RESTORED_MATCH_SNAPSHOTS" \
  --source-sha256 "$EXPECTED_ORIGINAL_SHA" \
  --snapshot-sha256 "$EXPECTED_SNAPSHOT_SHA"
python -B -m unittest -v test_e20_live_completeness
```

- Require exact source-file and contiguous zero-based source-row provenance on
  every restored row and equal row coverage. Compare every same-Arrow-type
  source field, including original JSON string contents. Absent or retyped fields
  are explicitly unassessed (not silently equivalent or deemed lost).
- Count null, blank text, numeric zeros, nonfinite floats, and known JSON
  payload fields' top-level structure and parsing failures. Distinguish an
  observed empty object from a genuine zero or null. A nonempty object is not
  proof of nested field, market, or event completeness.
- A raw-mirror discrepancy is attributable to a comparison between aligned
  representations; classifying root cause still requires investigation. Null
  or empty in the original proves the recorded file lacks that root value,
  not whether the cause was provider, coverage, or acquisition.
- Within each original event ID, summarize adjacent timings from distinct
  recorded `captured_at` values and count duplicate observations. These
  are observations of the timestamp representation, not evidence of provider
  cadence, timezone, kickoff alignment, or missing snapshots.
- No checks of derived/expanded table equivalence, cross-source match
  reconciliation, model inputs, time of availability, replay quality, or
  production readiness. An unchanged field in a restored raw mirror does not
  certify consumption by any of the 511 components.
