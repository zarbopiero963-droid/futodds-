> **Status: SUPERSEDED (historical artifact).** This Benchmark V1 report is retained and must not be deleted. Scientific review continues in `docs/benchmark_walkforward_v2.md` (t431u Gates 1–5). V1 is not a certified scientific result and does not claim superiority over Futodds.

# FUTODDS PRE-MATCH — Walk-forward scientific benchmark v1

Reporting timezone: **Europe/Rome (CET, UTC+1)**. Kickoff timestamps in the source data are stored in UTC and chronological cuts use the UTC calendar date of kickoff.

Generated: 2026-11-30 (Europe/Rome).

## Scope and leakage control

- **PRE-MATCH only.** No LIVE engines were developed or evaluated.
- Every feature, rating and probability for match `m` at kickoff `t_m` uses **only finished matches with `kickoff < t_m`**.
- The current match's own FT/HT scores are never used as model inputs.
- Matches that share a kickoff timestamp never see each other's results.
- Dixon-Coles `rho`, NegBin `alpha`, Elo draw calibration and shrinkage `k` are updated from **past** matches only (month-boundary refits).
- Walk-forward split: burn-in `2024-11-11` .. `2025-05-31`, out-of-sample `2025-06-01` .. `2026-11-26` (18 complete months).

## Row filtering (exact)

- Total CSV_MASTER rows: **272119**
- Unique `(kickoff, home, away)` keys: **271348**
- Duplicate extra rows excluded from history/eval: **771** (705 keys)
- TBC rows excluded: **13**
- History & evaluation universe (primary official `status=FT` with integer goals): **257901**
- Excluded AET / FT_PEN / AWARDED: 439 / 1580 / 76
- Match-level shots and xG are **not present** in CSV_MASTER result columns; those profile fields are NaN.
- History and evaluation use only status==FT primary rows with non-negative integer goals and non-TBC team names.
- AET, FT_PEN and AWARDED are excluded because stored goals may include extra time or official awards, which would distort 90-minute markets.
- NS, POSTPONED, CANCELLED, HT, LIVE and other incomplete statuses are excluded from history updates and from target evaluation.
- Duplicate (kickoff, home, away) rows (same score, different odds) are retained in the lossless compact extract; only the first row after a stable sort is used for history and evaluation.
- Match-level shots and xG are not present in CSV_MASTER result columns; profile shot/xG means are therefore NaN (documented, not imputed).
- Zero-leakage rule: features for match m use only kickoff < t_m.

## Futodds historical probabilities — temporal legitimacy

**Verdict: `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`**

- Each match appears in a single daily CSV that already carries the official result for FT rows; there is no dated pre-kickoff snapshot of the same probability vector.
- Probabilities also appear on NS / postponed rows (supporting the existence of a pre-match feed) and NS vs FT sharpness is similar, but this only shows that *some* probabilities are issued without a result, not that the FT-row values were frozen at kickoff.
- Therefore Futodds historical probabilities are used as a benchmark with an explicit TEMPORAL_STATUS_UNVERIFIED_CAVEAT and are not labelled TEMPORALLY_VERIFIED.

- Futodds 1X2 log-loss on FT rows with scores and probabilities: **0.9912210308671119** (n=245048).
- Shin-devigged bookmaker 1X2 log-loss on the common subset: **1.0240861046693484** (n=235799); Futodds − bookmaker = -0.03050706442504092.
- These historical Futodds probabilities are reported as a benchmark **with caveat**, not as a TEMPORALLY_VERIFIED pre-kickoff feed.

## Models

