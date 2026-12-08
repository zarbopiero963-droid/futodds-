# E19 synthetic API-to-existing-warehouse parity gate (V2 preparation)

Two offline inputs represent projections into **the same registered contract**,
not a second warehouse, transport or live API. V2 accepts only
SYNTHETIC_OFFLINE_ONLY, canonical JSON evidence. No providers, account keys,
network, storage, date replay, labels or ETL are used by the comparator.

The caller supplies a separately expected SHA-256 for a canonical manifest
with the UTC date, absolute seal time, maximum arrival delay, independently
expected level identities, and required projected payload paths and types.
These are not derived from the overlap between the inputs. If the external
schedule or schema is itself inaccurate, matching projections do not prove
complete real input.

Identity is exact: dataset date, match namespace and ID, capture UTC second,
capture ordinal, market, selection, canonical line, side and price level.
MATCH_ODDS accepts exactly HOME, DRAW or AWAY and requires an explicit null
line. OVER_UNDER accepts exactly OVER or UNDER and a canonical textual
nonnegative whole/half goal line such as "2.5". Those are fixture semantics,
not provider mappings; they do not model handicaps, quarter lines or actual
runner/selection identifier catalogs. Three fixture selections may share the
same capture/side/level without collision. Changing or omitting a line or
selection cannot be hidden behind the capture ordinal.

Both sides must include all registered identities without gaps, duplicates,
unscheduled levels or out-of-scope dates. Arrival timestamps are independently
checked against capture, the registered lateness and seal; they are not
included in equivalence because transport delays may differ. The exact same
required projected paths must be present at every level, with the types
declared in the independent manifest. This catches mutual omission of a
required container/leaf. Explicit null is allowed only by the declared type
and never substitutes for absence. Optional missing vs null still mismatches.
Required paths use object keys; array elements are compared in order with
multiplicity but are not independently typed by this fixture schema.

Return values are aggregate counts/digests only. Stable Python JSON sorts object
keys, not arrays, and preserves bool/int/float and signed zero distinctions
without claiming cross-language numerical equivalence. A positive result is
semantic equality of the tested projection only, not binary equality of
unprojected data or science, real provider authenticity, PIT provenance,
production scheduling, or API equivalence. Capture timestamps can be
historical/backfilled. Independent admitted schema, source custody, verified
transport and V6/warehouse gates are required before authentic deployment.

Reproduce with Python stdlib in the repository:
    python3 -B -m unittest discover -s audit/v6_parallel_prep/e19 -p 'test_*.py'
