# Private incremental sidecar port contract

`tick(journal)` never controls the worker and does not own polling or cloud
credentials. It performs at most one generation. Index is the exact observed
zero-based next inventory index. The aligned 113→114 authenticated QA result
proves object storage/reconstruction only; it is not the following interface
qualification or evidence of permanent automatic uploads.

- **export_observed()**: use the strict snapshot exporter on read-only state,
  writing only to a separate private filesystem. Return exact TAR bytes and
  digest only after SUCCESS and a fresh destination read; never after stale,
  uncertain fsync or refused export. Skip a benign stale observation only if it
  is byte-identical to the existing current tip. Inspect an explicit multi-gap
  through separate full-snapshot review; never synthesize missing observations.
- **read_tip(cursor)**: independently authenticated receipt by exact cursor,
  retaining history. Verify closed receipt, expected authority/environment
  namespace, externally held tip pin or path from a pinned anchor, custody
  hashes/objects and receipt parent chain; reconstruct exact archive for existing
  deltas. Availability of a same-named object alone is not trust. Do not select
  newest by filename/time. Reject duplicate/fork, aliases, unmatched pin.
- **stage/read staged**: digest-keyed, private, immutable, bounded content,
  atomic/fsynced, retained for ambiguous upload. No re-export on retry.
- **upload_reserved(intent,descriptor,bytes)**: durable single intent, bind
  namespace + digest + length + stable reservation before external side effect,
  resume only that exact object, no duplicate create on ambiguity, separate
  object from tip. No secret URL/token in controller journal, descriptor or log.
- **read_object**: independent readonly credentials, verify approved owner-only
  folder + no public/cross-user permissions, exact named identity, non-trashed
  ordinary object, download entire object within cap and compare content.
- **commit_tip(parent,expected,receipt)**: publish immutable receipt only after
  independent artifact readback + complete cold reconstruction **and**
  linearizable compare-parent or equivalent externally fenced single-writer
  custody plus conservative fork refusal. On retry of identical committed child,
  reread/verify and return the same SHA. On uncertainty return None, never
  blindly append. Discovery catalog is private and not authority: independently
  retained SHA (or independently verified root-to-tip chain), detect rollback,
  fork, duplicate, dangling links. Listing, names or nullable Drive ETags alone
  do not implement a CAS. Do not pretend successful delta QA qualifies this port.

A receipt contains object ID and hashes and is not public; restrict permissions.
Supervision must impose a finite deadline per port and a cap on retries/observed
lag, preserve pending journal and artifact across process restart, and surface
consecutive pending/gap outcomes; do not unlock or advance live state. Day gaps
remain historically open even if a separate verified full snapshot later closes
custody risk.