| Model | Description | Causal fit |
|---|---|---|
| empirical_baseline | Expanding league frequencies with Dirichlet smoothing, shrunk toward the global prior when the league sample is small | counts updated after each finished match |
| poisson | Time-decayed (half-life 365 days) team home/away scoring and concession rates, geometric attack–defence combination, mild renormalization to the league total | incremental |
| dixon_coles | Same lambdas as Poisson, plus `rho` estimated by 1-D MLE on past pre-match lambdas and results at month boundaries | month-boundary MLE |
| dynamic_elo | Causal match-by-match Elo (K=20, HA=65); 1X2 from a three-way Elo map; totals/BTTS/CS from Elo-implied expected goals | incremental |
| gamma_poisson | Same lambdas as Poisson, Negative-Binomial / Gamma-Poisson score matrix with `alpha` from a past-residual moment estimator | month-boundary moments |
| hierarchical_eb | Poisson lambdas with stronger empirical-Bayes shrinkage toward the league prior | incremental + EB k |
| bookmaker_shin | Shin (1993) de-vig of `odds_ft_*`, `odds_over_2.5` / under, `odds_btts_*`, `odds_over_0.5_1h` / under | no fit (market transform) |
| futodds_original | Vendor `prob_*` columns (percentages renormalized to a simplex), **temporal status unverified** | no fit |

A multiplicative de-vig bookmaker variant was also computed as a sensitivity check and is stored in the JSON artifact.

We do **not** claim superiority over Futodds or over the bookmaker unless the out-of-sample log-loss delta 95% CI lies entirely below zero on the declared common-support subset.

## Out-of-sample results

### 1x2_ft

Common-support n = **172309**.

**Full valid subset (per model)**

| Model | n | Log loss | 95% CI | Brier | RPS | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---:|---|---|
| empirical_baseline | 182965 | 1.0592 | [1.0579, 1.0604] | 0.6412 | 0.2324 | 0.0066 | 0.4427 | — | — |
| poisson | 182965 | 1.0385 | [1.0371, 1.0399] | 0.6245 | 0.2241 | 0.0201 | 0.4766 | — | — |
| dixon_coles | 182965 | 1.0386 | [1.0373, 1.0400] | 0.6246 | 0.2241 | 0.0213 | 0.4766 | — | — |
| dynamic_elo | 182965 | 1.0322 | [1.0307, 1.0340] | 0.6197 | 0.2210 | 0.0263 | 0.4834 | — | — |
| gamma_poisson | 182965 | 1.0389 | [1.0376, 1.0402] | 0.6252 | 0.2245 | 0.0213 | 0.4766 | — | — |
| hierarchical_eb | 182965 | 1.0472 | [1.0460, 1.0486] | 0.6309 | 0.2272 | 0.0217 | 0.4652 | — | — |
| bookmaker_shin | 182599 | 1.0208 | [1.0172, 1.0243] | 0.5980 | 0.2096 | 0.0822 | 0.5414 | — | — |
| futodds_original | 172611 | 0.9942 | [0.9922, 0.9963] | 0.5937 | 0.2091 | 0.0039 | 0.5148 | — | — |

**Common-support subset**

| Model | n | Log loss | 95% CI | Brier | RPS | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---:|---|---|
| empirical_baseline | 172309 | 1.0604 | [1.0592, 1.0616] | 0.6419 | 0.2323 | 0.0067 | 0.4417 | 0.0373 [0.0336, 0.0409] | 0.0654 [0.0636, 0.0671] |
| poisson | 172309 | 1.0381 | [1.0368, 1.0396] | 0.6245 | 0.2237 | 0.0202 | 0.4760 | 0.0150 [0.0113, 0.0182] | 0.0431 [0.0415, 0.0445] |
| dixon_coles | 172309 | 1.0382 | [1.0369, 1.0397] | 0.6246 | 0.2237 | 0.0214 | 0.4760 | 0.0151 [0.0114, 0.0183] | 0.0432 [0.0417, 0.0447] |
| dynamic_elo | 172309 | 1.0324 | [1.0309, 1.0341] | 0.6197 | 0.2206 | 0.0266 | 0.4836 | 0.0093 [0.0058, 0.0125] | 0.0374 [0.0360, 0.0388] |
| gamma_poisson | 172309 | 1.0388 | [1.0376, 1.0403] | 0.6253 | 0.2241 | 0.0212 | 0.4760 | 0.0157 [0.0121, 0.0189] | 0.0438 [0.0422, 0.0452] |
| hierarchical_eb | 172309 | 1.0468 | [1.0455, 1.0481] | 0.6308 | 0.2268 | 0.0215 | 0.4648 | 0.0237 [0.0198, 0.0269] | 0.0517 [0.0500, 0.0533] |
| bookmaker_shin | 172309 | 1.0231 | [1.0194, 1.0271] | 0.5999 | 0.2101 | 0.0823 | 0.5396 | — | — |
| futodds_original | 172309 | 0.9951 | [0.9931, 0.9972] | 0.5942 | 0.2093 | 0.0039 | 0.5143 | — | — |

