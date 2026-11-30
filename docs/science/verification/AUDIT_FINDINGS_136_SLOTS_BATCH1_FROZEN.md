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
