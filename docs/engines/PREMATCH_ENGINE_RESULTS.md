# PRE-MATCH engines: per-league walk-forward training, calibration and comparison

Generated: **2026-11-30 23:16:49 CET (Europe/Rome, UTC+1)**. Status: **PRELIMINARY ENGINEERING RESULTS**. No scientific certification, no claim of superiority, no real-money use.

## Design

- **Inputs (pre-kickoff only).**
  - Engines use the six Benchmark V2 lab models (`empirical_baseline`, `poisson`, `dixon_coles`, `dynamic_elo`, `gamma_poisson`, `hierarchical_eb`).
  - These models are built only from results that became available before each prediction cut-off: kick-off + 150 min, conservative and not verified.
  - The base predictions come from the read-only, sha256-pinned PL-16 V2 records (`62c27d6d0440321a…`).
- **Features that are not used.**
  - No goals, HT scores, corners or status of the predicted match.
  - No vendor (Futodds) probabilities or vendor averages, whose temporal status is unverified.
  - No bookmaker odds. The CSV odds carry **no pre-kickoff timestamp**, so they are **comparators only** (`odds_used_as_features=False`).
- **Chronological walk-forward OOS.**
  - Refits happen monthly. For month *m* with first cut-off *t0*, every fit and every model choice reads only outcomes with `result_available_at < t0`.
  - Warm-up: 2025-06-01..2025-08-31 (calibration/selection warm-up, not scored). Scored window: 2025-09-01..2026-11-26 (OOS, walk-forward, monthly refits).
- **Calibrators.** These are fitted per league when the league has at least 300 past rows; otherwise they are pooled across leagues on past rows.
  - Platt: one-vs-rest for 1X2.
  - Isotonic: weighted PAV.
  - Temperature.
  - Correct score: raw and temperature only.
- **Engines.**
  - `ENGINE_per_league`: per league, pick the (model, calibrator) with the lowest past OOS log-loss; the pooled choice applies when the league has fewer than 200 past rows.
  - `ENGINE_stack`: per-league log-linear pool of the six lab models, with non-negative weights and class biases fitted by L-BFGS-B. It is pooled across leagues when a league has fewer than 1000 past rows. The thresholds were fixed before scoring.
  - Base predictions exist only from 2025-06, so league histories are short. Most ENGINE_stack fits are therefore pooled; the per-league count is reported under each market. ENGINE_per_league calibrates per league far more often.
- **Same matched sample.** Within each market, every model and comparator is scored on the **identical rows**: every row where the engines, all 24 model×calibrator variants, Benchmark V2 Shin, the proportional de-vig and Futodds all have a probability.
  - Correct score has no market or vendor comparator, so only lab models are compared there.
- **Metrics.**
  - Log-loss, and Brier summed over classes.
  - ECE (10 uniform bins): positive class for binary markets, mean one-vs-rest for 1X2, top-label for correct score.
  - Δ log-loss uses a calendar-day block bootstrap 95% CI.
- **Leakage tests.** `tests/leakage/test_engine_leakage.py` covers:
  - outcome and forecast perturbation after *t*, which leaves every earlier prediction bit-identical;
  - an input whitelist enforced by AST;
  - comparators that cannot change any engine output;
  - availability strictly after cut-off;
  - a training script that feeds only lab models.

## Results, all leagues (same matched sample per market)

### 1x2_ft: matched n = 151529 (eligible scored rows 160735)