Monthly out-of-sample log-loss standard deviation (stability, full valid subset):

- `empirical_baseline`: monthly mean=1.0586, monthly std=0.0054, months=18
- `poisson`: monthly mean=1.0388, monthly std=0.0045, months=18
- `dixon_coles`: monthly mean=1.0389, monthly std=0.0044, months=18
- `dynamic_elo`: monthly mean=1.0322, monthly std=0.0060, months=18
- `gamma_poisson`: monthly mean=1.0389, monthly std=0.0044, months=18
- `hierarchical_eb`: monthly mean=1.0477, monthly std=0.0048, months=18
- `bookmaker_shin`: monthly mean=1.0194, monthly std=0.0141, months=18
- `futodds_original`: monthly mean=0.9927, monthly std=0.0094, months=18

### over_under_2_5_ft

Common-support n = **160441**.

**Full valid subset (per model)**

| Model | n | Log loss | 95% CI | Brier | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---|---|
| empirical_baseline | 182965 | 0.6677 | [0.6667, 0.6685] | 0.2375 | 0.0148 | 0.5918 | — | — |
| poisson | 182965 | 0.6642 | [0.6630, 0.6652] | 0.2357 | 0.0144 | 0.5982 | — | — |
| dixon_coles | 182965 | 0.6642 | [0.6630, 0.6652] | 0.2357 | 0.0144 | 0.5982 | — | — |
| dynamic_elo | 182965 | 0.6870 | [0.6864, 0.6876] | 0.2469 | 0.0092 | 0.5548 | — | — |
| gamma_poisson | 182965 | 0.6659 | [0.6649, 0.6668] | 0.2366 | 0.0332 | 0.5946 | — | — |
| hierarchical_eb | 182965 | 0.6655 | [0.6643, 0.6665] | 0.2363 | 0.0135 | 0.5964 | — | — |
| bookmaker_shin | 170048 | 0.6776 | [0.6753, 0.6799] | 0.2391 | 0.0756 | 0.6089 | — | — |
| futodds_original | 172611 | 0.6571 | [0.6558, 0.6584] | 0.2326 | 0.0082 | 0.6073 | — | — |

**Common-support subset**

| Model | n | Log loss | 95% CI | Brier | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---|---|
| empirical_baseline | 160441 | 0.6697 | [0.6687, 0.6706] | 0.2385 | 0.0129 | 0.5874 | -0.0078 [-0.0094, -0.0061] | 0.0104 [0.0096, 0.0111] |
| poisson | 160441 | 0.6658 | [0.6647, 0.6670] | 0.2366 | 0.0132 | 0.5944 | -0.0116 [-0.0130, -0.0101] | 0.0065 [0.0058, 0.0072] |
| dixon_coles | 160441 | 0.6658 | [0.6647, 0.6670] | 0.2366 | 0.0132 | 0.5944 | -0.0116 [-0.0130, -0.0101] | 0.0065 [0.0058, 0.0072] |
| dynamic_elo | 160441 | 0.6883 | [0.6876, 0.6890] | 0.2476 | 0.0148 | 0.5495 | 0.0108 [0.0088, 0.0130] | 0.0290 [0.0278, 0.0303] |
| gamma_poisson | 160441 | 0.6676 | [0.6666, 0.6686] | 0.2375 | 0.0322 | 0.5903 | -0.0099 [-0.0115, -0.0083] | 0.0082 [0.0075, 0.0090] |
| hierarchical_eb | 160441 | 0.6672 | [0.6660, 0.6683] | 0.2372 | 0.0128 | 0.5922 | -0.0103 [-0.0118, -0.0088] | 0.0078 [0.0071, 0.0086] |
| bookmaker_shin | 160441 | 0.6775 | [0.6752, 0.6797] | 0.2391 | 0.0751 | 0.6085 | — | — |
| futodds_original | 160441 | 0.6593 | [0.6581, 0.6607] | 0.2336 | 0.0084 | 0.6039 | — | — |

