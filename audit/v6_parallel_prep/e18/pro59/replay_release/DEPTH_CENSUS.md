# Historical depth census

Local read-only audit of a private event. Supply the original, restored
`match_snapshots`, and restored `odds_levels` plus independently pinned
SHA-256 hashes. The event selector is private. The CLI emits only aggregates;
do not include input locations, event selectors, or row values in public
evidence.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B depth_census.py \
  "$ORIGINAL" "$SNAPSHOTS" "$ODDS_LEVELS" --event-id "$PRIVATE_EVENT" \
  --original-sha256 "$ORIGINAL_PIN" --snapshot-sha256 "$SNAPSHOTS_PIN" \
  --odds-sha256 "$LEVELS_PIN"
python -B -m unittest -v test_depth_census
```

- Bind restored records to original by exact event and source row ordinal;
  match archived snapshot ID, then market/runner/side/level ordinal and values.
  Use the binary64 representation actually present in the normalized product.
  A placeholder without an explicit side is not a recorded price level.
- Count every runner-side occurrence per market snapshot. An empty side has no
  observed price level. An existing level's numeric zero, missing size key,
  null, negative or invalid quantity is not positive depth.
- Count both raw multi-level observations and observations with two or more
  distinct finite odds above 1 and positive finite size. Count OPEN/ACTIVE
  separately from all observations; use the literal archived status labels.
- Data is not a reconstruction of actual fills, order book between snapshots,
  volume currency, stake/liability units, fees, venue priority, ability to
  trade, or clock publication timing. Odds-root `last_updated` presence and
  recorded `total_matched` / `last_price_traded` are not order-level evidence.
- The pilot and the additional high-capture events are purpose-selected
  engineering samples. Do not extrapolate percentages to full archive,
  competition, instrument or transaction profitability.