| Model | n | Log-loss | Brier | ECE |
|---|---:|---:|---:|---:|
| Benchmark V2 bookmaker_shin | 151529 | 0.9645 | 0.5731 | 0.0054 |
| de-vigged market (proportional) | 151529 | 0.9654 | 0.5737 | 0.0120 |
| Futodds vendor | 151529 | 0.9955 | 0.5945 | 0.0043 |
| **ENGINE_stack** (per-league log-linear pool) | 151529 | 1.0189 | 0.6110 | 0.0089 |
| dynamic_elo+platt | 151529 | 1.0262 | 0.6155 | 0.0077 |
| **ENGINE_per_league** (league calibration + selection) | 151529 | 1.0283 | 0.6157 | 0.0055 |
| dynamic_elo+temperature | 151529 | 1.0320 | 0.6193 | 0.0262 |
| dynamic_elo+raw | 151529 | 1.0323 | 0.6196 | 0.0270 |
| gamma_poisson+platt | 151529 | 1.0366 | 0.6233 | 0.0123 |
| dixon_coles+platt | 151529 | 1.0368 | 0.6234 | 0.0129 |
| poisson+platt | 151529 | 1.0368 | 0.6234 | 0.0130 |
| dixon_coles+temperature | 151529 | 1.0370 | 0.6235 | 0.0141 |
| poisson+temperature | 151529 | 1.0370 | 0.6236 | 0.0137 |
| gamma_poisson+temperature | 151529 | 1.0371 | 0.6238 | 0.0161 |
| dynamic_elo+isotonic | 151529 | 1.0372 | 0.6169 | 0.0118 |
| poisson+raw | 151529 | 1.0378 | 0.6242 | 0.0195 |
| dixon_coles+raw | 151529 | 1.0379 | 0.6242 | 0.0201 |
| gamma_poisson+raw | 151529 | 1.0385 | 0.6250 | 0.0207 |
| dixon_coles+isotonic | 151529 | 1.0405 | 0.6227 | 0.0051 |
| poisson+isotonic | 151529 | 1.0406 | 0.6227 | 0.0056 |
| gamma_poisson+isotonic | 151529 | 1.0410 | 0.6227 | 0.0058 |
| hierarchical_eb+platt | 151529 | 1.0466 | 0.6309 | 0.0139 |
| hierarchical_eb+temperature | 151529 | 1.0468 | 0.6307 | 0.0170 |
| hierarchical_eb+raw | 151529 | 1.0470 | 0.6308 | 0.0200 |
| hierarchical_eb+isotonic | 151529 | 1.0510 | 0.6292 | 0.0072 |
| empirical_baseline+raw | 151529 | 1.0606 | 0.6419 | 0.0076 |
| empirical_baseline+temperature | 151529 | 1.0607 | 0.6420 | 0.0085 |
| empirical_baseline+platt | 151529 | 1.0608 | 0.6419 | 0.0044 |
| empirical_baseline+isotonic | 151529 | 1.0722 | 0.6428 | 0.0058 |

Δ log-loss (engine − reference; negative = engine better), day-block bootstrap 95% CI:

- `ENGINE_stack_minus_bookmaker_shin`: +0.0543 [+0.0521, +0.0567] (444 days)
- `ENGINE_per_league_minus_bookmaker_shin`: +0.0637 [+0.0612, +0.0665] (444 days)
- `ENGINE_stack_minus_futodds_original`: +0.0234 [+0.0218, +0.0249] (444 days)
- `ENGINE_per_league_minus_futodds_original`: +0.0328 [+0.0309, +0.0345] (444 days)
- `ENGINE_stack_minus_market_proportional`: +0.0535 [+0.0513, +0.0558] (444 days)
- `ENGINE_per_league_minus_market_proportional`: +0.0629 [+0.0605, +0.0655] (444 days)
- `ENGINE_stack_minus_dixon_coles+raw`: -0.0190 [-0.0203, -0.0178] (444 days)
- `ENGINE_per_league_minus_dixon_coles+raw`: -0.0096 [-0.0111, -0.0080] (444 days)
- ENGINE_per_league most frequent choices: `dynamic_elo+platt` (120123), `dynamic_elo+raw` (4961), `dynamic_elo+isotonic` (4676).
- ENGINE_stack pooled weights, last month: empirical_baseline=0.5448, poisson=0.0, dixon_coles=0.0, dynamic_elo=1.3979, gamma_poisson=0.3997, hierarchical_eb=0.0. League-specific stack fits, total over all months: 5.

### over_under_2_5_ft: matched n = 140488 (eligible scored rows 160735)