Monthly out-of-sample log-loss standard deviation (stability, full valid subset):

- `empirical_baseline`: monthly mean=0.6667, monthly std=0.0087, months=18
- `poisson`: monthly mean=0.6633, monthly std=0.0096, months=18
- `dixon_coles`: monthly mean=0.6633, monthly std=0.0096, months=18
- `dynamic_elo`: monthly mean=0.6867, monthly std=0.0062, months=18
- `gamma_poisson`: monthly mean=0.6650, monthly std=0.0092, months=18
- `hierarchical_eb`: monthly mean=0.6646, monthly std=0.0096, months=18
- `bookmaker_shin`: monthly mean=0.6770, monthly std=0.0105, months=18
- `futodds_original`: monthly mean=0.6558, monthly std=0.0112, months=18

### btts_ft

Common-support n = **125286**.

**Full valid subset (per model)**

| Model | n | Log loss | 95% CI | Brier | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---|---|
| empirical_baseline | 182965 | 0.6844 | [0.6838, 0.6850] | 0.2457 | 0.0090 | 0.5520 | — | — |
| poisson | 182965 | 0.6911 | [0.6899, 0.6922] | 0.2484 | 0.0397 | 0.5536 | — | — |
| dixon_coles | 182965 | 0.6912 | [0.6901, 0.6924] | 0.2485 | 0.0404 | 0.5536 | — | — |
| dynamic_elo | 182965 | 0.6957 | [0.6949, 0.6964] | 0.2512 | 0.0475 | 0.5323 | — | — |
| gamma_poisson | 182965 | 0.6877 | [0.6869, 0.6885] | 0.2471 | 0.0288 | 0.5475 | — | — |
| hierarchical_eb | 182965 | 0.6926 | [0.6915, 0.6938] | 0.2491 | 0.0423 | 0.5522 | — | — |
| bookmaker_shin | 130425 | 0.6980 | [0.6960, 0.7000] | 0.2505 | 0.0713 | 0.5659 | — | — |
| futodds_original | 172611 | 0.6797 | [0.6789, 0.6808] | 0.2434 | 0.0087 | 0.5669 | — | — |

**Common-support subset**

| Model | n | Log loss | 95% CI | Brier | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---|---|
| empirical_baseline | 125286 | 0.6852 | [0.6845, 0.6859] | 0.2461 | 0.0103 | 0.5494 | -0.0123 [-0.0142, -0.0107] | 0.0041 [0.0034, 0.0047] |
| poisson | 125286 | 0.6877 | [0.6867, 0.6890] | 0.2471 | 0.0284 | 0.5525 | -0.0098 [-0.0112, -0.0083] | 0.0066 [0.0059, 0.0072] |
| dixon_coles | 125286 | 0.6878 | [0.6868, 0.6891] | 0.2472 | 0.0288 | 0.5527 | -0.0097 [-0.0111, -0.0082] | 0.0067 [0.0061, 0.0074] |
| dynamic_elo | 125286 | 0.6965 | [0.6956, 0.6975] | 0.2516 | 0.0507 | 0.5299 | -0.0010 [-0.0031, 0.0009] | 0.0154 [0.0144, 0.0165] |
| gamma_poisson | 125286 | 0.6877 | [0.6868, 0.6885] | 0.2472 | 0.0323 | 0.5433 | -0.0099 [-0.0117, -0.0082] | 0.0065 [0.0059, 0.0072] |
| hierarchical_eb | 125286 | 0.6890 | [0.6879, 0.6903] | 0.2477 | 0.0304 | 0.5514 | -0.0085 [-0.0100, -0.0070] | 0.0078 [0.0072, 0.0086] |
| bookmaker_shin | 125286 | 0.6975 | [0.6956, 0.6996] | 0.2502 | 0.0708 | 0.5666 | — | — |
| futodds_original | 125286 | 0.6812 | [0.6802, 0.6821] | 0.2441 | 0.0064 | 0.5633 | — | — |

