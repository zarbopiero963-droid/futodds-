# Audit findings — PL-16 mathematical fixes (t449u / t452u step 3)

Generated 2026-11-30 CET (Europe/Rome, UTC+1) by `PL-16_MATH_FIXES`.
This document supersedes the test-count line of the Batch 1 audit (which
incorrectly said "65 tests" after the suite grew) and records the repair of
the Batch 1 P0/P1 findings. The original Batch 1 text is preserved below
as historical record and also frozen at
`AUDIT_FINDINGS_136_SLOTS_BATCH1_FROZEN.md`.

Independent references:
`tests/scientific/independent_references.py`,
`tests/scientific/batch2_independent_references.py`.
These modules do not import `futodds`.

Full certification run (`FUTODDS_STRICT_DATA=1 FUTODDS_CERT_MODE=FULL`,
`/workspace/.venv-futodds`, 2026-11-30 19:40:23 CET (Europe/Rome, UTC+1)):
**697 passed, 0 failed, 0 skipped.** This replaces the Batch 1 line that
incorrectly said “65 tests”.

## Status after PL-16_MATH_FIXES (511 catalog slots)

| Result | Count |
|---|---:|
| `VERIFIED_INDEPENDENT` | 122 |
| `SPEC_DOCUMENTED` (implemented or specified, no independent recode in this PR) | 151 |
| `NOT_YET_VERIFIED` (still CATALOGUED skeletons) | 194 |
| `UNRESOLVED` (no recoverable name/formula; none invented) | 44 |
| `DISCREPANCY_RECORDED` | 0 (Shin 220 / PB17 repaired) |
| `SCIENTIFICALLY_VALIDATED_OOS` | 0 |
| `VENDOR_DOCUMENTED_FUTODDS` | 0 |
| IMPLEMENTED on main | 273 (136 pre-existing + 137 Batch 2) |
| Shared-symbol alias groups (pre-existing 136) | 22 groups / 54 slots, each verified individually |

Mathematical state is kept separate from predictive / OOS state. No slot is
marked `SCIENTIFICALLY_VALIDATED_OOS`. A wrong formula must not be used to
train or certify: the Shin, skew/kurtosis and ZIP defects are repaired in
`src/` before any further certification use.

### Fix 1 — Shin inversion (slots 220, PB17) — FIXED

`devig_shin` now uses $\beta=\sum_j \pi_j$ in the discriminant, matching
Shin (1993) as operationalised by Štrumbelj (2014) and the Jullien–Salanié
closed form $p_i(z)$. $z$ is the root of $\sum_i p_i(z)=1$, independently
solved with `mpmath.findroot` (50-digit working precision in the reference
solver).

On the book $(1.80, 3.60, 4.50)$ (overround $5.56\%$):

| Method | $z$ | Probabilities |
|---|---|---|
| Multiplicative de-vig (unchanged, independently verified) | — | $(0.5263, 0.2632, 0.2105)$ |
| **Pre-fix SUT** ($\sum\pi^2$, broken) | $\to 1$ | $(0.7092, 0.1773, 0.1135)$ |
| **Post-fix SUT** = independent $\sum\pi$ = mpmath | $\approx 0.0279$ | $(0.5343, 0.2602, 0.2055)$ |

Max abs error vs the independent NumPy inversion and the mpmath solver is
$\le 10^{-12}$ on the tested books. Benchmark V2 `bookmaker_shin` columns
are recomputed; V1 remains `SUPERSEDED_HISTORICAL`. See
`shin_correction` in `docs/benchmark_walkforward_v2.json` and the tabulated old-vs-new metrics in `docs/science/verification/SHIN_BENCHMARK_V2_DELTAS.md`. On full OOS 1X2, bookmaker_shin log-loss went from 1.020850 to 0.960923 (Δ −0.059927) and ECE from 0.082548 to 0.005804 (Δ −0.076744); accuracy and n were unchanged.

### Fix 2 — skewness / kurtosis — FIXED

`futodds.science.descriptive.skewness` and `kurtosis_excess` now wrap
`scipy.stats.skew` / `scipy.stats.kurtosis` with **explicit** conventions:

- `skewness(..., bias=False)` (default): bias-corrected Fisher–Pearson $G_1$,
  matching `scipy.stats.skew(x, bias=False)`. SciPy's own default is
  `bias=True` (the moment estimator $g_1$); callers must pass `bias=True`
  to match `scipy.stats.skew(x)` with no keywords.
- `kurtosis_excess(..., fisher=True, bias=False)` (defaults): bias-corrected
  Fisher excess kurtosis (Gaussian $=0$), matching
  `scipy.stats.kurtosis(x, fisher=True, bias=False)`. SciPy's defaults are
  `fisher=True, bias=True`.

On $[0,1,2,2,3,7,0,1,4]$: $G_1=1.3087$, biased $g_1=1.0796$,
bias-corrected excess kurtosis $=1.8345$, biased excess $=0.3631$.
These helpers are not themselves numbered catalog slots.

### Fix 3 — ZIP / ZINB domain checks — FIXED

Mixture weight $\pi$ is validated with explicit precedence:

1. NaN — does not raise; NaN is propagated (same policy as $\lambda$).
2. $+\infty$ — raises (`DistributionError` / `ScienceBatch2Error`, message `+inf`).
3. $-\infty$ — raises (message `-inf`).
4. finite values outside $[0,1]$ — raises (`pi must be in [0, 1]`).

The previous operator-precedence bug
`(pi < 0) | (pi > 1) & isfinite(pi)` no longer applies. Slot 6 (ZIP) and
slot 7 (ZINB) have separate tests for each case.

### Fix 4 — 54 shared-symbol slots verified individually

Each of the 54 slot IDs in the 22 pre-existing alias groups is parametrized
in `tests/scientific/test_shared_symbol_slots.py` and checked against an
independent reference or a documented architecture contract
(`run_walkforward`, `compute_profiles_for_frame` remain
`SPEC_DOCUMENTED` algorithm components, not invented formulas).

### Official-docs sync and literature DOIs (t449u point 7) — 2026-11-30 CET (Europe/Rome, UTC+1)