| Model | n | Log-loss | Brier | ECE |
|---|---:|---:|---:|---:|
| Benchmark V2 bookmaker_shin | 140488 | 0.6563 | 0.4646 | 0.0047 |
| de-vigged market (proportional) | 140488 | 0.6565 | 0.4647 | 0.0076 |
| Futodds vendor | 140488 | 0.6607 | 0.4686 | 0.0084 |
| **ENGINE_stack** (per-league log-linear pool) | 140488 | 0.6661 | 0.4736 | 0.0021 |
| poisson+platt | 140488 | 0.6663 | 0.4737 | 0.0035 |
| dixon_coles+platt | 140488 | 0.6663 | 0.4737 | 0.0035 |
| dixon_coles+temperature | 140488 | 0.6664 | 0.4738 | 0.0133 |
| poisson+temperature | 140488 | 0.6664 | 0.4738 | 0.0133 |
| gamma_poisson+platt | 140488 | 0.6664 | 0.4738 | 0.0015 |
| poisson+raw | 140488 | 0.6668 | 0.4740 | 0.0159 |
| dixon_coles+raw | 140488 | 0.6668 | 0.4740 | 0.0159 |
| hierarchical_eb+temperature | 140488 | 0.6673 | 0.4745 | 0.0126 |
| hierarchical_eb+platt | 140488 | 0.6674 | 0.4746 | 0.0035 |
| hierarchical_eb+raw | 140488 | 0.6678 | 0.4748 | 0.0160 |
| gamma_poisson+temperature | 140488 | 0.6679 | 0.4752 | 0.0288 |
| gamma_poisson+raw | 140488 | 0.6682 | 0.4755 | 0.0319 |
| empirical_baseline+raw | 140488 | 0.6690 | 0.4764 | 0.0110 |
| empirical_baseline+temperature | 140488 | 0.6691 | 0.4764 | 0.0108 |
| gamma_poisson+isotonic | 140488 | 0.6698 | 0.4744 | 0.0053 |
| empirical_baseline+platt | 140488 | 0.6701 | 0.4773 | 0.0087 |
| poisson+isotonic | 140488 | 0.6702 | 0.4743 | 0.0049 |
| dixon_coles+isotonic | 140488 | 0.6702 | 0.4743 | 0.0049 |
| **ENGINE_per_league** (league calibration + selection) | 140488 | 0.6703 | 0.4745 | 0.0055 |
| hierarchical_eb+isotonic | 140488 | 0.6760 | 0.4757 | 0.0064 |
| empirical_baseline+isotonic | 140488 | 0.6847 | 0.4787 | 0.0111 |
| dynamic_elo+platt | 140488 | 0.6870 | 0.4939 | 0.0044 |
| dynamic_elo+temperature | 140488 | 0.6874 | 0.4943 | 0.0055 |
| dynamic_elo+raw | 140488 | 0.6891 | 0.4959 | 0.0135 |
| dynamic_elo+isotonic | 140488 | 0.6916 | 0.4945 | 0.0056 |

Δ log-loss (engine − reference; negative = engine better), day-block bootstrap 95% CI:

- `ENGINE_stack_minus_bookmaker_shin`: +0.0098 [+0.0090, +0.0106] (444 days)
- `ENGINE_per_league_minus_bookmaker_shin`: +0.0140 [+0.0123, +0.0158] (444 days)
- `ENGINE_stack_minus_futodds_original`: +0.0054 [+0.0046, +0.0062] (444 days)
- `ENGINE_per_league_minus_futodds_original`: +0.0096 [+0.0079, +0.0113] (444 days)
- `ENGINE_stack_minus_market_proportional`: +0.0097 [+0.0089, +0.0104] (444 days)
- `ENGINE_per_league_minus_market_proportional`: +0.0139 [+0.0122, +0.0157] (444 days)
- `ENGINE_stack_minus_dixon_coles+raw`: -0.0007 [-0.0010, -0.0004] (444 days)
- `ENGINE_per_league_minus_dixon_coles+raw`: +0.0035 [+0.0021, +0.0052] (444 days)
- ENGINE_per_league most frequent choices: `gamma_poisson+isotonic` (45049), `poisson+platt` (26607), `poisson+isotonic` (20251).
- ENGINE_stack pooled weights, last month: empirical_baseline=0.2726, poisson=0.2936, dixon_coles=0.2936, dynamic_elo=0.2192, gamma_poisson=0.0706, hierarchical_eb=0.0. League-specific stack fits, total over all months: 5.

