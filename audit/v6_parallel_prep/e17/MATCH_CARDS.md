# Local PRE-MATCH replay cards (draft, synthetic only)

Run `python -B e17_match_cards.py --db <private-sqlite> seal` with a
JSON forecast envelope on stdin. The four fields are `namespace`
(`SYNTHETIC_*`), `code_sha256`, `input_receipt_sha256`, and `record`
(the existing E17 PRE-MATCH record, including model, data, probabilities
and clocks). Supply exact, independently managed digests; this witness
checks their shape and binds them, not their origin. No outcomes or metrics
are accepted at this stage.

A later, separate process may use `append <card_key> <forecast_sha>`
with a JSON observation on stdin: `namespace`, `match_id`, `market`,
`kickoff_utc`, `observed_utc`, `source_receipt_sha256`, `status`,
`home_goals`, `away_goals`. The two clocks must agree with the sealed
fixture and put the observation strictly after kickoff. The source receipt
must differ from the forecast input receipt. A synthetic regulation outcome
uses `FINAL_REGULATION_FIXTURE`; `VOID` requires null goal counts.
The status is declared fixture input, not verified provider evidence.

The `read <card_key>` command shows the sealed forecast plus outcome and
derived metrics, or an explicit not-evaluable reason. Brier is the sum of
squared class errors; zero mass on the true class gives infinite log loss
(represented as null plus an explicit status, never silently capped).
Tied top picks are not scored as a correct/incorrect pick. Replay of exact
inputs is idempotent; conflicting receipts cannot replace stored rows.
Use an owner-only directory; no network, external data, or monetary action.
This is one local ledger, not audited multi-host or tamper-resistant
custody, a qualified PIT backtest, or actual PRE-MATCH issuance. IDs never
join across namespaces; no real fixture linkage is inferred.
