# Benchmark V2 `bookmaker_shin` old vs new (PL-16 Shin correction)

Reporting timezone: **Europe/Rome (CET, UTC+1)**.

The pre-fix artifact (generated 2026-11-30 18:02:40 CET) used $\sum\pi_j^2$
in the Shin discriminant and is retained in git history on `main`
(`b1b3763`) and in the isolated checkpoint
`pl16_fix_checkpoints/pre_fix_docs_history/`.
Benchmark V1 (`docs/benchmark_walkforward_v1.*`) was **not** modified and
remains `SUPERSEDED_HISTORICAL`.

The regenerated V2 artifact was written at **2026-11-30 19:37:08 CET
(Europe/Rome, UTC+1)** after recomputing `bookmaker_shin` with
$\beta=\sum_j\pi_j$. Sensitivity lag tables do not use Shin and were
copied unchanged. Row counts (`n`) are identical, as is classification
accuracy (the argmax outcome did not change). Log-loss, Brier and ECE
improve because the broken inversion was badly miscalibrated.

## full-valid subset, full OOS

| Market | n | log-loss old → new (Δ) | Brier old → new (Δ) | ECE old → new (Δ) | accuracy |
|---|---:|---|---|---|---:|
| 1X2 FT | 182615 | 1.020850 → 0.960923 (−0.059927) | 0.598042 → 0.570542 (−0.027500) | 0.082548 → 0.005804 (−0.076744) | 0.541379 (unchanged) |
| Over/Under 2.5 FT | 170063 | 0.677635 → 0.655154 (−0.022481) | 0.478215 → 0.463455 (−0.014760) | 0.074832 → 0.004974 (−0.069858) | 0.608863 (unchanged) |
| BTTS FT | 130428 | 0.698041 → 0.679978 (−0.018063) | 0.500959 → 0.486932 (−0.014027) | 0.070860 → 0.012957 (−0.057903) | 0.565914 (unchanged) |
| Over 0.5 HT | 119158 | 0.640118 → 0.591492 (−0.048626) | 0.430649 → 0.403349 (−0.027299) | 0.115171 → 0.002001 (−0.113171) | 0.708270 (unchanged) |
| Correct score FT | 0 | unavailable (no bookmaker CS odds in the extract) | | | |

## Independent holdout, full-valid subset

| Market | n | log-loss old → new (Δ) | Brier old → new (Δ) | ECE old → new (Δ) |
|---|---:|---|---|---|
| 1X2 FT | 32343 | 1.016319 → 0.958129 (−0.058190) | 0.595055 → 0.568653 (−0.026402) | 0.080749 → 0.008768 (−0.071981) |
| Over/Under 2.5 FT | 30801 | 0.677042 → 0.655177 (−0.021865) | 0.478229 → 0.463601 (−0.014628) | 0.073478 → 0.005532 (−0.067946) |
| BTTS FT | 26693 | 0.701694 → 0.679520 (−0.022174) | 0.503181 → 0.486413 (−0.016769) | 0.079386 → 0.017221 (−0.062165) |
| Over 0.5 HT | 21784 | 0.644207 → 0.585185 (−0.059023) | 0.429255 → 0.397269 (−0.031986) | 0.126061 → 0.006800 (−0.119262) |

These are descriptive scoring changes from correcting the inversion. They
are **not** a claim of scientific superiority over Futodds.
