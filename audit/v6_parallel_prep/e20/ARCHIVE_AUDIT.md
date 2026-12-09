# Offline normalized-archive mathematics audit

Linux, Python 3.11+ (tar data filter), Git and FUTODDS locked dependencies.
Uses no provider, remote synchronization, paid compute or AI. It reads only
local normalized snapshots, never original Parquet, MASTER or worker state.

```sh
umask 077
mkdir -p -m 700 ./private-audit
python -B ./audit/v6_parallel_prep/e20/e20_archive_audit.py \
    --repo /path/to/futodds --candidate <40-hex-commit> --tree <40-hex-tree> \
    --ledger ./private-audit/evidence.sqlite \
    --manifest <64-hex-manifest-sha> /path/to/normalized-manifest.json
```

Use one to sixteen manifests per batch. For an unattended local service, use
`--inventory <trusted-sha> <json-file> <archive-root>` in place of
`--manifest`. The owner/operator supplies a digest from an already authenticated
approval record. Its JSON schema is `FUTODDS_LOCAL_ARCHIVE_INVENTORY_V1` with
`manifests` entries of `relative_path` and `sha256`. Update this trusted
inventory as verified snapshots arrive and repeat with a Linux scheduler.
The CLI does not discover, qualify or download new archives by itself.
For content-addressed single-file products from a previous isolated QA
qualification, also provide `--qa-checkpoint <trusted-sha> <local-qa-checkpoint>`.
Partitioned match-snapshot manifests and these QA products are supported;
other layouts are not inferred from filenames.

The CLI checks part bytes and content hashes before using new **or cached**
evidence, validates the requested Git tree and runs the tracked source in a
temporary export. A private local SQLite key binds exact candidate, tree,
manifest, runner, arithmetic kernel, interpreter version and package
versions. Changed pins trigger recalculation. No production services are
deployed by this command. Keep the directory and ledger private; only redacted
technical aggregates may leave it. Local SQLite is not a remote, anti-rollback
or cross-host custody system. A failed manifest is not a formula discrepancy.

Only IDs **1, 2, 8 and QR04** are wired. They use observed score summaries
from end-of-game-capture rows, grouped by archived league identifier, with a
minimum of three matches per day/cohort and support checks. Expected values
come from Decimal recurrences, convolution and moment-equation bisection.
PASS is arithmetic only: captures are not attested regulation outcomes, and
rates are descriptive, not PRE-MATCH predictions. Missing cohorts are
`INPUT_MISSING`; disagreement is `DISCREPANCY`; no ID is declared certified.
A report gives counts and measured kernel RSS/time, not raw match values.

## Separate CSV-derived PRE-MATCH mode

Run separately with `--pl10-manifest <trusted-sha> <PL-10-rebuild-manifest>`
and `--pl10-month YYYY-MM`, without any LIVE manifest/inventory/checkpoint.
Requires an authorized PL-9 feature-store rebuild manifest and rereads the
hash-pinned `matches_prepared.parquet`. This is a **CSV-derived PL-10 input**,
not the original CSV bytes or an independent validation of its lineage.
It admits only certain singleton regular FT records in the chosen source-file
month with scores and country/competition/season present. It excludes any
internal match identity repeated in that month. Internal identifiers are used
only for this exclusion: not for LIVE joins or canonical team identification.

The ledger key and report bind `PREMATCH_CSV_DERIVED_PL10` and the selected
month separately from `LIVE_NORMALIZED_PARQUET`. Outcomes are descriptive
model inputs only. There is no data merge, no claim of authenticated result
publication/cutoff, no model qualification, and no certified gate.


For a selected LIVE manifest, an independently qualified `snapshot_stats`
member can be attached with
`--xg-member LIVE_MANIFEST_SHA256 MEMBER_SHA256 FILE`. Supply that tuple
only from a trusted same-archive inventory, never by inferring an association
from filenames. ID 9 uses a separate checkpoint; adding xG does not rerun
the four score formulas on unchanged inputs. A missing xG attachment is local
to ID 9; a mismatched member is not verified. The xG pairs are positional,
descriptive input, not attested PRE-MATCH availability or side identities.
No xGA is substituted for ID 10.