Monthly out-of-sample log-loss standard deviation (stability, full valid subset):

- `empirical_baseline`: monthly mean=0.6842, monthly std=0.0031, months=18
- `poisson`: monthly mean=0.6913, monthly std=0.0037, months=18
- `dixon_coles`: monthly mean=0.6915, monthly std=0.0037, months=18
- `dynamic_elo`: monthly mean=0.6961, monthly std=0.0049, months=18
- `gamma_poisson`: monthly mean=0.6876, monthly std=0.0030, months=18
- `hierarchical_eb`: monthly mean=0.6930, monthly std=0.0039, months=18
- `bookmaker_shin`: monthly mean=0.6980, monthly std=0.0067, months=18
- `futodds_original`: monthly mean=0.6792, monthly std=0.0054, months=18

### over_0_5_ht

Common-support n = **88963**.

**Full valid subset (per model)**

| Model | n | Log loss | 95% CI | Brier | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---|---|
| empirical_baseline | 180840 | 0.5862 | [0.5845, 0.5882] | 0.1989 | 0.0115 | 0.7197 | — | — |
| poisson | 180840 | 0.5853 | [0.5835, 0.5874] | 0.1985 | 0.0112 | 0.7187 | — | — |
| dixon_coles | 180840 | 0.5853 | [0.5835, 0.5874] | 0.1985 | 0.0112 | 0.7187 | — | — |
| dynamic_elo | 180840 | 0.5936 | [0.5915, 0.5957] | 0.2019 | 0.0144 | 0.7196 | — | — |
| gamma_poisson | 180840 | 0.5853 | [0.5835, 0.5874] | 0.1985 | 0.0112 | 0.7187 | — | — |
| hierarchical_eb | 180840 | 0.5853 | [0.5835, 0.5874] | 0.1985 | 0.0112 | 0.7187 | — | — |
| bookmaker_shin | 119152 | 0.6401 | [0.6361, 0.6445] | 0.2153 | 0.1152 | 0.7083 | — | — |
| futodds_original | 132209 | 0.6055 | [0.6023, 0.6087] | 0.2059 | 0.0794 | 0.7162 | — | — |

**Common-support subset**

| Model | n | Log loss | 95% CI | Brier | ECE | Accuracy | Δll vs bookmaker (95% CI) | Δll vs Futodds (95% CI) |
|---|---:|---:|---|---:|---:|---:|---|---|
| empirical_baseline | 88963 | 0.5993 | [0.5965, 0.6019] | 0.2049 | 0.0053 | 0.7063 | -0.0444 [-0.0467, -0.0418] | -0.0183 [-0.0199, -0.0164] |
| poisson | 88963 | 0.5980 | [0.5953, 0.6007] | 0.2044 | 0.0084 | 0.7060 | -0.0457 [-0.0480, -0.0432] | -0.0196 [-0.0212, -0.0178] |
| dixon_coles | 88963 | 0.5980 | [0.5953, 0.6007] | 0.2044 | 0.0084 | 0.7060 | -0.0457 [-0.0480, -0.0432] | -0.0196 [-0.0212, -0.0178] |
| dynamic_elo | 88963 | 0.6069 | [0.6037, 0.6098] | 0.2080 | 0.0252 | 0.7062 | -0.0368 [-0.0391, -0.0344] | -0.0107 [-0.0121, -0.0092] |
| gamma_poisson | 88963 | 0.5980 | [0.5953, 0.6007] | 0.2044 | 0.0084 | 0.7060 | -0.0457 [-0.0480, -0.0432] | -0.0196 [-0.0212, -0.0178] |
| hierarchical_eb | 88963 | 0.5980 | [0.5953, 0.6007] | 0.2044 | 0.0084 | 0.7060 | -0.0457 [-0.0480, -0.0432] | -0.0196 [-0.0212, -0.0178] |
| bookmaker_shin | 88963 | 0.6437 | [0.6383, 0.6489] | 0.2168 | 0.1171 | 0.7062 | — | — |
| futodds_original | 88963 | 0.6176 | [0.6133, 0.6215] | 0.2113 | 0.0840 | 0.7061 | — | — |

