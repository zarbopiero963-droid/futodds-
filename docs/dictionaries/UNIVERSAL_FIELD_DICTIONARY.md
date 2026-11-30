# FUTODDS Universal Field Dictionary (4 sources)

Generated: **2026-11-30T13:36:28+01:00** (Europe/Rome, CET UTC+1).

This dictionary catalogues CSV, Parquet, API Free/Premium-observed, and Token-documented fields **separately**, and records cross-source links only with an explicit equivalence class:

- `VERIFIED_EXACT` — same value demonstrated on archive fixtures
- `VERIFIED_PARTIAL` — same concept demonstrated, incomplete or not snapshot-identical
- `CANDIDATE_UNVERIFIED` — name or documentation similarity only
- `SOURCE_SPECIFIC` — no demonstrated counterpart

No unverified equivalences are declared. Zero Futodds API/Token calls were made in this task.

## Counts

| Source | Fields / paths |
| --- | ---: |
| CSV original columns | 545 |
| CSV lineage columns (ingest) | 3 |
| Parquet top-level columns (sample file) | 35 |
| Parquet nested JSON paths (sample file) | 384 |
| API Free observed JSON paths | 3698 |
| Token-documented field rows | 100 |
| Flat dictionary rows | 4765 |

### Equivalence classes (flat rows)

| Class | Rows |
| --- | ---: |
| `SOURCE_SPECIFIC` | 4597 |
| `CANDIDATE_UNVERIFIED` | 114 |
| `VERIFIED_EXACT` | 46 |
| `VERIFIED_PARTIAL` | 8 |

## Verified links (archive comparison, 2025-09-26, two matches)