### btts_ft: matched n = 110464 (eligible scored rows 160735)

| Model | n | Log-loss | Brier | ECE |
|---|---:|---:|---:|---:|
| de-vigged market (proportional) | 110464 | 0.6793 | 0.4864 | 0.0074 |
| Benchmark V2 bookmaker_shin | 110464 | 0.6799 | 0.4869 | 0.0126 |
| Futodds vendor | 110464 | 0.6815 | 0.4885 | 0.0074 |
| **ENGINE_stack** (per-league log-linear pool) | 110464 | 0.6833 | 0.4903 | 0.0062 |
| empirical_baseline+raw | 110464 | 0.6843 | 0.4913 | 0.0091 |
| empirical_baseline+temperature | 110464 | 0.6845 | 0.4914 | 0.0101 |
| dixon_coles+temperature | 110464 | 0.6846 | 0.4916 | 0.0062 |
| poisson+temperature | 110464 | 0.6847 | 0.4916 | 0.0064 |
| gamma_poisson+platt | 110464 | 0.6848 | 0.4917 | 0.0044 |
| dixon_coles+platt | 110464 | 0.6848 | 0.4917 | 0.0063 |
| poisson+platt | 110464 | 0.6848 | 0.4917 | 0.0063 |
| empirical_baseline+platt | 110464 | 0.6850 | 0.4918 | 0.0061 |
| hierarchical_eb+temperature | 110464 | 0.6851 | 0.4920 | 0.0073 |
| hierarchical_eb+platt | 110464 | 0.6855 | 0.4923 | 0.0065 |
| gamma_poisson+temperature | 110464 | 0.6862 | 0.4931 | 0.0267 |
| **ENGINE_per_league** (league calibration + selection) | 110464 | 0.6879 | 0.4919 | 0.0094 |
| gamma_poisson+raw | 110464 | 0.6881 | 0.4947 | 0.0325 |
| poisson+raw | 110464 | 0.6883 | 0.4947 | 0.0324 |
| dixon_coles+raw | 110464 | 0.6884 | 0.4948 | 0.0327 |
| hierarchical_eb+raw | 110464 | 0.6894 | 0.4957 | 0.0340 |
| dynamic_elo+platt | 110464 | 0.6902 | 0.4970 | 0.0040 |
| gamma_poisson+isotonic | 110464 | 0.6903 | 0.4927 | 0.0054 |
| dynamic_elo+temperature | 110464 | 0.6904 | 0.4973 | 0.0032 |
| dixon_coles+isotonic | 110464 | 0.6914 | 0.4927 | 0.0067 |
| poisson+isotonic | 110464 | 0.6917 | 0.4928 | 0.0071 |
| dynamic_elo+raw | 110464 | 0.6958 | 0.5025 | 0.0473 |
| empirical_baseline+isotonic | 110464 | 0.6973 | 0.4939 | 0.0114 |
| dynamic_elo+isotonic | 110464 | 0.6988 | 0.4988 | 0.0076 |
| hierarchical_eb+isotonic | 110464 | 0.6999 | 0.4944 | 0.0092 |

Δ log-loss (engine − reference; negative = engine better), day-block bootstrap 95% CI:

