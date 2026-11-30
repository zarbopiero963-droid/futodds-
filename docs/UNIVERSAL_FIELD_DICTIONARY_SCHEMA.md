# Universal field dictionary — schema

The dictionary must describe four sources **separately**. Equivalence between a CSV column, a Parquet field, an API Premium property and a Token field is recorded only when it has been demonstrated. It is never assumed.

Code contract: `futodds.warehouse.schemas` registry `FIELD_DICTIONARY`.

## Sources

| Source | Meaning | Notes |
|---|---|---|
| `CSV` | Monthly PRE-MATCH CSV ZIP originals (2024–2026) | Audit in progress under `CSV_MASTER`. Quote fields in the CSV are historically described as average sportsbook prices, last available quote, main markets, BACK — not automatically LAY, opening, or a time series. |
| `PARQUET` | Minute-by-minute originals from 16/09/2025 | 437 files, schema observed on `2025-09-26` (35 columns) is a hint, not a 437-file audit. Nested payloads may be stored as strings. |
| `API_PREMIUM` | Futodds Premium HTTP API | Catalog of endpoints is login-gated. Fields will be filled from authenticated documentation and from the ≤100 free test requests, once authorised and counted. |
| `TOKEN` | Token-documented fields | Kept distinct from API Premium and from file extracts until a side-by-side demonstration exists. |

## Required attributes for every field

| Attribute | Purpose |
|---|---|
| `field_id` | Stable identifier inside the dictionary |
| `original_name` | Name as it appears in the source |
| `source` | One of `CSV`, `PARQUET`, `API_PREMIUM`, `TOKEN` |
| `verified_meaning` | Meaning confirmed on real artefacts or official docs; leave unset rather than guessing |
| `data_type` | Observed type (after a lossless read, not a sample-only guess if a full read is required) |
| `unit` | Unit if applicable (count, minute, decimal odds, probability, …) |
| `coverage` | How often the field is populated (null rate, leagues, seasons) |
| `temporal_availability` | When the value exists (PRE-MATCH snapshot, live minute, post-match, …) |
| `null_rate` | Measured share of null / empty values |
| `anomalies` | Duplicates, schema drift, impossible values, mixed encodings |
| `possible_cross_source_matches` | Candidate counterparts in other sources — hypotheses only |
| `usable_prematch` | Whether the value is available before kick-off (boolean, with evidence) |
| `usable_live` | Whether the value is observable during a match (boolean, with evidence) |
| `equivalence_demonstrated` | Explicit boolean. `true` only with documented cross-source matches; never implied |

## Rules

- PRE-MATCH features may use only information available at the declared cutoff. Final scores and end-of-match statistics are history of previous fixtures or training targets, not features of the fixture being forecast.
- Nested Parquet payloads exploded in lossless products keep their original path in `original_name` / lineage.
- Schema differences across CSV years or months are anomalies to record, not to silently unify.
- The dictionary is a warehouse registry, not a join key. Entity reconciliation (`futodds.reconcile.entities`) may *propose* name matches; `demonstrated` stays false until an audit says otherwise.

Populated rows will be added after the lossless CSV audit and the authenticated API documentation review. This file defines the schema so those rows can be written without inventing equivalences.
