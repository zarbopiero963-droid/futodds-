# FUTODDS PL-9 Build Report

Generated: **2026-11-30T13:15:54+01:00** (Europe/Rome, CET UTC+1). Elapsed ~44.4s.

Hard constraints honored: no Codex Parquet MASTER writes, no original ZIP modifications, zero Futodds API calls, no `/workspace/futodds-repo` git operations, no arbitrary row drops, no unverified equivalences.

## Dictionary

- csv_original_columns: **545**
- csv_lineage_columns: **3**
- csv_total_in_lossless_product: **548**
- parquet_top_level_columns: **35**
- parquet_nested_json_paths: **384**
- api_free_observed_paths: **3698**
- token_documented_field_rows: **100**
- token_endpoints_catalogued: **7**
- verified_links_recorded: **20** (was 19 before correction PL9-IDNS-001: removed erroneous id_betfair↔event_id VERIFIED_EXACT; added parquet.event_id↔api.fixture_id and csv.id_betfair↔api.id_betfair)
- flat_dictionary_rows: **4765**

## Warehouse grain

- Raw CSV rows: **272119**
- Unique match entities: **271641**
- Distinct team strings: **21492**
- Distinct competition names: **1591**
- Distinct (country, competition) leagues: **1903**
- Distinct countries: **185**
- Distinct season labels: **14**
- In-month DTHA colliding keys: **705**
- In-month id_betfair colliding keys: **335**

## Outputs

- MATCH_REGISTRY_ROWS : /workspace/futodds/dw_build/output/dw/MATCH_REGISTRY/match_registry_rows.parquet (10704728 bytes, 272119 rows)
- MATCH_ENTITIES : /workspace/futodds/dw_build/output/dw/MATCH_REGISTRY/match_entities.parquet (6107173 bytes, 271641 rows)
- TEAM_REGISTRY : /workspace/futodds/dw_build/output/dw/TEAM_REGISTRY/team_registry.parquet (710566 bytes, 21492 rows)
- LEAGUE_REGISTRY : /workspace/futodds/dw_build/output/dw/LEAGUE_REGISTRY/league_registry.parquet (69603 bytes, 1903 rows)
- COUNTRY_REGISTRY : /workspace/futodds/dw_build/output/dw/COUNTRY_REGISTRY/country_registry.parquet (7816 bytes, 185 rows)
- SEASON_REGISTRY : /workspace/futodds/dw_build/output/dw/SEASON_REGISTRY/season_registry.parquet (6533 bytes, 14 rows)
- MARKET_REGISTRY : /workspace/futodds/dw_build/output/dw/MARKET_REGISTRY/market_registry.parquet (6052 bytes, 78 rows)
- ODDS_REGISTRY : /workspace/futodds/dw_build/output/dw/ODDS_REGISTRY/odds_registry.parquet (12603719 bytes, 272119 rows)
- PROBABILITY_REGISTRY : /workspace/futodds/dw_build/output/dw/PROBABILITY_REGISTRY/probability_registry.parquet (16545331 bytes, 272119 rows)
- STATISTICS_REGISTRY : /workspace/futodds/dw_build/output/dw/STATISTICS_REGISTRY/statistics_registry.parquet (3881498 bytes, 272119 rows)
- INDICATOR_REGISTRY : /workspace/futodds/dw_build/output/dw/INDICATOR_REGISTRY/indicator_registry.parquet (11118087 bytes, 272119 rows)
- SOURCE_LINEAGE : /workspace/futodds/dw_build/output/dw/SOURCE_LINEAGE/source_lineage.parquet (6454535 bytes, 272119 rows)
- FEATURE_STORE 2024-11: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2024-11_part000.parquet (1512707 bytes, 8522 rows)
- FEATURE_STORE 2024-12: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2024-12_part000.parquet (2163576 bytes, 12181 rows)
- FEATURE_STORE 2025-01: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-01_part000.parquet (2228984 bytes, 8466 rows)
- FEATURE_STORE 2025-02: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-02_part000.parquet (2720871 bytes, 10626 rows)
- FEATURE_STORE 2025-03: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-03_part000.parquet (3002389 bytes, 11956 rows)
- FEATURE_STORE 2025-04: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-04_part000.parquet (3019163 bytes, 12395 rows)
- FEATURE_STORE 2025-05: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-05_part000.parquet (3084260 bytes, 12529 rows)
- FEATURE_STORE 2025-06: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-06_part000.parquet (2041702 bytes, 6372 rows)
- FEATURE_STORE 2025-07: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-07_part000.parquet (1880806 bytes, 5827 rows)
- FEATURE_STORE 2025-08: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-08_part000.parquet (3437639 bytes, 12092 rows)
- FEATURE_STORE 2025-09: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-09_part000.parquet (3428920 bytes, 12207 rows)
- FEATURE_STORE 2025-10: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-10_part000.parquet (3547313 bytes, 12339 rows)
- FEATURE_STORE 2025-11: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-11_part000.parquet (3423528 bytes, 11853 rows)
- FEATURE_STORE 2025-12: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2025-12_part000.parquet (2390301 bytes, 7517 rows)
- FEATURE_STORE 2026-01: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-01_part000.parquet (2973849 bytes, 9631 rows)
- FEATURE_STORE 2026-02: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-02_part000.parquet (3833862 bytes, 11238 rows)
- FEATURE_STORE 2026-03: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-03_part000.parquet (7116584 bytes, 13707 rows)
- FEATURE_STORE 2026-04: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-04_part000.parquet (7605658 bytes, 14659 rows)
- FEATURE_STORE 2026-05: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-05_part000.parquet (7591494 bytes, 14422 rows)
- FEATURE_STORE 2026-06: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-06_part000.parquet (3694319 bytes, 6046 rows)
- FEATURE_STORE 2026-07: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-07_part000.parquet (3933123 bytes, 7008 rows)
- FEATURE_STORE 2026-08: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-08_part000.parquet (7201517 bytes, 13505 rows)
- FEATURE_STORE 2026-09: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-09_part000.parquet (7215616 bytes, 13659 rows)
- FEATURE_STORE 2026-10: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-10_part000.parquet (5522066 bytes, 11059 rows)
- FEATURE_STORE 2026-11: /workspace/futodds/dw_build/output/dw/FEATURE_STORE/feature_store_2026-11_part000.parquet (5720536 bytes, 12303 rows)
- DATA_QUALITY_BY_MONTH : /workspace/futodds/dw_build/output/dw/DATA_QUALITY/data_quality_by_month.parquet (5909 bytes, 25 rows)
- DATA_QUALITY_BY_LEAGUE_MONTH : /workspace/futodds/dw_build/output/dw/DATA_QUALITY/data_quality_by_league_month.parquet (119249 bytes, 16873 rows)
- DATA_QUALITY_BY_FIELD_MONTH : /workspace/futodds/dw_build/output/dw/DATA_QUALITY/data_quality_by_field_month.parquet (44144 bytes, 13625 rows)
- DATA_QUALITY_BY_FIELD : /workspace/futodds/dw_build/output/dw/DATA_QUALITY/data_quality_by_field.parquet (13663 bytes, 545 rows)
## DTHA key definitions

- Full ISO timestamp `date|time|home|away`: **705** in-month colliding keys.
- Audit definition `left(date,10)|time|home|away`: **706**. The extra key is Britannia vs RCA on 2026-04-25 (22:30:00Z vs 22:30:42Z, different competition names), classified UNRESOLVED and not merged.
