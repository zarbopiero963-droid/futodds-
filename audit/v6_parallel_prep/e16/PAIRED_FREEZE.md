# E16 — paired forecast freeze and one label release (synthetic only)

Extends the existing admission checker in draft PR #54
(a025840b21abdd4ec0a11f4f8f17ab18ac353740). It does not import provider
data, run the model, integrate the E13 runtime, or change any other PR.

The evaluator first calls freeze with bounded canonical JSON bytes and three
separately expected SHA-256 pins (registration, frozen receipt, and label
custody). The receipt may contain a label hash and recorded provenance but must
not contain outcomes. Both fitted artifact receipts must match their registered
role and attest that all training inputs were available by fit completion,
before selection/freeze. Cohort admission checks one league and market, exact
match/market/kickoff/cutoff pairs and clean source/settlement declarations.
The caller supplies a separate expected commitment map for each role and
cohort-row identity, from an independently trusted receipt store in a future
integration. The commitment digest binds exact rational probabilities, row
identity and its declared UTC commitment, the role, forecast-source and
availability declarations, and fit artifact/source/timing metadata. Every
commitment follows its forecast availability, is no later than its own
cutoff and is present by aggregate packet seal. The packet must be sealed
before the benchmark's label release, but need not precede the earliest
provider publication for an earlier row: every forecast is individually
committed already. Each role must provide all pre-cutoff forecast rows. The
label source digest must differ from each declared training-source digest.

The separate scorer consumes canonical label bytes once per in-memory
instance, including an unsuccessful attempt. It refuses already opened or
unavailable custody, early release, wrong source/hash, incomplete support,
mismatched or unavailable labels and fewer than two observed categories.
A deterministic concurrency test verifies cannot score twice on that object.
It reports paired multiclass Brier (sum over classes) and Log Loss on the
exact same observations, with no ranking or promotion. Nothing writes to a
persistent consumed-receipt ledger; recreating a scorer is not a trusted new
holdout. SHA-256 establishes byte identity, not independent ownership,
timestamps, completeness, secrecy, or absence of earlier use. The fixture
constructs expected digests separately as a stand-in; no claim that an actual
independent receipt store exists or that caller-declared clocks are authentic. The synthetic
proof explicitly grants no real OOS certification.

## Prior-use handling and training dependency

The November 1–24 historical interval is treated as used. To avoid silently
admitting the wrong year, this isolated protocol conservatively embargoes
November 1–24 UTC in every year for both cohort window overlap and match
kickoff/cutoff, pending a separately verified exact prior-use ledger. Holdout
windows are half-open [start,end) in UTC and measured by actual elapsed time,
at most 366 UTC days. It may
overblock periods; it is not evidence that every year was actually used.
No genuinely unused PL-10 labels or independent custody receipt were
established in this check. PL-10 was not opened or re-used; the only run is
the synthetic fixture.

Draft E13 #51 (39b96235f58c96873d5770cb000aa5cf43a75de7) calculates historical
holdout labels and evaluates them in the same model entrypoint. Those results
are replay and cannot be relabeled as sealed holdout. Authentic integration
needs separate fixture/features and label access, committed code/model/split/
prediction receipts, independently timestamped labels and a trusted durable
one-release ledger, enough held-out support, review and the E15 gates.
This synthetic benchmark does not certify training, historical data provenance,
probability calibration, production deployment, or a model decision.

Local suite, which also discovers the original admission fixtures:
~~~bash
python3 -B -m unittest discover -s audit/v6_parallel_prep/e16 -p 'test_*.py'
~~~
