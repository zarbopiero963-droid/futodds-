# FUTODDS Gap Registry

Generated: **2026-11-30T13:15:53+01:00** (Europe/Rome, CET UTC+1). **Zero API calls.**

CSV archive source-file dates: **2024-11-11 → 2026-11-30** (742 daily members).

Historical result recovery and original 545-column PRE-MATCH feature recovery are **not the same problem**.

## CSV_PRE_ARCHIVE_BOUNDARY_2024-11-01_10

- Kind: `PRE_ARCHIVE_START_BOUNDARY`
- Days: 10 (2024-11-01, 2024-11-02, 2024-11-03, 2024-11-04, 2024-11-05, 2024-11-06, 2024-11-07, 2024-11-08, 2024-11-09, 2024-11-10)
- Original 545-col PRE-MATCH features: **NOT_IN_PURCHASED_ARCHIVE**
- Historical results recovery: **CANDIDATE_VIA_API_NOT_EXECUTED**

The November 2024 ZIP begins at 2024-11-11 (futodds_games_2024-11-11.csv). 1–10 November 2024 are the start of the calendar month but precede the actual archive start. They are not 'holes' inside a purchased span. Historical FT results might later be recoverable via /matches-ended-result (history documented from 2022-01-01) but that would consume API budget and would NOT restore the original 545-column PRE-MATCH feature snapshot. Not executed in PL-9.

## CSV_MID_ARCHIVE_2026-10-11_18

- Kind: `MID_ARCHIVE_GAP`
- Days: 8 (2026-10-11, 2026-10-12, 2026-10-13, 2026-10-14, 2026-10-15, 2026-10-16, 2026-10-17, 2026-10-18)
- Original 545-col PRE-MATCH features: **MISSING_FROM_OCTOBER_2026_ZIP**
- Historical results recovery: **CANDIDATE_VIA_API_NOT_EXECUTED**

Eight consecutive days with no CSV member and no date-column rows inside the purchased span 2024-11-11..2026-11-30. Both original PRE-MATCH features and CSV-published results are absent. API recovery of results (not features) is possible in principle and is reserved; 66 Free requests remain unused.

## PARQUET_AFTER_2026-11-26

- Kind: `PARQUET_COVERAGE_LAG_VS_CSV`
- Days: 4 (2026-11-27, 2026-11-28, 2026-11-29, 2026-11-30)
- Original 545-col PRE-MATCH features: **PRESENT_IN_CSV_MASTER**
- Historical results recovery: **NOT_APPLICABLE_CSV_ALREADY_PRESENT**

CSV MASTER already contains these four days (verified below). Do not treat them as missing PRE-MATCH CSV. Reconciliation with Parquet MASTER must wait for exclusive lock and Codex completion.

## CSV_NO_OTHER_MISSING_DAYS_IN_SPAN

- Kind: `NEGATIVE_RESULT`
- Days: 0 (none)

Inside 2024-11-11..2026-11-30 there are 750 calendar days, 742 daily CSV members, and 8 missing days. The missing days are exactly 2026-10-11..2026-10-18. No other filename-date gaps were found.