- `ENGINE_stack_minus_bookmaker_shin`: +0.0034 [+0.0027, +0.0042] (444 days)
- `ENGINE_per_league_minus_bookmaker_shin`: +0.0080 [+0.0066, +0.0094] (444 days)
- `ENGINE_stack_minus_futodds_original`: +0.0018 [+0.0012, +0.0025] (444 days)
- `ENGINE_per_league_minus_futodds_original`: +0.0063 [+0.0050, +0.0078] (444 days)
- `ENGINE_stack_minus_market_proportional`: +0.0040 [+0.0033, +0.0047] (444 days)
- `ENGINE_per_league_minus_market_proportional`: +0.0086 [+0.0072, +0.0099] (444 days)
- `ENGINE_stack_minus_dixon_coles+raw`: -0.0050 [-0.0058, -0.0043] (444 days)
- `ENGINE_per_league_minus_dixon_coles+raw`: -0.0005 [-0.0022, +0.0010] (444 days)
- ENGINE_per_league most frequent choices: `empirical_baseline+raw` (73784), `gamma_poisson+raw` (5410), `dynamic_elo+raw` (3462).
- ENGINE_stack pooled weights, last month: empirical_baseline=0.6867, poisson=0.1214, dixon_coles=0.1151, dynamic_elo=0.4045, gamma_poisson=0.0033, hierarchical_eb=0.0. League-specific stack fits, total over all months: 5.

### over_0_5_ht: matched n = 88974 (eligible scored rows 158713)

| Model | n | Log-loss | Brier | ECE |
|---|---:|---:|---:|---:|
| Benchmark V2 bookmaker_shin | 88974 | 0.5936 | 0.4052 | 0.0026 |
| de-vigged market (proportional) | 88974 | 0.5942 | 0.4057 | 0.0142 |
| **ENGINE_stack** (per-league log-linear pool) | 88974 | 0.5977 | 0.4085 | 0.0052 |
| poisson+platt | 88974 | 0.5983 | 0.4090 | 0.0039 |
| dixon_coles+platt | 88974 | 0.5983 | 0.4090 | 0.0039 |
| gamma_poisson+platt | 88974 | 0.5983 | 0.4090 | 0.0039 |
| hierarchical_eb+platt | 88974 | 0.5983 | 0.4090 | 0.0039 |
| poisson+raw | 88974 | 0.5986 | 0.4093 | 0.0117 |
| dixon_coles+raw | 88974 | 0.5986 | 0.4093 | 0.0117 |
| gamma_poisson+raw | 88974 | 0.5986 | 0.4093 | 0.0117 |
| hierarchical_eb+raw | 88974 | 0.5986 | 0.4093 | 0.0117 |
| poisson+temperature | 88974 | 0.5987 | 0.4093 | 0.0131 |
| dixon_coles+temperature | 88974 | 0.5987 | 0.4093 | 0.0131 |
| gamma_poisson+temperature | 88974 | 0.5987 | 0.4093 | 0.0131 |
| hierarchical_eb+temperature | 88974 | 0.5987 | 0.4093 | 0.0131 |
| empirical_baseline+raw | 88974 | 0.5990 | 0.4095 | 0.0047 |
| empirical_baseline+temperature | 88974 | 0.5994 | 0.4099 | 0.0109 |
| empirical_baseline+platt | 88974 | 0.5997 | 0.4102 | 0.0081 |
| **ENGINE_per_league** (league calibration + selection) | 88974 | 0.6004 | 0.4092 | 0.0035 |
| poisson+isotonic | 88974 | 0.6023 | 0.4096 | 0.0052 |
| dixon_coles+isotonic | 88974 | 0.6023 | 0.4096 | 0.0052 |
| gamma_poisson+isotonic | 88974 | 0.6023 | 0.4096 | 0.0052 |
| hierarchical_eb+isotonic | 88974 | 0.6023 | 0.4096 | 0.0052 |
| dynamic_elo+temperature | 88974 | 0.6042 | 0.4138 | 0.0105 |
| dynamic_elo+platt | 88974 | 0.6055 | 0.4149 | 0.0143 |
| empirical_baseline+isotonic | 88974 | 0.6060 | 0.4107 | 0.0096 |
| dynamic_elo+isotonic | 88974 | 0.6064 | 0.4147 | 0.0137 |
| dynamic_elo+raw | 88974 | 0.6072 | 0.4163 | 0.0258 |
| Futodds vendor | 88974 | 0.6176 | 0.4226 | 0.0840 |

Δ log-loss (engine − reference; negative = engine better), day-block bootstrap 95% CI:

