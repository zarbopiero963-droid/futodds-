# Settled journal recovery projection (design, not deployed)

Source interfaces: deployed Agent37 worker stage queue, `state.Journal`,
`worker.process/publish/cleanup`. Snapshot TAR V1 remains unchanged. This design
needs matching restore validation and a versioned schema; never add raw journals
to the existing TAR format.

## Closed owner-private projection

For a settled date only, require the cursor's proven contiguous prefix, original
checkpoint envelope digest, exact worker identity, verified receipt and cached
manifest, `cleaned is True`, and exactly matching completed manifest read-back
ID. Read these without mutating state and recheck all content/inode pins before
publish. Version a new canonical projection with its independently held digest:

| Field | Admission |
|---|---|
| schema / deployed commit / date / source journal byte SHA | exact version/commit, date from inventory, SHA of original bytes |
| identity | exactly the worker identity already reconstructed independently by the exporter: schema, private destination, source, first=false, previous, expected_previous, scratch_layout hash; no absolute scratch path captured here |
| receipt | exact closed original settled receipt (verified source, pinned manifest ref, four true integrity flags, finite certified_at from original, never minted) |
| cleaned | literal true, backed by original journal |
| manifest_readback_id | exact verified receipt manifest object ID |
| normalized digest/byte count of projection | external tip binds exact projected envelope; never call this the original journal hash |

No free-form text, no extension keys, no URL-like field, no coercion. IDs and
settlement references above are private deployment data; never publish them to
GitHub. The allowlist is grounded in the already-tested strict exporter gate; a
new projection encoder/decoder and genuine dry-restore test are not implemented
by this document. Restore on the pinned original workspace layout only. A dry
importer may reconstruct an explicitly derived canonical journal envelope from
validated values, but must not claim raw byte equivalence or authorize a worker
start: `Journal` validates canonical data and identity, and the settled worker
short-circuit reads the matching receipt, then calls cleanup and purge. For the
native profile, confirm the applicable no-op purge behavior; otherwise block a
restart pending independent review. An exact filesystem byte-image requirement
requires separately audited original byte capture, not this projection.

## Excluded

Exclude `events` (variable phase details/timing), open-ended `normalization`
and `gates`, `objects` / `native_intent`, source/product bytes and scratch
trees; pertinent product and scientific evidence survives in the separately
bound cached manifest. Do not copy separate `native-upload-*.json`, incomplete
journals, session or signed upload URLs, OAuth JSON/cache, token/header fields,
claim/lock/PID files, logs, temporary files, or spool contents. A single remote
object with no matching sealed receipt is a pending-tail triage case, not a
settled backup. Inspect it only via authorized read-only metadata; don't infer
certification, reuse an unfinished session, reconstruct a receipt, clean up, or
reprocess.
