# PRE-MATCH Data Warehouse (PL-9)

Derived from the 25/25 CSV MASTER lossless partitions (272,119 raw rows, 545 original columns).

## Grain

- `MATCH_REGISTRY_ROWS`: one row per original CSV row (**272119**).
- `MATCH_ENTITIES`: one row per reconciled match entity (**271641**).
- These two numbers are **not** interchangeable.
- League identity is `(country, competition)` (1903 pairs), not the competition name alone (1591 names).

## Tables

- `MATCH_REGISTRY_ROWS` — 272119 rows, 10704728 bytes, sha256 `161da8608dd9b9ec…`
- `MATCH_ENTITIES` — 271641 rows, 6107173 bytes, sha256 `be623afb8636f8c0…`
- `TEAM_REGISTRY` — 21492 rows, 710566 bytes, sha256 `d4b4cccd177e35f0…`
- `LEAGUE_REGISTRY` — 1903 rows, 69603 bytes, sha256 `69af290b7cbf83ae…`
- `COUNTRY_REGISTRY` — 185 rows, 7816 bytes, sha256 `cb53fd9a48d22253…`
- `SEASON_REGISTRY` — 14 rows, 6533 bytes, sha256 `b87bc8411433e71e…`
- `MARKET_REGISTRY` — 78 rows, 6052 bytes, sha256 `95bbc8b6be2d5ff9…`
- `ODDS_REGISTRY` — 272119 rows, 12603719 bytes, sha256 `825f81ab61b597a4…`
- `PROBABILITY_REGISTRY` — 272119 rows, 16545331 bytes, sha256 `51ae707426d4db06…`
- `STATISTICS_REGISTRY` — 272119 rows, 3881498 bytes, sha256 `c0ba9bcbe7cc3361…`
- `INDICATOR_REGISTRY` — 272119 rows, 11118087 bytes, sha256 `f2efd8dc26667a60…`
- `SOURCE_LINEAGE` — 272119 rows, 6454535 bytes, sha256 `ae5b3b77ee683ec3…`
- `FEATURE_STORE` month 2024-11 — 8522 rows, 1512707 bytes, sha256 `d3499cbb49f8a626…`
- `FEATURE_STORE` month 2024-12 — 12181 rows, 2163576 bytes, sha256 `29baf87e54327eee…`
- `FEATURE_STORE` month 2025-01 — 8466 rows, 2228984 bytes, sha256 `7c958275e204e009…`
- `FEATURE_STORE` month 2025-02 — 10626 rows, 2720871 bytes, sha256 `0a2cbfbf90f13e91…`
- `FEATURE_STORE` month 2025-03 — 11956 rows, 3002389 bytes, sha256 `d6042493a1b213dd…`
- `FEATURE_STORE` month 2025-04 — 12395 rows, 3019163 bytes, sha256 `ef3031833adfca4d…`
- `FEATURE_STORE` month 2025-05 — 12529 rows, 3084260 bytes, sha256 `eb0343189165cbcb…`
- `FEATURE_STORE` month 2025-06 — 6372 rows, 2041702 bytes, sha256 `b7d47c1971180b05…`
- `FEATURE_STORE` month 2025-07 — 5827 rows, 1880806 bytes, sha256 `5808f7dc1eddc8ee…`
- `FEATURE_STORE` month 2025-08 — 12092 rows, 3437639 bytes, sha256 `f1c9c60d42af67a6…`
- `FEATURE_STORE` month 2025-09 — 12207 rows, 3428920 bytes, sha256 `044b37eafff70582…`
- `FEATURE_STORE` month 2025-10 — 12339 rows, 3547313 bytes, sha256 `3a15e0cb905066b1…`
- `FEATURE_STORE` month 2025-11 — 11853 rows, 3423528 bytes, sha256 `adfe9b7ae0689001…`
- `FEATURE_STORE` month 2025-12 — 7517 rows, 2390301 bytes, sha256 `bb1423510c0fb816…`
- `FEATURE_STORE` month 2026-01 — 9631 rows, 2973849 bytes, sha256 `caa7cab0dfb0ea5a…`
- `FEATURE_STORE` month 2026-02 — 11238 rows, 3833862 bytes, sha256 `bdb2e267dcc16772…`
- `FEATURE_STORE` month 2026-03 — 13707 rows, 7116584 bytes, sha256 `d37caa391d073373…`
- `FEATURE_STORE` month 2026-04 — 14659 rows, 7605658 bytes, sha256 `db9ea79ef361dba2…`
- `FEATURE_STORE` month 2026-05 — 14422 rows, 7591494 bytes, sha256 `30ea692606e1885e…`
- `FEATURE_STORE` month 2026-06 — 6046 rows, 3694319 bytes, sha256 `97b7920b918f87b7…`
- `FEATURE_STORE` month 2026-07 — 7008 rows, 3933123 bytes, sha256 `2f6e771c03ad3ab8…`
- `FEATURE_STORE` month 2026-08 — 13505 rows, 7201517 bytes, sha256 `4a80d9ebea1a3aa1…`
- `FEATURE_STORE` month 2026-09 — 13659 rows, 7215616 bytes, sha256 `208ee4d0f62f0580…`
- `FEATURE_STORE` month 2026-10 — 11059 rows, 5522066 bytes, sha256 `f94ba320559a27a6…`
- `FEATURE_STORE` month 2026-11 — 12303 rows, 5720536 bytes, sha256 `e856697dc9ea4d45…`
- `DATA_QUALITY_BY_MONTH` — 25 rows, 5909 bytes, sha256 `6bb7a732cf48d15f…`
- `DATA_QUALITY_BY_LEAGUE_MONTH` — 16873 rows, 119249 bytes, sha256 `b496994e6ffa664a…`
- `DATA_QUALITY_BY_FIELD_MONTH` — 13625 rows, 44144 bytes, sha256 `3bd05196fbbf93fc…`
- `DATA_QUALITY_BY_FIELD` — 545 rows, 13663 bytes, sha256 `12733e926acd6142…`

Original ZIP CSVs and Codex Parquet MASTER were not written to. This warehouse is a derived layer with lineage back to `source_zip`, `source_member`, `source_row_num`.