- `ENGINE_stack_minus_bookmaker_shin`: +0.0041 [+0.0035, +0.0048] (392 days)
- `ENGINE_per_league_minus_bookmaker_shin`: +0.0068 [+0.0054, +0.0084] (392 days)
- `ENGINE_stack_minus_futodds_original`: -0.0199 [-0.0217, -0.0182] (392 days)
- `ENGINE_per_league_minus_futodds_original`: -0.0172 [-0.0195, -0.0151] (392 days)
- `ENGINE_stack_minus_market_proportional`: +0.0035 [+0.0028, +0.0042] (392 days)
- `ENGINE_per_league_minus_market_proportional`: +0.0062 [+0.0047, +0.0077] (392 days)
- `ENGINE_stack_minus_dixon_coles+raw`: -0.0009 [-0.0013, -0.0005] (392 days)
- `ENGINE_per_league_minus_dixon_coles+raw`: +0.0018 [+0.0006, +0.0031] (392 days)
- ENGINE_per_league most frequent choices: `poisson+isotonic` (44432), `poisson+platt` (16548), `poisson+raw` (6213).
- ENGINE_stack pooled weights, last month: empirical_baseline=0.4169, poisson=0.1195, dixon_coles=0.1195, dynamic_elo=0.1513, gamma_poisson=0.1195, hierarchical_eb=0.1195. League-specific stack fits, total over all months: 5.

### correct_score_ft: matched n = 160735 (eligible scored rows 160735)

| Model | n | Log-loss | Brier | ECE |
|---|---:|---:|---:|---:|
| **ENGINE_stack** (per-league log-linear pool) | 160735 | 2.9170 | 0.9333 | 0.0078 |
| **ENGINE_per_league** (league calibration + selection) | 160735 | 2.9382 | 0.9354 | 0.0024 |
| gamma_poisson+raw | 160735 | 2.9402 | 0.9357 | 0.0024 |
| gamma_poisson+temperature | 160735 | 2.9405 | 0.9357 | 0.0027 |
| dixon_coles+temperature | 160735 | 2.9460 | 0.9358 | 0.0045 |
| poisson+temperature | 160735 | 2.9460 | 0.9358 | 0.0047 |
| dixon_coles+raw | 160735 | 2.9470 | 0.9359 | 0.0047 |
| poisson+raw | 160735 | 2.9470 | 0.9359 | 0.0043 |
| hierarchical_eb+temperature | 160735 | 2.9598 | 0.9369 | 0.0043 |
| hierarchical_eb+raw | 160735 | 2.9614 | 0.9371 | 0.0054 |
| empirical_baseline+temperature | 160735 | 2.9852 | 0.9391 | 0.0028 |
| empirical_baseline+raw | 160735 | 2.9875 | 0.9392 | 0.0092 |
| dynamic_elo+temperature | 160735 | 2.9898 | 0.9403 | 0.0019 |
| dynamic_elo+raw | 160735 | 2.9935 | 0.9405 | 0.0062 |

Δ log-loss (engine − reference; negative = engine better), day-block bootstrap 95% CI:

- `ENGINE_stack_minus_dixon_coles+raw`: -0.0299 [-0.0315, -0.0284] (444 days)
- `ENGINE_per_league_minus_dixon_coles+raw`: -0.0087 [-0.0099, -0.0076] (444 days)
- ENGINE_per_league most frequent choices: `gamma_poisson+raw` (127393), `dixon_coles+raw` (8350), `poisson+raw` (7690).
- ENGINE_stack pooled weights, last month: empirical_baseline=0.0027, poisson=0.3472, dixon_coles=0.3392, dynamic_elo=0.5643, gamma_poisson=0.0767, hierarchical_eb=0.0. League-specific stack fits, total over all months: 5.

## Top-5 leagues (same matched sample within each league × market)

### 1x2_ft