Monthly out-of-sample log-loss standard deviation (stability, full valid subset):

- `empirical_baseline`: monthly mean=9.6492, monthly std=0.6044, months=18
- `poisson`: monthly mean=9.6492, monthly std=0.6044, months=18
- `dixon_coles`: monthly mean=9.6492, monthly std=0.6044, months=18
- `dynamic_elo`: monthly mean=9.6492, monthly std=0.6044, months=18
- `gamma_poisson`: monthly mean=9.6492, monthly std=0.6044, months=18
- `hierarchical_eb`: monthly mean=9.6492, monthly std=0.6044, months=18
- `bookmaker_shin`: monthly mean=10.0602, monthly std=0.4754, months=18
- `futodds_original`: monthly mean=9.8008, monthly std=0.6019, months=14

### correct_score_ft

Common-support n = **182965**.

**Full valid subset (per model)**

| Model | n | Log loss | 95% CI | Brier | Top-1 | Top-3 |
|---|---:|---:|---|---:|---:|---:|
| empirical_baseline | 182965 | 2.9930 | [2.9898, 2.9964] | 0.9397 | 0.1043 | 0.2809 |
| poisson | 182965 | 2.9528 | [2.9494, 2.9565] | 0.9363 | 0.1118 | 0.2949 |
| dixon_coles | 182965 | 2.9528 | [2.9493, 2.9564] | 0.9363 | 0.1120 | 0.2952 |
| dynamic_elo | 182965 | 2.9977 | [2.9948, 3.0009] | 0.9409 | 0.1047 | 0.2799 |
| gamma_poisson | 182965 | 2.9453 | [2.9422, 2.9486] | 0.9361 | 0.1113 | 0.2925 |
| hierarchical_eb | 182965 | 2.9673 | [2.9640, 2.9710] | 0.9375 | 0.1100 | 0.2908 |
| bookmaker_shin | 0 | — | — | — | — | — |
| futodds_original | 0 | — | — | — | — | — |

**Common-support subset**

| Model | n | Log loss | 95% CI | Brier | Top-1 | Top-3 |
|---|---:|---:|---|---:|---:|---:|
| empirical_baseline | 182965 | 2.9930 | [2.9898, 2.9964] | 0.9397 | 0.1043 | 0.2809 |
| poisson | 182965 | 2.9528 | [2.9494, 2.9565] | 0.9363 | 0.1118 | 0.2949 |
| dixon_coles | 182965 | 2.9528 | [2.9493, 2.9564] | 0.9363 | 0.1120 | 0.2952 |
| dynamic_elo | 182965 | 2.9977 | [2.9948, 3.0009] | 0.9409 | 0.1047 | 0.2799 |
| gamma_poisson | 182965 | 2.9453 | [2.9422, 2.9486] | 0.9361 | 0.1113 | 0.2925 |
| hierarchical_eb | 182965 | 2.9673 | [2.9640, 2.9710] | 0.9375 | 0.1100 | 0.2908 |

Monthly out-of-sample log-loss standard deviation (stability, full valid subset):

- `empirical_baseline`: monthly mean=2.9951, monthly std=0.0403, months=18
- `poisson`: monthly mean=2.9558, monthly std=0.0438, months=18
- `dixon_coles`: monthly mean=2.9557, monthly std=0.0438, months=18
- `dynamic_elo`: monthly mean=3.0016, monthly std=0.0482, months=18
- `gamma_poisson`: monthly mean=2.9472, monthly std=0.0399, months=18
- `hierarchical_eb`: monthly mean=2.9707, monthly std=0.0440, months=18

## Status vocabulary

- Components implemented in code are `IMPLEMENTED`.
- Only models that were actually fit on past folds in this walk-forward carry `TRAINED`.
- Only those same models, evaluated out-of-sample with the metrics above, carry `VALIDATED`, with this artifact as the reference. Validation here means 'measured out of sample', **not** a claim of scientific superiority.
- Bookmaker de-vig and Futodds original probabilities are transforms / vendor outputs, not trained FUTODDS models.

