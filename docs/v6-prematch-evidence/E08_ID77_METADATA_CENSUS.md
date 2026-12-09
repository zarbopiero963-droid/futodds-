# E08 · ID77 source coverage: metadata-only pass, 9 December 2026

Archive inventory: 437/437 distinct source items and 437 consecutive dates
(16 September 2025 to 26 November 2026); 10,602,097,873 bytes catalogued
and matched by ID and size to the existing inventory. This is a five-page
metadata listing, not a decode of 437 archives. No originals downloaded
for this census.

| Scope | Days | Interpretation |
|---|---:|---|
| Original Parquet footers directly read from verified local copies | 9 | 319,536 rows from metadata; one 35-leaf layout |
| Published schema reconciliation manifests | 7 | Same layout; three overlap with direct footers |
| Distinct days with direct or documented schema | 13 | Only four rely on manifests alone |
| Remaining days without authenticated schema evidence | 424 | Unknown, not a finding of absence |

Nine direct capture/calculation timestamps are Parquet microseconds with
no timezone declaration. The shared layout and the normalized EAV footer
evidence in five days carry score, timer, collection state and repeated
last-goal/last-corner registers, but not separately adjudicated events,
event correction history or authoritative exposure/censor markers.
The dictionary of 246 recorded field paths does not qualify those semantics.
The separately listed 25 PRE-MATCH ZIPs do not establish LIVE first-event
semantics. The 87,342-row three-day comparison is a subset, not additive.

No full batch replay was done. Drive inventory metadata is not the physical
Parquet footer; a full-body-only connector is inappropriate for 424 unknown
files. A future footer pass must require true bounded Range responses and
the provider definitions of cause, duration, coverage and censoring before
promotion. A score change interval and a collector shutdown should not be
treated as an exact cause/time or an observed right-censor boundary.
ID77 HARD REAL attributable-event gate remains BLOCKED; other IDs proceed.
No original, MASTER, production worker or account changes.
