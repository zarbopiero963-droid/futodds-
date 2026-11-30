# CSV Anomaly Reconciliation

Generated: **2026-11-30T13:17:21+01:00** (Europe/Rome, CET UTC+1).

Original ZIP files and lossless CSV_MASTER partitions were **not modified**. No rows were deleted.

## Headline counts

- Raw CSV rows: **272,119**
- Reconciled unique match entities: **271,641**
- In-month `(date, time, home, away)` colliding keys: **705** on the full ISO timestamp; **706** on the audit definition `left(date,10)+time+home+away`.
- The one-key difference is **Britannia vs RCA, 2026-04-25**, time label `Sat 25th, 19:30`, kickoffs `22:30:00Z` vs `22:30:42Z`, competitions `Play-offs 1/2` (FT 3-2) vs `Division de Honor` (NS). Classified **UNRESOLVED**, not merged.
- In-month `id_betfair` colliding keys: **335** (matches the audit figure).
- Reconciliation records (all families): **1079**

### Confidence (all records)

| Confidence | Records |
| --- | ---: |
| `CERTAIN` | 722 |
| `UNRESOLVED` | 355 |
| `PROBABLE` | 2 |

### DTHA in-month collisions by class (706 records, audit definition)

| Class | Records |
| --- | ---: |
| `EXACT_DUPLICATE` | 470 |
| `UNRESOLVED_COLLISION` | 120 |
| `MULTI_LEG_OR_DIFFERENT_MATCH` | 103 |
| `CONFLICTING_RESULTS` | 7 |
| `ODDS_UPDATED_DUPLICATE` | 3 |
| `PLACEHOLDER_OR_TBC` | 2 |
| `SAME_IDENTITY_DIVERGENT_BETFAIR_ID` | 1 |

### DTHA confidence

| Confidence | Records |
| --- | ---: |
| `CERTAIN` | 472 |
| `UNRESOLVED` | 232 |
| `PROBABLE` | 2 |

### id_betfair in-month collisions by class

| Class | Records |
| --- | ---: |
| `SAME_DTHA_AND_ID_BETFAIR` | 212 |
| `ID_BETFAIR_REUSED_DIFFERENT_TEAMS` | 81 |
| `SAME_TEAMS_DIVERGENT_KICKOFF` | 42 |

Classification rules are conservative: exact payload copies and odds-only updates with a single competition are merged as CERTAIN or PROBABLE; conflicting scores, different competitions, placeholder teams, and reused Betfair IDs on different teams stay UNRESOLVED and are not merged.
