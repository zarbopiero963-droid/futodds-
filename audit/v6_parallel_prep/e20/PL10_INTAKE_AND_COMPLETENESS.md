# E20: private chronological intake and source completeness
The intake indexes physical PL10 rows, not certified fixture identities. It stores opaque
provisional keys, source-row ordinals and scheduled clocks. Duplicate provisional keys are
retained and flagged. A scheduled clock is not when features or scores became available.
The intake opens no outcomes or odds. Keep the owner-only SQLite and fixture key separate
from Git, restore both into a private directory for continuation, and never distribute the key.
A read-only lookup needs the ledger but not the key.

Run from this directory on Linux with the project's pinned PyArrow environment. Use the
independently verified input and manifest SHA-256 values, not hashes accepted from the input:
```sh
umask 077
python e20_pl10_intake.py --parquet "$PL10" --expected-sha256 "$PL10_SHA" --directory "$PRIVATE_INTAKE"
python e20_pl10_coverage.py "$PL10" --expected-sha256 "$PL10_SHA" > "$PRIVATE_QA/pl10-coverage.json"
python e20_live_completeness.py "$ORIGINAL" "$MATCH_SNAPSHOTS" --source-sha256 "$ORIGINAL_SHA" --snapshot-sha256 "$SNAPSHOT_SHA" > "$PRIVATE_QA/live-coverage.json"
python e20_pl10_batch.py --audit ./e20_archive_audit.py --repo "$GIT_CHECKOUT" --candidate "$FORMULA_COMMIT" --tree "$FORMULA_TREE" --ledger "$PRIVATE_QA/formulas.sqlite" --pl10-manifest "$MANIFEST_SHA" "$MANIFEST" --max-new 2
```

The audit of the PL10 derivative counts null, zero, nonfinite, blank and explicit domain
flags without attributing missingness to a cause before a source comparison. The LIVE audit
requires identical source field types and physical provenance for measured cells in the raw
mirror. It distinguishes missing/empty containers, zeros and malformed values, but provides
no assurance for expanded products. Clock deltas describe observations only; no snapshot
cadence or source clock semantics are assumed. Aggregate monthly formula receipts are not
per-match evidence or forecast scores. These commands do not update MASTER or the worker.
