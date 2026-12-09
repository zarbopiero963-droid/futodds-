# MATCHPILOT PRO
Football Intelligence & Analytics

FUTODDS remains the data source and the scientific engine. This module is a
read-only presentation of archived rows. Observed decimal prices are not
current quotes, attested pre-match availability, or predictions.

## Owner-only offline archive
Use `pack_archive.py` with the authorized Parquet, verified read-only result
ledger, this checkout's dashboard assets and `offline_adapter.mjs`. Its binary
snapshot preserves exactly 272,119 physical row locations and the archived
score/1X2 projection. It excludes credentials, raw provider IDs, model files
and LIVE datasets. The owner-only HTML disables outgoing connections and can be
opened locally in a compatible browser. Do not copy it to Git or a website.
It is a fixed snapshot, not an always-updated service. Android file opening,
print/PDF and device resource use require separate handset QA. `qa_offline.mjs`
verifies navigation over the exact exported bytes with Node.

## Local site and future Sites deployment
Use the existing loopback Python server for Linux QA and the published
frontend assets. Keep the owner-only snapshots and runtime configuration
outside the checkout. The managed browser preview is transient; never bind
the current server to a public interface. For a durable private Sites URL,
an owner-scoped authenticated Worker must read a bounded, approved projection
from persistent storage or an authenticated service. An isolated mock or
local preview cannot validate a hosted grant, API update or quota. Keep
the existing unrelated MatchPilot project separate. No Sites project was
created, changed or deployed for this work.
