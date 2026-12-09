# E11 corner/card as-of receipt preparation

This prototype complements the first-goal competing-risk sketch in PR #49.
It exercises separate CORNER and CARD event families using synthetic receipts
only. It does not derive goal, corner or card probabilities or authenticate a
feed. It does not connect to LIVE, trade, or expose a production service.

- Input observation is (period, elapsed seconds); supplied durations include
  modeled stoppage time. At period start the previous period's covered prefix
  still counts. Every event is exact or bounded by a nonempty half-open interval.
- Receipt timestamps are a separate causal clock (caller-attested integer
  epoch seconds). Only receipts available at or before the replay cutoff may
  affect valid inputs. Never infer occurrence ordering from receipt order.
- A visible same-family, same-scope coverage receipt is mandatory before returning counts
  or asserting zero events. It attests continuous coverage from start of the
  modeled horizon. This claim must later be verified against a real feed;
  missing coverage is not equivalent to zero events. Query, events and coverage
  use an explicit `(source_key, match_key)` scope. Visible receipts from other
  fixtures or feeds cannot supply coverage, join counts or conflict on a key.
  Scope checks do not authenticate the supplied labels. Authenticated provider
  completeness, corrections and source availability are not implemented.
- An uncertain event straddling cutoff prevents a certified count from this
  prototype. Overlapping occurrence windows can make the first side ambiguous
  even when counts are known. Conflicting visible revisions fail closed;
  same-payload replay is idempotent. Explicit provider event eligibility
  (e.g. second yellow, staff cards and corner retakes), precision/monotonicity
  and eventual canonical correction policy are still separate requirements.
- No case claims HARD REAL DATA, chronology from an actual feed, calibration,
  walk-forward/OOS or operational certification.

Independent reference: enumerate every assignment of integer-second clocks on
64 short interval combinations, permitting ties. Verify possible first sides
against every realization; additional fixtures exercise availability, stoppage
time, same-family coverage, duplicate receipts and an uncertain cutoff.
The permanent HARD and REGRESSION gates execute both synthetic E11 suites via
`tests/test_v6_e11_permanent_preparation.py`. To run the fixture suites directly
on Linux:

~~~bash
python3 -B -m unittest discover -s audit/v6_parallel_prep/e11 -p 'test_*.py'
~~~