| League | n | ENGINE_stack | ENGINE_per_league | dixon_coles+raw | dynamic_elo+raw | bookmaker_shin | market_proportional | futodds_original |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| England / Premier League | 413 | 1.0654 | 1.0640 | 1.0657 | 1.0610 | 1.0230 | 1.0226 | 1.0342 |
| Spain / La Liga | 422 | 1.0230 | 1.0273 | 1.0343 | 1.0279 | 0.9643 | 0.9654 | 0.9889 |
| Italy / Serie A | 422 | 1.0092 | 1.0159 | 1.0399 | 1.0250 | 0.9533 | 0.9542 | 0.9954 |
| Germany / Bundesliga | 345 | 1.0077 | 0.9964 | 1.0392 | 1.0099 | 0.9729 | 0.9729 | 0.9929 |
| France / Ligue 1 | 320 | 1.0418 | 1.0422 | 1.0511 | 1.0391 | 0.9927 | 0.9926 | 1.0163 |

### over_under_2_5_ft

| League | n | ENGINE_stack | ENGINE_per_league | dixon_coles+raw | dynamic_elo+raw | bookmaker_shin | market_proportional | futodds_original |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| England / Premier League | 413 | 0.6895 | 0.6978 | 0.6878 | 0.6928 | 0.6877 | 0.6874 | 0.6904 |
| Spain / La Liga | 422 | 0.6889 | 0.6805 | 0.6864 | 0.6964 | 0.6654 | 0.6653 | 0.6814 |
| Italy / Serie A | 422 | 0.6953 | 0.8048 | 0.7001 | 0.6989 | 0.7005 | 0.6999 | 0.7026 |
| Germany / Bundesliga | 345 | 0.6516 | 0.6599 | 0.6507 | 0.6658 | 0.6365 | 0.6363 | 0.6594 |
| France / Ligue 1 | 320 | 0.6920 | 0.6934 | 0.6907 | 0.6904 | 0.6606 | 0.6606 | 0.6837 |

### btts_ft

| League | n | ENGINE_stack | ENGINE_per_league | dixon_coles+raw | dynamic_elo+raw | bookmaker_shin | market_proportional | futodds_original |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| England / Premier League | 413 | 0.6893 | 0.7326 | 0.6847 | 0.6869 | 0.6825 | 0.6826 | 0.6835 |
| Spain / La Liga | 422 | 0.6877 | 0.6899 | 0.6865 | 0.6848 | 0.6750 | 0.6755 | 0.6865 |
| Italy / Serie A | 422 | 0.6923 | 0.7103 | 0.6913 | 0.7118 | 0.6914 | 0.6912 | 0.6919 |
| Germany / Bundesliga | 345 | 0.6716 | 0.6702 | 0.6678 | 0.6732 | 0.6717 | 0.6715 | 0.6795 |
| France / Ligue 1 | 320 | 0.6922 | 0.6945 | 0.6960 | 0.6925 | 0.6770 | 0.6772 | 0.6876 |

### over_0_5_ht

| League | n | ENGINE_stack | ENGINE_per_league | dixon_coles+raw | dynamic_elo+raw | bookmaker_shin | market_proportional | futodds_original |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| England / Premier League | 371 | 0.6200 | 0.6230 | 0.6162 | 0.6237 | 0.6222 | 0.6203 | 0.6590 |
| Spain / La Liga | 377 | 0.6331 | 0.6330 | 0.6312 | 0.6434 | 0.6251 | 0.6236 | 0.6576 |
| Italy / Serie A | 385 | 0.6358 | 0.6317 | 0.6354 | 0.6485 | 0.6332 | 0.6322 | 0.6720 |
| Germany / Bundesliga | 305 | 0.5518 | 0.5591 | 0.5483 | 0.5558 | 0.5438 | 0.5449 | 0.5711 |
| France / Ligue 1 | below reporting threshold (<300 matched rows) | | | | | | |

### correct_score_ft

| League | n | ENGINE_stack | ENGINE_per_league | dixon_coles+raw | dynamic_elo+raw | bookmaker_shin | market_proportional | futodds_original |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| England / Premier League | 413 | 2.8937 | 2.9014 | 2.8800 | 2.8814 | n/a | n/a | n/a |
| Spain / La Liga | 422 | 2.8133 | 2.8353 | 2.8186 | 2.8252 | n/a | n/a | n/a |
| Italy / Serie A | 422 | 2.8313 | 2.8633 | 2.8568 | 2.8819 | n/a | n/a | n/a |
| Germany / Bundesliga | 345 | 3.0166 | 3.0503 | 3.0379 | 3.0441 | n/a | n/a | n/a |
| France / Ligue 1 | 320 | 2.9499 | 2.9583 | 2.9671 | 2.9555 | n/a | n/a | n/a |

