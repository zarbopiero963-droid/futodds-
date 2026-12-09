# E19 — Coverage of FUTODDS sources and offline request sizing

Status: draft, no authenticated provider calls. This is a conservative schema
qualification checklist, not a FUTODDS Premium response schema or release gate.
The [official public guide](https://futodds.com/guia-vibe-coding) illustrates
`GET https://csv.futodds.com/rest/v1/games` with token authentication; the
[public site example](https://futodds.com/?lang=en) illustrates a `games`
collection and broadly mentions matches, odds and statistics. It does not specify
nested field names/types, grouping, filtering, batch size, pagination, clock,
point-in-time availability, request limits for this account, or parity with a
Parquet archive. No other API route or provider query parameter is assumed.
Neither example was invoked.

## Field families and source modes

The Parquet-side names below describe the existing DW-2/raw schema examined in
the Recovery lane, not provider fields. API paths, schema, availability and
coverage for every family are **UNKNOWN: authenticated sample required**.
No row claims full-day or 437/437 coverage.

| Family | Known archive surface, not API schema | Candidate comparison and fallback |
|---|---|---|
| Identity and competition | `event_id`, home/away/league IDs and labels; `fixtures` | Require independently attested mapping of scheme/source/version and exact tuple on both sides. Never match names alone or assume same-looking numeric IDs. Missing ID or duplicate identity blocks qualification. Country codes stay source identifiers. |
| Time and availability | `time`, `captured_at`, `calculated_at`, `time_status`, `timer`, `timer_tm` | Preserve source clock, capture time, eligibility time and ingest time separately. Convert to UTC only if epoch unit/offset is attested, not inferred from a naive Arrow timestamp. No floor-to-minute dedupe; late observations remain marked late and cannot enter an earlier cutoff. |
| Score and period | `scores`, `ht_score`, `score_summary`; `score_periods` | Compare period, side, raw type/value and ordered reference. Null, missing, empty and zero differ. Period semantics and temporal availability require provider evidence; never infer HT from a later FT reply. |
| Statistical counters and possession | `stats`; `snapshot_stats` | Preserve statistic identity, unit, side, numeric lexeme or explicitly reversible exact conversion, and null state. No inferred percentage vs fraction, integer rounding, zero imputation or reversal of home/away. |
| Detailed feeds and windows | `opta_data`, `pressure_indices`, `last5min_stats`–`last20min_stats`, `last_events`; normalized product families | Preserve ordered repeated occurrences and window definition, unit, start/end, side and validity. Do not equate windowed/live values with cumulative statistics or invent absence for a provider not sampled. |
| Market, runner, price, liquidity | `bf_odds`; `odds_levels` | Preserve original market/runner namespace, BACK/LAY side, level and sequence, availability/status, exact price and currency/size units. Do not equate normalized quote with executable price, omitted ladder with 0, or total matched with per-level liquidity. |
| Nested and unsupported fields | `nested_fields`, `residual_payloads`, raw/canonical archive manifests | Preserve shape, order, repeated children, type and distinctions above. Unknown/unmapped fields stay explicit and block claims that the complete representation is equivalent. |

Source modes remain separate: retained original archive is the byte-level
reference; hash-pinned normalized products are the research comparison surface;
CSV PRE-MATCH is a different dataset; API historical responses, API live
acquisition and synthetic fixtures are distinct lanes. A later historical
snapshot alone cannot prove what was available earlier. Every eventual mapping
must bind source modes, timestamp semantics, source digests, versioned schema,
cutoff, coverage, ordering and duplicates by exact keys. A projected match
does not establish complete parity. Only an independently run authentic sample
can move a field out of UNKNOWN, and only for the tested scope.

## Request envelope (offline only)

For N matches, hypothetical supported batch capacity b, and a half-open
polling horizon H with whole-second interval d, the synchronized nominal
request envelope is `ceil(N/b) * ceil(H/d)`. Bound each tick conservatively:
`ceil(N/b) * endpoint_families * max_pages * (1 + max_retries) + aux_attempts`.
Multiply by ticks and add all other attempts that can occur on that day,
including carry-in work from earlier horizons. The bound assumes all request
families, retries, pagination, carry-in and other concurrent work are accounted
for. A provider quota day or reset boundary is not inferred.

For peak, separately declare conservative overlap k: the most tick envelopes
from this horizon that can contribute to any rolling one-second window.
Delayed pages, retries and previous ticks can overlap even when d is large.
The conditional peak upper bound is `k * attempts_per_tick + other_peak`, with
background/carry-in peak counted in other_peak. k is mandatory, accepts only
finite positive integers and is not measured or enforced by this planner.
Unknown k or hidden endpoint work means the envelope cannot qualify real use.
The limits 5 requests/second and 100,000/day are historical planning
assumptions supplied for FUTODDS, not authenticated current entitlement.
The model does not assert server refill/reset semantics, tracking of parallel
clients, exponential backoff, sustained pollability or availability H24.

Example, not a suggested production cadence: N=20, b=10 **hypothetical**,
H=90 min, d=60 s, one family/page and at most one retry per request. With no
other work and a hypothetical proven k=1, 2 batches × 90 ticks = 180 nominal;
at most 360 attempts, 4 in any rolling one-second window. If two tick envelopes
can overlap (k=2), the peak upper bound becomes 8 without changing 360 daily.
Or, with k=1, two concurrent background attempts raise the peak to 6. Both
latter cases exceed the assumed 5/s despite ample assumed daily headroom.
None of those scenarios proves an overlap bound or provider batch parameter.

The planner uses no clock, I/O, network, token or state. It does not replace
E06 `src/futodds/api_client/budget.py`: a later authorized run must use the
existing split rate/quota controls and record attempts before sending, not
reduce actual debit from this projection. No read, recurring job, permission,
purchase, production, LIVE or MASTER action is enabled here.
