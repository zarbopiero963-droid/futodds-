# Historical PRE-MATCH row evidence and quality
This sidecar keys checks on the SHA-256 of the prepared Parquet and its physical
row ordinal. An ordinal is a source-specific locator, not a canonical match ID.
A quality bit is evidence about the normalized field only, not about whether the
field is applicable or missing from the original CSV. Counts use the full row
width as denominator; a numeric zero is not null, although a named field rule
can separately flag it. Each indexed block has a digest and fixed schema, and is
committed independently. No raw row values are emitted by the quality scanner.

Historical FT scores, when structurally readable, are archived separately from
chronological predictions. The counted checks independently validate only total
goals, goal difference, observed 1X2, BTTS and Over 2.5. They do not authenticate a
result, qualify a prediction, or supply FAST/HARD evidence for a catalog ID. A
non-FT or unavailable score remains explicit and does not erase the source row.

Use the project's Python/PyArrow environment, verified source pins and owner-only
local paths. Take a consistent SQLite snapshot before copying any database.
```sh
umask 077
python e20_pl10_quality_cards.py --source-sha256 "$PL10_SHA" --parquet "$PL10" --private-directory "$QUALITY" --max-new-blocks 10
python e20_pl10_quality_cards.py --source-sha256 "$PL10_SHA" --private-directory "$QUALITY" --ordinal "$PRIVATE_ORDINAL"
```
For archived score evidence see `e20_pl10_row_bulk.py --help` and the single-block
tool. Do not copy checkpoint databases or HMAC keys to Git. No service endpoint
should expose the data to other users. There is no production deployment,
authenticated predictive replay, provider credential or automatic recovery
from a future API in this stage.