The OpenRouter comparison (documentation only; PR #20 was not edited) found
stale official wording on `8b166fbc` that still described pre-fix defects.
Those official files are updated in this stream. No consultant formula was
adopted without independent verification.

- `docs/science/derivations/shin.md` now describes the corrected inversion
  ($\beta=\sum_j\pi_j$). The $\sum_j\pi_j^2$ behaviour is recorded as
  historical, not current.
- Slot 6 `known_limitations` (and the ZIP card) no longer say
  “π=±inf does not raise”. They state the current precedence:
  NaN (propagate) > +inf (raise) > −inf (raise) > finite out-of-domain (raise).
- Official Markdown cards for 220 and PB17 had drifted behind the registry:
  they still showed `DISCREPANCY_RECORDED` / present-tense $\Sigma\pi^2$ after
  the code fix. Cards now match the registry (`VERIFIED_INDEPENDENT`,
  `MATHEMATICALLY_VERIFIED_ONLY`). Version history is append-only.
- **PB17 identity:** the official slot is `devig_multiplicative`,
  `devig_shin`, and `overround`. Consultant drafts that substitute Bayesian
  model averaging, an exponential tilt, or a Shin inversion omitting
  $\pi_i^2/\beta$ are not this slot and were not adopted.

Crossref Works API checks (2026-11-30 CET, Europe/Rome UTC+1), recorded only
because the work matched:

| Claimed work | DOI recorded | Crossref resolution |
|---|---|---|
| Lambert (1992), *Technometrics*, ZIP (slot 6) | `10.2307/1269547` | Title, journal, year, author Lambert match |
| Shin (1993), *The Economic Journal* 103(420) (slots 220, PB17) | `10.2307/2234240` | Title, journal, year, volume, issue, author Shin match |
| Štrumbelj (2014), *International Journal of Forecasting* (slots 220, PB17) | `10.1016/j.ijforecast.2014.02.008` | Title, journal, year, author Štrumbelj match |

Flagged **mismatched** consultant identifiers (not recorded as sources):

- `10.2307/2532662` is Thompson (1991) *Biometrics*, adaptive cluster sampling — **not** Lambert ZIP.
- `10.1016/j.ijforecast.2013.12.003` is Sestieri (2014) IJF nowcasting comments — **not** Štrumbelj 2014.
- Candidate `10.1080/00401706.1992.10485228` (Taylor & Francis form sometimes associated with Lambert 1992) returned Crossref 404 and is left unrecorded.

The Batch 1 historical wording below, and `AUDIT_FINDINGS_136_SLOTS_BATCH1_FROZEN.md`,
are unchanged.

### Batch 2 extension (137 slots now on main)

Independently recoded standard formulas and documented lab arithmetic are
`VERIFIED_INDEPENDENT` (see registry). All other Batch 2 slots are
`SPEC_DOCUMENTED` — a formula was not invented to force a pass. OpenRouter
comparison (t449u point 7) is deferred; see
`docs/science/openrouter_consultations/README.md`.

---

# Historical Batch 1 audit (frozen wording, 2026-11-30)

The Batch 1 suite count of "65 tests" below is **superseded** (it omitted
later registry/validator cases and all PL-16_MATH_FIXES tests). Findings
1–3 below describe the *pre-fix* defects and are now repaired as above.


# Audit findings — re-examination of the 136 pre-existing IMPLEMENTED slots

Generated 2026-11-30 Europe/Rome (UTC+1) by PL-16_BATCH1. Independent references:
`tests/scientific/independent_references.py`.
Suite: 65 pytest cases (57 `fast` + 8 `hard`), 0 failed, 0 skipped, 0 circular oracles.

This document records discrepancies honestly. Tolerances were not loosened to
hide them. The code under test was **not** used as its own oracle.

## Headline counts (pre-existing 136 on `main`)

| Result | Count |
|---|---:|
| Independently mathematically verified (`VERIFIED_INDEPENDENT`) | 82 |
| Standard Shin de-vig discrepancy (`DISCREPANCY_RECORDED`) | 2 (220, PB17) |
| Shared-symbol alias groups (pre-existing) | 22 groups covering 54 slots |
| Proprietary lab methods among the 136 (documented, not vendor) | 19 |
| `SCIENTIFICALLY_VALIDATED_OOS` | 0 |
| `VENDOR_DOCUMENTED_FUTODDS` attributions | 0 (none claimed; no documentary proof) |

## Finding 1 — Shin inversion uses the wrong discriminant (P0, slots 220 and PB17)

`futodds.science.scoring.devig_shin` implements

$$
p_i=\frac{\sqrt{z^2+4(1-z)\pi_i^2/\sum_j\pi_j^2}-z}{2(1-z)}
$$

The standard operational inversion (Shin 1993, as commonly stated following
Štrumbelj 2014) uses $\sum_j \pi_j$ in the denominator, **not** $\sum_j \pi_j^2$.

On the book $(1.80, 3.60, 4.50)$ (overround $5.56\%$):

| Method | $z$ | Probabilities |
|---|---|---|
| Multiplicative de-vig (SUT = independent reference) | — | $(0.5263, 0.2632, 0.2105)$ |
| Standard Shin ($\sum\pi$, independent) | $\approx 0.0279$ | $(0.5343, 0.2602, 0.2055)$ |
| SUT Shin ($\sum\pi^2$) | $\to 1$ | $(0.7092, 0.1773, 0.1135)$ |

The multiplicative branch of the same functions is independently verified
(max abs error $0$). The Shin branch is **not** certified. The independent
reference was *not* copied from the SUT formula.

## Finding 2 — `descriptive.skewness` / `kurtosis_excess` do not match their docstrings

These helpers are not themselves numbered among the 136 catalog slots, but they
are part of the pre-existing science package and may be used by later slots.

- `skewness` is documented as “bias-corrected Fisher-Pearson skewness (g1)”.
  The implementation is $m_3 / s^3$ with a $1/n$ third moment and a `ddof=1`
  standard deviation. On the probe vector
  $[0,1,2,2,3,7,0,1,4]$: SUT $=0.9048$, textbook biased $g_1=1.0796$,
  bias-corrected $G_1=1.3087$ (`scipy.stats.skew` agrees with the textbook
  values, not with the SUT).
- `kurtosis_excess` has the same mixed-moment convention and disagrees with
  both biased and unbiased Fisher excess kurtosis
  (SUT $=-0.343$, biased $=0.363$, unbiased $=1.835$).

This is recorded as a documentation / formula mismatch, not hidden by a looser
tolerance.

## Finding 3 — ZIP `π=±∞` does not raise (slot 6, robustness)

On the **valid** domain $\pi\in[0,1]$, $\lambda\ge 0$, the ZIP PMF matches the
independent mixture (max abs error $2.8\times 10^{-17}$). However

```text
(pi_arr < 0) | (pi_arr > 1) & np.isfinite(pi_arr)
```

binds `&` tighter than `|`, so non-finite `π` bypasses the domain check and
the function returns `NaN` with a `RuntimeWarning` instead of
`DistributionError`. Recorded as a robustness defect; valid-domain math still
holds.

## Finding 4 — 22 shared symbols cover 54 of the 136 slots

These are catalog aliases of one Python symbol, not 54 independent formulas.
Examples: `ratings.fit_attack_defence` (slots 11, 12, 17);
`ratings.rolling_form` (52–56); `scoring.bootstrap_metric_ci` (274, 280, 299);
`indicators_prematch.form_acceleration` (I03, I58). Every affected row in the
registry has a non-empty `shared_symbol_warning`. Independent verification of
a shared symbol is inherited by its aliases and is not counted 54 times as
54 distinct scientific results.

## Finding 5 — `scipy.stats.skellam` is a poor oracle at $\mu=0$ (not a SUT bug)

SciPy returns `NaN` for Skellam when $\mu_1=0$ or $\mu_2=0$. The FUTODDS
implementation correctly reduces to a Poisson (or a point mass at 0). The
independent reference therefore uses the Bessel / Poisson-edge formula, not
SciPy, on that boundary. Max abs error vs that reference: $5.6\times 10^{-17}$.

## Finding 6 — Finite score-matrix tails are not formula errors

Bivariate Poisson *joint* grids match the independent Karlis–Ntzoufras sum to
$\sim 10^{-17}$. Differences between a truncated-grid marginal and the
untruncated Poisson($\lambda_i+\lambda_3$) equal the omitted tail mass. This is
expected and is not recorded as a discrepancy.

## Finding 7 — Historical OOS artefacts are not a scientific certificate

Slots 1, 3, 5, 36, 37, 44, 48, 68 and 71 have
`OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` in the existing catalogue.
PL-16 did **not** re-run those walk-forwards. They are marked
`OOS_TESTED_SUPERSEDED`. `overall_scientific_certification` is at most
`MATHEMATICALLY_VERIFIED_ONLY` (when the equation itself was verified).
`real_data_test_state` is `NOT_RUN` for every slot in this batch.

## Finding 8 — Binary Brier convention (slot 281, limitation, not a hidden bug)

The implementation uses the common modern binary score $(p-y)^2$. Brier (1950)
defined the two-category score as $\sum_{j=1}^2 (f_j-E_j)^2 = 2(p-y)^2$.
Multiclass Brier matches the original $r$-category form. Recorded as a
convention limitation with a verified DOI
(`10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2`).

## What was independently verified (no discrepancy)

Standard count models (Poisson, independent Poisson, Dixon–Coles τ and matrix,
bivariate Poisson, NB2 / Gamma-Poisson, ZIP on the valid domain, Skellam
including zero-rate edges); Elo expected score and update; exponential
time-decay; conjugate Gamma-Poisson posteriors and NB2 predictives; shrinkage
$(nx+k\mu)/(n+k)$; modern scoring rules (Brier, log loss, RPS, CRPS, ECE,
sharpness, accuracy); multiplicative de-vig, overround, fair odds $1/p$, Kelly,
xPTS; Platt / temperature apply maps and PAV isotonic; 1X2 / DC / DNB / O/U /
BTTS / AH / clean-sheet identities; Shannon entropy; documented lab indicator
arithmetic (pace, form acceleration, regression potential, efficiency, etc.).
The owner Poisson $\lambda=1.5$ table matches the exact PMF at the stated
2-decimal-percent rounding.

## What was not claimed

Iterative attack–defence fitting, empirical-Bayes $k$ heuristics, walk-forward
and leakage protocols, Monte Carlo uncertainty (only seed / simplex properties
were tested), Batch 2's 137 staged slots, and all remaining catalogued slots
are **not** `VERIFIED_INDEPENDENT` in this batch. No vendor formula was
reconstructed and attributed to Futodds.
