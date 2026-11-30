# Census: free historical football odds sources with verifiable timestamps

**Scope:** documentation only. No purchases, no new API keys, no integration,
and no work on issue #26. Checked on 30 Nov 2026 (Europe/Rome). Sources below
are listed as they were publicly described on that date; licences and coverage
can change.

“Verifiable timestamps” here means the published files themselves carry a
datetime (or an official snapshot class tied to a documented collection rule)
for when the odds were recorded, not merely a match date.

## Usable as free archives

### 1. football-data.co.uk (CSV / Excel, no account)

- **Where:** https://www.football-data.co.uk/data.php and the per-country
  download pages; column key at https://www.football-data.co.uk/notes.txt
- **What is free:** historical 1X2 / totals / Asian handicap odds from named
  bookmakers back to 2000/01 for the main European divisions; additional
  worldwide top divisions with closing odds from 2012/13. Files are updated
  at least twice weekly.
- **Timestamps / snapshot class:** each row has match `Date` and, from
  2019/20, kick-off `Time`. That is the kick-off, not the odds-collection
  instant. From 2019/20 the author publishes two odds snapshots: the first
  collected after market opening “at times specified on [the] fixtures page”,
  and a second set of closing odds (column suffix `C`, e.g. `B365CH`).
  Pinnacle closing 1X2 is also present back to 2012/13. There is **no
  per-quote collection timestamp** in the CSV, and no tick history between
  open and close.
- **Caveat (author, 23 Jul 2025):** Pinnacle’s public odds feed became
  unreliable; those columns should be used with caution and are no longer
  used in the site’s market average/maximum calculations.
- **Verdict:** the largest free named-bookmaker archive. Kick-off time is
  explicit; odds timing is only the documented open-vs-close snapshot class,
  not a UTC timestamp on each price.

### 2. Betfair Historic Data — BASIC tier (official, free)

- **Where:** https://historicdata.betfair.com (Betfair account required).
  Official walkthrough:
  https://betfair-datascientists.github.io/data/usingHistoricDataSite/
  Sample workbook: https://github.com/betfair/historic-data-workbook
- **What is free:** BASIC tier for Exchange markets, including soccer, from
  when the Stream API started (2016). Last traded price at **1-minute
  intervals**, no traded volume, no full ladder. The site still requires you
  to “purchase” a period even when the price is zero, and each period can be
  taken only once. ADVANCED (1 second + volume) and PRO (50 ms) are paid and
  are **out of scope** for this census (no purchases).
- **Timestamps:** each observation carries a published time (epoch / date-time
  in the extracted CSV: Date & Time, last traded price, in-play flag). This
  is a true per-minute quote timestamp, not just match kick-off.
- **Verdict:** the main official free source with verifiable quote timestamps.
  Needs a Betfair login; format is vendor TAR/JSON until processed.

### 3. Kaggle — “Soccer odds data” (Owen O'Connor / obiguy)

- **Where:** https://www.kaggle.com/datasets/obiguy/soccer-odds-data
- **What is free:** `odds1x2.csv` (~22 MB), timestamped Pinnacle 1X2
  snapshots collected from Pinnacle’s public API, pre-match, at regular
  intervals before kick-off. Visible range on the listing: snapshot dates
  roughly 7 Oct 2025 – 12 Mar 2026 (kick-offs into mid-March 2026).
- **Timestamps:** each row includes a snapshot datetime and a kick-off
  datetime (sample rows show both, e.g. snapshot `2025-10-22 16:30:00` vs
  kick-off `2025-10-22 19:00:00`).
- **Licence:** CC BY-NC-SA 4.0 (non-commercial share-alike). Not a general
  commercial-reuse archive.
- **Verdict:** genuine per-snapshot timestamps, but a short window and a
  restrictive licence.

### 4. Kaggle — “Soccer Big Five Betting Odds Before The Game” (Manauj)

- **Where:** https://www.kaggle.com/datasets/manauj/soccer-big-five-betting-odds-before-the-game
- **What is free:** `soccer_odds.csv` (~5.8 MB), about 80 000 Pinnacle 1X2
  rows on 481 matches, 8 Jan 2025 – 16 Mar 2025, sampled roughly hourly
  (the author notes the interval is not very consistent).
- **Timestamps:** `game_date_unix_timestamp` (kick-off) and
  `current_unix_timestamp` (when that row was recorded), plus a closing-line
  field.
- **Licence:** MIT. Author states the sample is too small for market-efficiency
  claims.
- **Verdict:** unix-second verifiable timestamps; small, finite, no updates
  expected.

## Free samples of otherwise paid products (not full archives)

These publish a **free sample** with the same timestamp columns as a paid
dataset. The full history is not free; this census does not recommend a
purchase.

- **ovignez-hash/timestamped-football-odds-pinnacle**
  (https://github.com/ovignez-hash/timestamped-football-odds-pinnacle):
  20-match sample with a timestamped odds table; full product is sold
  separately.
- **football-charts.com odds archive**
  (https://www.football-charts.com/data): opening and closing prices with
  unix and ISO timestamps, but the odds archive is licensed/paid. The site
  also offers a separate free results dataset (CC BY 4.0) **without** the
  full odds history.

## Not listed as free timestamped odds archives

- **The Odds API historical endpoint, Sportmonks, and similar commercial
  APIs:** paid historical access; no new APIs in this work.
- **OddsPortal / comparison sites:** no official free bulk historical dump
  with a documented quote timestamp was verified here; scraping is not
  in scope.
- **Mirrors of football-data.co.uk** (for example datahub.io sports-data
  packs): same columns and the same open/close limitation as (1).
- **openfootball / football.json / ClubELO:** results or ratings, not
  bookmaker quote histories.

## Practical takeaway for FUTODDS

If the requirement is a **per-quote UTC (or unix) timestamp**, the only
broad official free source in this census is **Betfair Historic Data BASIC**
(1-minute last traded). football-data.co.uk remains the widest free
named-bookmaker closing/opening archive, but it does not timestamp each
price beyond the documented snapshot class and kick-off time. The two Kaggle
sets add short, genuinely timestamped Pinnacle windows under their stated
licences.