Values are log-loss. Brier and ECE for every league × market × model are in `prematch_engine_league_market_model.csv`.

## League scoreboard (leagues reported separately, ≥300 matched rows)

| Market | Leagues | ENGINE_stack < Futodds | ENGINE_stack < Shin | ENGINE_stack < de-vig | ENGINE_stack < best raw V2 lab model |
|---|---:|---:|---:|---:|---:|
| 1x2_ft | 128 | 14 | 2 | 2 | 65 |
| over_under_2_5_ft | 111 | 39 | 19 | 18 | 31 |
| btts_ft | 99 | 39 | 25 | 23 | 13 |
| over_0_5_ht | 59 | 52 | 9 | 16 | 17 |
| correct_score_ft | 143 | n/a | n/a | n/a | 84 |

## Data gaps and sample sizes

- **1x2_ft**: 160735 scored rows, 151529 matched. Rows missing each comparator (counts overlap): {'bookmaker_shin': 316, 'futodds_original': 8948, 'market_proportional': 316}.
- **over_under_2_5_ft**: 160735 scored rows, 140488 matched. Rows missing each comparator (counts overlap): {'bookmaker_shin': 11967, 'futodds_original': 8948, 'market_proportional': 11967}.
- **btts_ft**: 160735 scored rows, 110464 matched. Rows missing each comparator (counts overlap): {'bookmaker_shin': 45735, 'futodds_original': 8948, 'market_proportional': 45735}.
- **over_0_5_ht**: 158713 scored rows, 88974 matched. Rows missing each comparator (counts overlap): {'bookmaker_shin': 54289, 'futodds_original': 26484, 'market_proportional': 54289}.
- **correct_score_ft**: 160735 scored rows, 160735 matched. Rows missing each comparator (counts overlap): none.
- **Corners.** The CSVs hold corner counts, but no corner odds, no vendor corner probabilities and no V2 lab corner model, so corners are not evaluated.
- **Cards and Asian handicap.** Not present in the CSVs; not evaluated.
- **Odds timestamps.** No pre-kickoff timestamp exists, so odds are excluded from features (owner rule t462u) and used only as comparators. Shin and the proportional de-vig may embed closing-line information that the engines never see.
- **Futodds.** TEMPORAL_STATUS_UNVERIFIED_CAVEAT.
- **Result availability.** Estimated as kick-off + 150 min (conservative, not verified).

## Reading (generated from the CIs above; preliminary, historical CSV data only)

- **1x2_ft**: ENGINE_stack is worse than `bookmaker_shin` (+0.0543); worse than `futodds_original` (+0.0234); worse than `market_proportional` (+0.0535); better than `dixon_coles+raw` (-0.0190).
- **over_under_2_5_ft**: ENGINE_stack is worse than `bookmaker_shin` (+0.0098); worse than `futodds_original` (+0.0054); worse than `market_proportional` (+0.0097); better than `dixon_coles+raw` (-0.0007).
- **btts_ft**: ENGINE_stack is worse than `bookmaker_shin` (+0.0034); worse than `futodds_original` (+0.0018); worse than `market_proportional` (+0.0040); better than `dixon_coles+raw` (-0.0050).
- **over_0_5_ht**: ENGINE_stack is worse than `bookmaker_shin` (+0.0041); better than `futodds_original` (-0.0199); worse than `market_proportional` (+0.0035); better than `dixon_coles+raw` (-0.0009).
- **correct_score_ft**: ENGINE_stack is better than `dixon_coles+raw` (-0.0299).
- The engines use history-only pre-kickoff information. Any remaining gap to the market reflects information the CSVs cannot certify as pre-kickoff, such as timestamped odds or line-ups. That is a data question, not a formula question.

Reproduce: `python scripts/train_prematch_engines.py && python scripts/render_prematch_engine_report.py` (runtime ≈ 350s after the cache is built).