- **VERIFIED_EXACT** — CSV `home_goals` ↔ Parquet `scores / stats.goals[home]` ↔ API `data.ss, data.score, data.home_goals, data.stats.goals`. 2025-09-26 Atletico GO vs America MG (1-0) and Maccabi Kiryat Ata Bialik vs Maccabi Nujeidat Ahmed (2-0): CSV, API /matches-ended-result and original Parquet FT scores identical.
- **VERIFIED_EXACT** — CSV `away_goals` ↔ Parquet `scores / stats.goals[away]` ↔ API `data.ss, data.score, data.away_goals, data.stats.goals`. Same two archive matches; away FT goals identical across CSV, API and Parquet.
- **VERIFIED_EXACT** — CSV `ht_score` ↔ Parquet `ht_score` ↔ API `data.ht_score, data.score`. Both archive matches HT 0-0 identical across CSV, API and Parquet.
- **VERIFIED_EXACT** — CSV `corners_home` ↔ Parquet `stats.corners[home]` ↔ API `data.corners.ft_home, data.stats.corners`. Archive matches: CSV/Parquet/API FT corners 5-6 and 12-1.
- **VERIFIED_EXACT** — CSV `corners_away` ↔ Parquet `stats.corners[away]` ↔ API `data.corners.ft_away, data.stats.corners`. Archive matches: CSV/Parquet/API FT corners 5-6 and 12-1.
- **VERIFIED_EXACT** — CSV `yellow_cards_home` ↔ Parquet `stats.yellowcards[home]` ↔ API `data.stats.yellowcards`. Betfair archive match: CSV yellow 1-4 equals Parquet stats.yellowcards and API yellowcards. Red cards were empty in CSV on that match.
- **VERIFIED_EXACT** — CSV `yellow_cards_away` ↔ Parquet `stats.yellowcards[away]` ↔ API `data.stats.yellowcards`. Same as yellow_cards_home.
- **VERIFIED_EXACT** — CSV `odds_ft_home` ↔ Parquet `None` ↔ API `data.odds / bet365 ft_result.home (scalar used in comparison)`. Archive matches: CSV odds_ft_* 1.95/3.35/3.90 and 1.36/4.25/6.76 equalled the API FT odds scalars compared in equivalence_comparison.json. Opening/closing/peak subfields were not shown to be the same cell. Parquet historical bf_odds is a different product (BACK/LAY ladders) and is not claimed equivalent.
- **VERIFIED_EXACT** — CSV `odds_ft_draw` ↔ Parquet `None` ↔ API `data.odds / bet365 ft_result.draw (scalar used in comparison)`. Same as odds_ft_home.
- **VERIFIED_EXACT** — CSV `odds_ft_away` ↔ Parquet `None` ↔ API `data.odds / bet365 ft_result.away (scalar used in comparison)`. Same as odds_ft_home.
- **VERIFIED_EXACT** — CSV `id_betfair` ↔ Parquet `None` ↔ API `data.id_betfair, data[].id_betfair`. Archive comparison 2025-09-26 (equivalence_comparison.json / reference_matches.json): Betfair-listed Atletico GO vs America MG has CSV id_betfair=34759166 equal to API events id_betfair=34759166. Non-Betfair Maccabi Kiryat Ata Bialik vs Maccabi Nujeidat Ahmed has CSV id_betfair empty and API id_betfair null. These values are in the betfair_event_id namespace and are not parquet.event_id or API fixture_id (9568409 / 10730319).
- **VERIFIED_EXACT** — CSV `None` ↔ Parquet `event_id` ↔ API `data.fixture_id, data[].fixture_id`. Archive comparison 2025-09-26: parquet event_id equals API fixture_id on both test matches (9568409 Atletico GO vs America MG; 10730319 Maccabi Kiryat Ata Bialik vs Maccabi Nujeidat Ahmed). The parquet column name event_id is a legacy alias for the internal Futodds match id, not the Betfair event id.
- **VERIFIED_PARTIAL** — CSV `home` ↔ Parquet `home_name` ↔ API `data.home_name, data.home_team_name, data.home`. Same fixtures were successfully joined across CSV/API/Parquet by fixture/event identity. String-level equality of every name variant (accents, abbreviations) was not exhaustively proven across 21,492 team strings.
- **VERIFIED_PARTIAL** — CSV `away` ↔ Parquet `away_name` ↔ API `data.away_name, data.away_team_name, data.away`. Same as home.
- **VERIFIED_EXACT** — CSV `None` ↔ Parquet `stats.xg` ↔ API `data.stats.xg, data.xg`. Betfair archive match: API xG 0.6-0.5 equals Parquet stats.xg 0.60-0.50. No this-match xG column was identified in the CSV 545-column set (CSV extra_* xG fields are averages).
- **SOURCE_SPECIFIC** — CSV `None` ↔ Parquet `pressure_indices` ↔ API `data.pressure_indices`. Present in original Parquet and on live API endpoints. Absent from /matches-ended-result on the archive tests (pressure_in_api_ended_result=false). Not a CSV column.
- **SOURCE_SPECIFIC** — CSV `None` ↔ Parquet `opta_data` ↔ API `data.opta_data`. Present in Parquet on the Betfair archive match; absent from ended-result. /matches-opta-insights returned 404 on the upcoming test fixture.
- **SOURCE_SPECIFIC** — CSV `None` ↔ Parquet `bf_odds` ↔ API `data.bf_odds, /matches-betfair-prelive-odds, /matches-betfair-live-odds`. Historical BACK/LAY ladders are in the original Parquet. Free API historical prelive-odds for event 34759166 returned 404. Not claimed equivalent to CSV decimal odds_ft_*.
- **SOURCE_SPECIFIC** — CSV `index_roma_nivel` ↔ Parquet `None` ↔ API ``. CSV PRE-MATCH only among the sources exercised. /matches-indicators on upcoming 12077121 returned CV and custo_do_gol but no ROMA fields.
- **SOURCE_SPECIFIC** — CSV `index_roma_score` ↔ Parquet `None` ↔ API ``. Same as index_roma_nivel.

## Source notes

- CSV coverage statistics come from the 25/25 MASTER PASS lossless audit (272,119 rows, 545 original columns, 25 months).
- Parquet nested paths and null rates come from ONE original daily file (2025-09-26.parquet, 46,320 rows) read-only. Coverage is explicitly PARTIAL (1 of 437 Codex MASTER daily files). The dictionary is structured for progressive enrichment from a future Codex MASTER census. Codex Parquet MASTER was not opened and was not written.
- API fields come from the Free API verification of 2026-11-30 (34 requests, already consumed before PL-9). PL-9 made zero additional API calls.
- Token fields are documentation-only. /dashboard-csv-api rejected the Bearer API key (401 Missing token parameter). /matches-ai-pregame is PENDING_OWNER_JSON_SAMPLE: no Token JSON example is stored on the box; integration waits for the owner's saved sample (0 API/Token calls).
- Identifier namespaces: parquet.event_id <-> api.fixture_id is the internal Futodds match id (verified 9568409 / 10730319). csv.id_betfair <-> api.id_betfair is the distinct Betfair event id namespace (verified 34759166 vs empty/null). An earlier draft incorrectly marked csv.id_betfair == parquet.event_id as VERIFIED_EXACT; that link was removed on 2026-11-30 (correction PL9-IDNS-001). API data.event_id is an overloaded field name (legacy fixture alias on some list endpoints; Betfair event id on Betfair odds endpoints) and is not assigned a single namespace.
- Futodds CSV probabilities are in percentage points (values such as 46.57), inferred from observed samples; not independently confirmed as a vendor unit declaration.
- Competition names are not unique league identities: 1,591 distinct competition strings vs 1,903 (country, competition) pairs.

