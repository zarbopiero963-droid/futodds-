# FUTODDS PRO: private archive preview
A single responsive UI reads the local, pinned historical archive. It defaults
to the current civil date in Europe/Rome, never to the most recent archived
day. The calendar groups rows by the source country and competition labels.
First day is 2024-11-11. Results shown in match cards are archived, not
authenticated by the provider and not predictions. Missing data are explicit.

## Setup and checks
Use the project's Python environment with PyArrow, and supply authorized
owner-only local ledgers from E20. The quality reader is the reviewed
`e20_pl10_quality_cards` module from #56 on PYTHONPATH. Verify the input and
archived result-recipe digests independently. Never commit archives or ledgers.

```sh
python -m unittest -q
node --test web/test_ui.mjs
python pro59_backend.py --pl10 "$PL10" --sha256 "$PL10_SHA" \
  --static-root web --quality "$QUALITY_DIR" --outcomes "$OUTCOME_SQLITE" \
  --outcome-version "$OUTCOME_RECIPE_SHA" --port 8759
```

Open the loopback URL on the same host only. The optional managed preview
flag accepts the development proxy at the fixed loopback origin, without
accepting external Hosts or cross-site requests. This server is not an
authenticated internet service. Do not expose it or rebind it to the network.

## Current API surface
- `/api/meta`: archive range and calendar provenance.
- `/api/calendar?month=YYYY-MM`: days with archived rows and counts.
- `/api/matches?date=YYYY-MM-DD`: bounded pages with hour range, country,
  league and search filters.
- `/api/matches/<row_id>`: one source-row card and optional archived result
  and quality readback, not a row-equivalence claim.
- `/api/matches/<row_id>/h2h`, `/form`: strictly earlier rows matching exact
  labels within the same country, competition and season, with ambiguous
  source match identities excluded. These are not canonical team joins.

The panorama and descriptive stats can read the stored score, total/difference
of goals and other descriptive results. There are tabs for future fields but
no simulated predictions, odds or LIVE. The export currently covers loaded
rows; PDF uses browser printing. A4 CSS exists, but do not assume handset PDF
and browser printing fidelity without their own QA. Global search, ranged date
search, automatic broadening of the scientific display mapping, authentic
prediction serving and the protected durable hosted backend are not delivered
here. This is #59 development source, not a published Sites deployment.
