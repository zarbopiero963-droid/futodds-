# Agent37 read-only staging snapshot export (local DR preparation)

Contract inspected against deployed Git commit
565ee5d3dfb4c200eada0279590f457abece22d2, including archive_stage_queue.py,
archive_stage_first.py, worker.py, state.py, discovery.py and science.py.
Do not start a worker or install this on any host based on this fixture proof.

Run with an independently pinned exact profile, inventory and seed receipt.
Provide two existing private owner-only directories (Linux: each terminal
directory mode 0700, no symlink component). The destination parent cannot
overlap the live state or scratch or grant references. The destination itself
must not exist; mode 0600, create-only atomic TAR publication:

    python3 archive_snapshot_export.py       --state-root <private-live-state-directory>       --destination <private-separate-output-directory>/<new-file>.tar       --profile-sha <independently-pinned-profile-sha256>       --inventory-sha <independently-pinned-inventory-sha256>       --seed-receipt-sha <independently-pinned-seed-receipt-sha256>

No scan of the workspace or use of the production lock. The only copied bytes
are profile.json (strict recognized schema, credential **references** only),
queue-inventory.json (437 exact contiguous date identities), the actually
observed canonical staged-queue-cursor.json, and the receipts with exact cached
read-back manifests for the settled contiguous prefix. The seed receipt is the
first residual and requires an external pin. Journal schema/index, orig/source,
stage destination, scientific gates and predecessor chain are validated.
Only journal hashes are included; not journal contents. No uploads, access
tokens, OAuth JSON, broader configuration, originals, segment content,
normalized data, partial tail, lock files, logs, or protected process state.
Profile and manifest metadata are owner-private and can contain absolute
references and object IDs; they must never be published or logged.

TAR uses deterministic safe allowlisted names, ordinary mode 0600 entries,
source-file bounds and a 128 MiB total body ceiling (plus TAR framing). A
manifest inside the TAR records exact member sizes and hashes along with the
actually observed cursor digest, zero-based next inventory index, sealed day
count (next minus 13), first seed pin, and authorized source/version scope.
The output prints aggregate status/counters/digest only. An uploader with
separate verified backup-only custody can integrity-check TAR/allowlisted
members and index against external trusted pins, without loading sensitive
profile contents or using its grant references. It must not infer ownership
from the archive or destination name.

The live cursor and all read files (including verification-only journals)
are reread and compared before publication. Any stale/hash/missing/symlink
boundary refuses, cleaning only this exporter's private temp output. No live
metadata file is changed (owner Linux source reads request NOATIME). This is
a bounded stable observation before publication, not a distributed snapshot,
exclusion of active writer, verified remote read beyond cached evidence,
power-loss certification, or proof that the staging data reached MASTER.
An arriving tail not in the captured cursor is deliberately excluded. Reuse
of existing backups requires an independent exact digest check; there is no
overwrite or automatic cleanup.

For permanent increments, the separate backup transition must publish each
next sealed receipt+manifest generation create-only with externally trusted
prior backup tip/CAS and readback. A missed intermediate on-host cursor cannot
be claimed observed; any backfill must explicitly label derived checkpoint
metadata sourced from the authenticated stable prefix and bind the actual live
cursor anchor, never fabricate a receipt or certified_at. Current CLI exports
full settled prefix only. Sidecar/Drive/second-host qualification is separate.

Reproduce synthetic checks in a disposable private directory:
    python3 -B -m unittest -v test_archive_snapshot_export