## Token endpoints

### `/matches-betfair-upcoming`

Upcoming events that have Betfair markets; includes Betfair event_id and internal fixture_id.

- Documented fields in this catalogue: 14
- Usable PRE-MATCH (documented): YES
- Observation status: **not exercised with the site Token**. Documented with Authorization: Bearer and api_token= query parameter. Not Token-exercised in this programme.

### `/matches-betfair-live`

Live Betfair matches with score, statistics, pressure indices, and 5/10/15/20-minute windows. 30s Redis cache. is_betfair=true only.

- Documented fields in this catalogue: 44
- Usable PRE-MATCH (documented): LIMITED_IF_TIME_STATUS_NOT_STARTED
- Observation status: **not exercised with the site Token**. Documented with Bearer and api_token=. Observed under the Free API key (R17) — those observations are in the API dictionary, not a Token test.

### `/matches-betfair-live-odds`

All Betfair markets for a live event: back/lay arrays (price, size), last traded price, total matched volume per runner. 30s cache.

- Documented fields in this catalogue: 32
- Usable PRE-MATCH (documented): NO_LIVE_ENDPOINT
- Observation status: **not exercised with the site Token**. Documented with Bearer and api_token=. Requires event_id. Optional market_type filter.

### `/matches-betfair-prelive-odds`

Full Betfair odds for a pre-live match, same market shape as live-odds. Lookup by event_id or event_ids. Use /matches-betfair-upcoming first.

- Documented fields in this catalogue: 3
- Usable PRE-MATCH (documented): YES_CURRENT_PRELIVE_ONLY
- Observation status: **not exercised with the site Token**. Documented with Bearer and api_token=. Free API key test: works on current upcoming events; historical event_id 34759166 returned 404.

### `/matches-bookmaker-odds`

Pre-match Pinnacle and Bet365 odds for one match, dashboard Odds-tab shape. Each market includes opening, closing, and peak. Lookup only by fixture_id.

- Documented fields in this catalogue: 3
- Usable PRE-MATCH (documented): YES_CURRENT_UPCOMING_PARTIAL_HISTORY
- Observation status: **not exercised with the site Token**. Documented with Bearer and api_token=. Free API key test: opening/closing/peak present on current upcoming matches; 404 on the historical fixture tested.

### `/dashboard-csv-api`

Daily dashboard CSV download endpoint. Query parameter 'date' was tested (yesterday, 2026-11-27). Response body and column schema were not observed. Candidate (unverified) equivalence with the purchased monthly ZIP CSV (545 columns).

- Documented fields in this catalogue: 3
- Usable PRE-MATCH (documented): CANDIDATE_UNVERIFIED
- Observation status: **not exercised with the site Token**. Not present as a full field schema in the 24 authenticated endpoint pages captured on 2026-11-30. Free API key tests R06/R07 returned HTTP 401 {error: 'Missing token parameter'}. This is the principal evidence that the dashboard Token is a distinct credential from the Bearer API key.

### `/matches-ai-pregame`

UNDOCUMENTED in the captured authenticated documentation set of 2026-11-30. No Token JSON example is stored on the box yet. Pending integration of the owner's saved JSON sample (0 API calls).

- Documented fields in this catalogue: 0
- Usable PRE-MATCH (documented): UNKNOWN
- Observation status: **not exercised with the site Token**. This endpoint name was listed in the operational mandate as a documented Token field source. It does not appear in the 24 authenticated endpoint pages captured into /workspace/futodds_docs (e0–e23) nor in the Free API verification artefacts. A box-wide search of /workspace/futodds and /workspace/futodds_docs on 2026-11-30 found no already-captured Token JSON example for this endpoint. PENDING_OWNER_JSON_SAMPLE: field integration will proceed when the owner's saved JSON sample is provided. Zero API or Token calls were made in PL-9 or in this correction.

The full per-field records are in `universal_field_dictionary.json` and the compact table `universal_field_dictionary.parquet`.