## Pre-certification audit (mandatory before certified metrics)

A separate pre-certification audit was run on the certified CSV_MASTER extract and the leak-free profile engine before treating the walk-forward numbers as certified laboratory measurements. The audit file is `precertification_audit_v1.json`.

### 1. Feature timestamps

- The prepared `kickoff` column is **kickoff UTC**.
- Computed PRE-MATCH features (team profiles, league profiles, Elo, decayed attack/defence, empirical counts) for match `m` use only finished matches with **`kickoff_utc < t_m`** (strict). Same-kickoff matches never observe each other. The current match's own FT/HT scores are never inputs.
- `row_id` is a stable kickoff-UTC order: **verified**.
- Futodds CSV `prob_*` columns and vendor averages (`vendor_*_avg`, `vendor_*_games_used`) live on the same end-of-day row as the official result. Their **pre-match calculation timestamp is unproven**. They are labelled `TEMPORAL_STATUS_UNVERIFIED_CAVEAT` and are **not** certified leak-free PRE-MATCH features.

### 2. Match collision handling

- Unique match key used for history, training and evaluation: `kickoff_utc|home|away` (CSV namespace). **Not** `id_betfair`.
- Reference source collisions on `(date, time, home, away)`: 706 (per-ZIP sum). In this extract, after using kickoff UTC: **705** colliding keys and **771** extra rows.
- After a stable sort, only the first row of each match key is `is_primary`. Non-primary rows are excluded from history updates and from walk-forward evaluation, so they cannot leak across burn-in / OOS splits or inflate `n`. Verified: **0** non-primary rows in the history/eval universe.
- `id_betfair` in-ZIP colliding groups: **335** (matches the published audit). Globally, 411 distinct colliding `id_betfair` values (879 rows). Some collisions are NS+FT copies of one fixture; others are **different fixtures sharing one id** (so `id_betfair` is not a unique match key).
- CSV `id_betfair` (example 34759166) is a **distinct identifier namespace** from Parquet `event_id` and API `fixture_id` (example 9568409). Cross-namespace equality and joins are refused by `futodds.identity` and are covered by unit tests. They were never used as a join key in this laboratory.

### 3. Anti-leakage future-perturbation test

On a real 80-row chronological slice from CSV_MASTER, every match with `kickoff_utc >= t` was mutated (goals, HT, corners). Pre-match team and league profile features at time `t` were **bit-identical** (832 values compared, **0** differences; 56 future matches mutated). The same contract is also enforced by synthetic unit tests in `tests/profiles/test_anti_leakage.py`.

**Pre-certification verdict: PASS.** The walk-forward metrics below are certified as leak-free out-of-sample measurements of *our* models. Futodds original probabilities remain a benchmark with `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`.

## Scientific reading (no overall superiority claim)

- On **1X2 FT** (common support n=172,309) the Shin-devigged bookmaker and especially Futodds original probabilities have lower log loss than every laboratory model. The 95% CIs for model minus bookmaker / minus Futodds lie entirely *above* zero. We do **not** claim superiority over Futodds or the bookmaker on 1X2.
- On **Over/Under 2.5** and **BTTS**, several leak-free models beat the Shin bookmaker (CI entirely below zero) but **not** Futodds original probabilities.
- On **Over 0.5 HT** (common support n=88,963) the leak-free Poisson-family models have lower log loss than both the Shin bookmaker and the Futodds `prob_over_0.5_ht` column, with 95% CIs excluding zero. This is an out-of-sample measurement on one market, and the Futodds column is temporally unverified. It is **not** a declaration that the FUTODDS system as a whole outperforms the vendor.
- Correct-score (0-0..4-4 + AOH/AOA/AOD) is evaluated only for models that emit a score matrix; bookmaker and Futodds CS probabilities are not present in the CSV.

`TRAINED` / `VALIDATED` in the 511-slot catalog refers only to models actually fit and scored in this walk-forward, with a pointer to this artifact. `VALIDATED` means "measured out of sample", not scientific superiority.
