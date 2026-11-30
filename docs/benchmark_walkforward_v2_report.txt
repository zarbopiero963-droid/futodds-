# FUTODDS Benchmark Walk-Forward V2

Generated: **2026-11-30 18:02:40 CET (Europe/Rome, UTC+1)**.
Reporting timezone: **Europe/Rome (CET, UTC+1)**. Kickoff and availability timestamps are stored in UTC.

**Status: AWAITING INDEPENDENT SCIENTIFIC REVIEW.** This artifact does not certify the laboratory as scientifically validated and does **not** declare superiority over Futodds.

Benchmark V1 (`benchmark_walkforward_v1.*`) is retained as a historical **SUPERSEDED** artifact and was not deleted.

## Availability assumptions (not verified publication times)

CSV_MASTER / DW used for Benchmark V2 do not contain a verified result-publication timestamp. All availability instants are conservative estimates unless a verified_result_available_at_utc value is supplied. Estimated timestamps are not certified as real publication times. A match kicking off at 15:00 UTC is not available, under the default +150m policy, until 17:30 UTC, and therefore cannot inform a 15:30 UTC prediction.

- Default regular-FT lag: **150 minutes** after kickoff, tagged `AVAILABILITY_ESTIMATED_CONSERVATIVE`.
- Sensitivity lags: [120, 150, 180, 240] plus `00:00 UTC of the calendar day after (kickoff_utc + 150 minutes), and never earlier than kickoff_utc + 150 minutes`.
- Verified publication timestamps are **not** present in CSV_MASTER / DW; estimated instants are not claimed as verified.
- Enforced example: a match kicking off at 15:00 UTC cannot contribute its FT result to a 15:30 UTC prediction under the default +150m policy (available at 17:30 UTC).

## Certified sample (GATE 4)

- Original rows retained: **272119** (rows deleted: 0).
- Rows excluded as unresolved/conflicting: **280**.
- Additional rows excluded via PL-9 anomaly union: **262**.
- Certified history/eval rows: **257897**.
- Groups by class: `{'COMPLEMENTARY_RECORD': 114, 'CONFLICTING_COLLISION': 4, 'IDENTICAL_DUPLICATE': 479, 'MULTI_LEG_OR_DIFFERENT_MATCH': 103, 'SINGLETON': 270643, 'UNRESOLVED': 5}`.
- Excluded groups by class: `{'CONFLICTING_COLLISION': 4, 'UNRESOLVED': 5}`.

## Windows

- Burn-in: {'start': '2024-11-11', 'end': '2025-05-31'}.
- Out-of-sample (full, comparable to V1): {'start': '2025-06-01', 'end': '2026-11-26', 'n_eval_matches_any_market': 182981}.
- Pre-holdout OOS (not used to re-select models for the holdout): {'start': '2025-06-01', 'end': '2026-08-31', 'n': 150582}.
- Independent holdout (frozen V1-selected models): {'start': '2026-09-01', 'end': '2026-11-26', 'n': 32399}.

## Full OOS (V2, common support)

Log-loss (lower is better). Block-bootstrap 95% CIs account for same-day dependence. Futodds probabilities remain `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`.

### 1x2_ft (common support n=172338)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 172338 | 1.0600 | [1.0585, 1.0613] | 0.6416 | 0.0109 | 1.0595 | 0.0055 |
| poisson | 172338 | 1.0385 | [1.0371, 1.0402] | 0.6246 | 0.0198 | 1.0389 | 0.0047 |
| dixon_coles | 172338 | 1.0385 | [1.0372, 1.0402] | 0.6246 | 0.0200 | 1.0390 | 0.0046 |
| dynamic_elo | 172338 | 1.0329 | [1.0312, 1.0349] | 0.6201 | 0.0269 | 1.0331 | 0.0062 |
| gamma_poisson | 172338 | 1.0389 | [1.0375, 1.0406] | 0.6252 | 0.0229 | 1.0391 | 0.0044 |
| hierarchical_eb | 172338 | 1.0477 | [1.0463, 1.0494] | 0.6313 | 0.0196 | 1.0483 | 0.0049 |
| bookmaker_shin | 172338 | 1.0231 | [1.0190, 1.0268] | 0.5999 | 0.0825 | 1.0219 | 0.0134 |
| futodds_original | 172338 | 0.9951 | [0.9928, 0.9972] | 0.5942 | 0.0051 | 0.9936 | 0.0092 |

### over_under_2_5_ft (common support n=160469)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 160469 | 0.6679 | [0.6668, 0.6691] | 0.4754 | 0.0122 | 0.6668 | 0.0089 |
| poisson | 160469 | 0.6658 | [0.6645, 0.6671] | 0.4730 | 0.0160 | 0.6647 | 0.0096 |
| dixon_coles | 160469 | 0.6658 | [0.6645, 0.6671] | 0.4730 | 0.0160 | 0.6647 | 0.0096 |
| dynamic_elo | 160469 | 0.6883 | [0.6873, 0.6894] | 0.4952 | 0.0160 | 0.6880 | 0.0059 |
| gamma_poisson | 160469 | 0.6672 | [0.6660, 0.6684] | 0.4745 | 0.0327 | 0.6660 | 0.0093 |
| hierarchical_eb | 160469 | 0.6668 | [0.6655, 0.6681] | 0.4738 | 0.0164 | 0.6657 | 0.0096 |
| bookmaker_shin | 160469 | 0.6775 | [0.6753, 0.6796] | 0.4782 | 0.0742 | 0.6767 | 0.0108 |
| futodds_original | 160469 | 0.6593 | [0.6580, 0.6608] | 0.4673 | 0.0082 | 0.6579 | 0.0109 |

### btts_ft (common support n=125299)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 125299 | 0.6843 | [0.6834, 0.6852] | 0.4912 | 0.0087 | 0.6841 | 0.0035 |
| poisson | 125299 | 0.6885 | [0.6872, 0.6898] | 0.4948 | 0.0319 | 0.6888 | 0.0052 |
| dixon_coles | 125299 | 0.6885 | [0.6872, 0.6898] | 0.4949 | 0.0317 | 0.6889 | 0.0053 |
| dynamic_elo | 125299 | 0.6966 | [0.6954, 0.6978] | 0.5033 | 0.0510 | 0.6972 | 0.0050 |
| gamma_poisson | 125299 | 0.6882 | [0.6874, 0.6893] | 0.4949 | 0.0342 | 0.6882 | 0.0035 |
| hierarchical_eb | 125299 | 0.6896 | [0.6883, 0.6909] | 0.4958 | 0.0336 | 0.6899 | 0.0052 |
| bookmaker_shin | 125299 | 0.6976 | [0.6957, 0.6995] | 0.5005 | 0.0704 | 0.6975 | 0.0073 |
| futodds_original | 125299 | 0.6812 | [0.6802, 0.6822] | 0.4881 | 0.0082 | 0.6807 | 0.0053 |

### over_0_5_ht (common support n=88974)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 88974 | 0.5990 | [0.5951, 0.6027] | 0.4095 | 0.0054 | 0.5983 | 0.0147 |
| poisson | 88974 | 0.5986 | [0.5946, 0.6023] | 0.4093 | 0.0119 | 0.5981 | 0.0148 |
| dixon_coles | 88974 | 0.5986 | [0.5946, 0.6023] | 0.4093 | 0.0119 | 0.5981 | 0.0148 |
| dynamic_elo | 88974 | 0.6069 | [0.6029, 0.6111] | 0.4161 | 0.0252 | 0.6065 | 0.0139 |
| gamma_poisson | 88974 | 0.5986 | [0.5946, 0.6023] | 0.4093 | 0.0119 | 0.5981 | 0.0148 |
| hierarchical_eb | 88974 | 0.5986 | [0.5946, 0.6023] | 0.4093 | 0.0119 | 0.5981 | 0.0148 |
| bookmaker_shin | 88974 | 0.6437 | [0.6384, 0.6494] | 0.4335 | 0.1171 | 0.6435 | 0.0163 |
| futodds_original | 88974 | 0.6176 | [0.6128, 0.6230] | 0.4226 | 0.0840 | 0.6170 | 0.0204 |

Monthly Over 0.5 HT log-loss (shared scoring module; binary `p` is expanded to `[p, 1-p]` **before** clipping):

- `empirical_baseline`: monthly mean=0.5847, std=0.0168, months=18
- `poisson`: monthly mean=0.5851, std=0.0169, months=18
- `dixon_coles`: monthly mean=0.5851, std=0.0169, months=18
- `dynamic_elo`: monthly mean=0.5926, std=0.0172, months=18
- `gamma_poisson`: monthly mean=0.5851, std=0.0169, months=18
- `hierarchical_eb`: monthly mean=0.5851, std=0.0169, months=18
- `bookmaker_shin`: monthly mean=0.6400, std=0.0162, months=18
- `futodds_original`: monthly mean=0.6053, std=0.0237, months=14

### correct_score_ft (common support n=182981)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 182981 | 2.9931 | [2.9860, 2.9989] | 0.9396 | 0.0018 | 2.9952 | 0.0409 |
| poisson | 182981 | 2.9537 | [2.9461, 2.9601] | 0.9363 | 0.0040 | 2.9571 | 0.0468 |
| dixon_coles | 182981 | 2.9537 | [2.9461, 2.9600] | 0.9363 | 0.0040 | 2.9571 | 0.0468 |
| dynamic_elo | 182981 | 2.9987 | [2.9919, 3.0046] | 0.9409 | 0.0057 | 3.0027 | 0.0489 |
| gamma_poisson | 182981 | 2.9458 | [2.9386, 2.9521] | 0.9360 | 0.0036 | 2.9481 | 0.0422 |
| hierarchical_eb | 182981 | 2.9685 | [2.9613, 2.9747] | 0.9374 | 0.0042 | 2.9723 | 0.0466 |

## Pre-holdout OOS

Log-loss (lower is better). Block-bootstrap 95% CIs account for same-day dependence. Futodds probabilities remain `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`.

### 1x2_ft (common support n=141195)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 141195 | 1.0603 | [1.0586, 1.0618] | 0.6419 | 0.0102 | 1.0597 | 0.0058 |
| poisson | 141195 | 1.0389 | [1.0370, 1.0403] | 0.6247 | 0.0200 | 1.0394 | 0.0048 |
| dixon_coles | 141195 | 1.0390 | [1.0371, 1.0404] | 0.6248 | 0.0203 | 1.0395 | 0.0047 |
| dynamic_elo | 141195 | 1.0338 | [1.0318, 1.0358] | 0.6207 | 0.0288 | 1.0340 | 0.0059 |
| gamma_poisson | 141195 | 1.0392 | [1.0375, 1.0406] | 0.6253 | 0.0230 | 1.0395 | 0.0045 |
| hierarchical_eb | 141195 | 1.0485 | [1.0466, 1.0499] | 0.6317 | 0.0197 | 1.0492 | 0.0049 |
| bookmaker_shin | 141195 | 1.0244 | [1.0199, 1.0286] | 0.6008 | 0.0831 | 1.0230 | 0.0140 |
| futodds_original | 141195 | 0.9951 | [0.9925, 0.9975] | 0.5943 | 0.0047 | 0.9936 | 0.0093 |

### over_under_2_5_ft (common support n=130808)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 130808 | 0.6676 | [0.6661, 0.6689] | 0.4750 | 0.0089 | 0.6662 | 0.0097 |
| poisson | 130808 | 0.6657 | [0.6640, 0.6672] | 0.4728 | 0.0145 | 0.6643 | 0.0105 |
| dixon_coles | 130808 | 0.6657 | [0.6640, 0.6672] | 0.4728 | 0.0145 | 0.6643 | 0.0105 |
| dynamic_elo | 130808 | 0.6891 | [0.6879, 0.6901] | 0.4959 | 0.0149 | 0.6885 | 0.0062 |
| gamma_poisson | 130808 | 0.6666 | [0.6651, 0.6678] | 0.4738 | 0.0284 | 0.6652 | 0.0100 |
| hierarchical_eb | 130808 | 0.6667 | [0.6650, 0.6681] | 0.4736 | 0.0150 | 0.6653 | 0.0105 |
| bookmaker_shin | 130808 | 0.6775 | [0.6747, 0.6804] | 0.4782 | 0.0744 | 0.6765 | 0.0119 |
| futodds_original | 130808 | 0.6591 | [0.6574, 0.6605] | 0.4670 | 0.0072 | 0.6573 | 0.0119 |

### btts_ft (common support n=99470)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 99470 | 0.6842 | [0.6832, 0.6850] | 0.4911 | 0.0047 | 0.6839 | 0.0037 |
| poisson | 99470 | 0.6889 | [0.6873, 0.6905] | 0.4952 | 0.0331 | 0.6892 | 0.0056 |
| dixon_coles | 99470 | 0.6890 | [0.6874, 0.6907] | 0.4953 | 0.0335 | 0.6893 | 0.0057 |
| dynamic_elo | 99470 | 0.6972 | [0.6960, 0.6985] | 0.5039 | 0.0511 | 0.6978 | 0.0050 |
| gamma_poisson | 99470 | 0.6880 | [0.6867, 0.6891] | 0.4945 | 0.0305 | 0.6880 | 0.0038 |
| hierarchical_eb | 99470 | 0.6901 | [0.6886, 0.6917] | 0.4962 | 0.0353 | 0.6904 | 0.0056 |
| bookmaker_shin | 99470 | 0.6965 | [0.6943, 0.6989] | 0.4999 | 0.0681 | 0.6966 | 0.0072 |
| futodds_original | 99470 | 0.6812 | [0.6800, 0.6825] | 0.4882 | 0.0070 | 0.6806 | 0.0058 |

### over_0_5_ht (common support n=67763)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 67763 | 0.6017 | [0.5981, 0.6058] | 0.4121 | 0.0038 | 0.6004 | 0.0151 |
| poisson | 67763 | 0.6014 | [0.5976, 0.6054] | 0.4119 | 0.0116 | 0.6003 | 0.0152 |
| dixon_coles | 67763 | 0.6014 | [0.5976, 0.6054] | 0.4119 | 0.0116 | 0.6003 | 0.0152 |
| dynamic_elo | 67763 | 0.6096 | [0.6057, 0.6140] | 0.4186 | 0.0237 | 0.6085 | 0.0137 |
| gamma_poisson | 67763 | 0.6014 | [0.5976, 0.6054] | 0.4119 | 0.0116 | 0.6003 | 0.0152 |
| hierarchical_eb | 67763 | 0.6014 | [0.5976, 0.6054] | 0.4119 | 0.0116 | 0.6003 | 0.0152 |
| bookmaker_shin | 67763 | 0.6435 | [0.6379, 0.6501] | 0.4348 | 0.1142 | 0.6430 | 0.0153 |
| futodds_original | 67763 | 0.6232 | [0.6174, 0.6292] | 0.4273 | 0.0919 | 0.6216 | 0.0203 |

Monthly Over 0.5 HT log-loss (shared scoring module; binary `p` is expanded to `[p, 1-p]` **before** clipping):

- `empirical_baseline`: monthly mean=0.5854, std=0.0181, months=15
- `poisson`: monthly mean=0.5859, std=0.0180, months=15
- `dixon_coles`: monthly mean=0.5859, std=0.0180, months=15
- `dynamic_elo`: monthly mean=0.5936, std=0.0183, months=15
- `gamma_poisson`: monthly mean=0.5859, std=0.0180, months=15
- `hierarchical_eb`: monthly mean=0.5859, std=0.0180, months=15
- `bookmaker_shin`: monthly mean=0.6388, std=0.0148, months=15
- `futodds_original`: monthly mean=0.6102, std=0.0246, months=11

### correct_score_ft (common support n=150582)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 150582 | 2.9900 | [2.9839, 2.9978] | 0.9393 | 0.0017 | 2.9928 | 0.0443 |
| poisson | 150582 | 2.9484 | [2.9413, 2.9578] | 0.9358 | 0.0040 | 2.9530 | 0.0502 |
| dixon_coles | 150582 | 2.9484 | [2.9413, 2.9577] | 0.9358 | 0.0039 | 2.9530 | 0.0502 |
| dynamic_elo | 150582 | 2.9960 | [2.9880, 3.0058] | 0.9407 | 0.0057 | 3.0012 | 0.0535 |
| gamma_poisson | 150582 | 2.9401 | [2.9336, 2.9489] | 0.9354 | 0.0033 | 2.9434 | 0.0445 |
| hierarchical_eb | 150582 | 2.9638 | [2.9567, 2.9728] | 0.9370 | 0.0042 | 2.9687 | 0.0503 |

## Independent holdout

Log-loss (lower is better). Block-bootstrap 95% CIs account for same-day dependence. Futodds probabilities remain `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`.

### 1x2_ft (common support n=31143)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 31143 | 1.0584 | [1.0551, 1.0616] | 0.6401 | 0.0145 | 1.0586 | 0.0043 |
| poisson | 31143 | 1.0366 | [1.0330, 1.0397] | 0.6237 | 0.0205 | 1.0362 | 0.0040 |
| dixon_coles | 31143 | 1.0366 | [1.0330, 1.0397] | 0.6237 | 0.0205 | 1.0362 | 0.0040 |
| dynamic_elo | 31143 | 1.0290 | [1.0243, 1.0332] | 0.6175 | 0.0194 | 1.0284 | 0.0068 |
| gamma_poisson | 31143 | 1.0375 | [1.0340, 1.0406] | 0.6246 | 0.0227 | 1.0372 | 0.0037 |
| hierarchical_eb | 31143 | 1.0443 | [1.0410, 1.0473] | 0.6293 | 0.0206 | 1.0442 | 0.0021 |
| bookmaker_shin | 31143 | 1.0173 | [1.0068, 1.0259] | 0.5959 | 0.0801 | 1.0166 | 0.0101 |
| futodds_original | 31143 | 0.9947 | [0.9889, 1.0001] | 0.5939 | 0.0089 | 0.9937 | 0.0107 |

### over_under_2_5_ft (common support n=29661)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 29661 | 0.6696 | [0.6671, 0.6722] | 0.4769 | 0.0282 | 0.6698 | 0.0030 |
| poisson | 29661 | 0.6667 | [0.6639, 0.6698] | 0.4741 | 0.0278 | 0.6668 | 0.0024 |
| dixon_coles | 29661 | 0.6667 | [0.6639, 0.6698] | 0.4741 | 0.0278 | 0.6668 | 0.0024 |
| dynamic_elo | 29661 | 0.6849 | [0.6822, 0.6881] | 0.4918 | 0.0208 | 0.6851 | 0.0031 |
| gamma_poisson | 29661 | 0.6702 | [0.6676, 0.6725] | 0.4775 | 0.0514 | 0.6703 | 0.0022 |
| hierarchical_eb | 29661 | 0.6675 | [0.6646, 0.6707] | 0.4748 | 0.0269 | 0.6677 | 0.0026 |
| bookmaker_shin | 29661 | 0.6774 | [0.6716, 0.6839] | 0.4786 | 0.0738 | 0.6774 | 0.0015 |
| futodds_original | 29661 | 0.6606 | [0.6571, 0.6641] | 0.4686 | 0.0135 | 0.6607 | 0.0023 |

### btts_ft (common support n=25829)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 25829 | 0.6850 | [0.6834, 0.6866] | 0.4919 | 0.0251 | 0.6851 | 0.0019 |
| poisson | 25829 | 0.6866 | [0.6838, 0.6895] | 0.4932 | 0.0323 | 0.6867 | 0.0022 |
| dixon_coles | 25829 | 0.6866 | [0.6838, 0.6895] | 0.4932 | 0.0323 | 0.6867 | 0.0022 |
| dynamic_elo | 25829 | 0.6942 | [0.6906, 0.6975] | 0.5009 | 0.0507 | 0.6944 | 0.0049 |
| gamma_poisson | 25829 | 0.6892 | [0.6875, 0.6911] | 0.4960 | 0.0482 | 0.6892 | 0.0007 |
| hierarchical_eb | 25829 | 0.6874 | [0.6845, 0.6904] | 0.4939 | 0.0355 | 0.6876 | 0.0024 |
| bookmaker_shin | 25829 | 0.7016 | [0.6964, 0.7069] | 0.5031 | 0.0792 | 0.7021 | 0.0071 |
| futodds_original | 25829 | 0.6809 | [0.6784, 0.6831] | 0.4878 | 0.0128 | 0.6811 | 0.0028 |

### over_0_5_ht (common support n=21211)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 21211 | 0.5902 | [0.5834, 0.5976] | 0.4013 | 0.0133 | 0.5907 | 0.0123 |
| poisson | 21211 | 0.5895 | [0.5823, 0.5970] | 0.4008 | 0.0152 | 0.5900 | 0.0120 |
| dixon_coles | 21211 | 0.5895 | [0.5823, 0.5970] | 0.4008 | 0.0152 | 0.5900 | 0.0120 |
| dynamic_elo | 21211 | 0.5982 | [0.5905, 0.6068] | 0.4078 | 0.0300 | 0.5989 | 0.0146 |
| gamma_poisson | 21211 | 0.5895 | [0.5823, 0.5970] | 0.4008 | 0.0152 | 0.5900 | 0.0120 |
| hierarchical_eb | 21211 | 0.5895 | [0.5823, 0.5970] | 0.4008 | 0.0152 | 0.5900 | 0.0120 |
| bookmaker_shin | 21211 | 0.6443 | [0.6329, 0.6567] | 0.4293 | 0.1262 | 0.6456 | 0.0235 |
| futodds_original | 21211 | 0.5999 | [0.5919, 0.6090] | 0.4079 | 0.0589 | 0.5998 | 0.0088 |

Monthly Over 0.5 HT log-loss (shared scoring module; binary `p` is expanded to `[p, 1-p]` **before** clipping):

- `empirical_baseline`: monthly mean=0.5814, std=0.0101, months=3
- `poisson`: monthly mean=0.5810, std=0.0109, months=3
- `dixon_coles`: monthly mean=0.5810, std=0.0109, months=3
- `dynamic_elo`: monthly mean=0.5878, std=0.0116, months=3
- `gamma_poisson`: monthly mean=0.5810, std=0.0109, months=3
- `hierarchical_eb`: monthly mean=0.5810, std=0.0109, months=3
- `bookmaker_shin`: monthly mean=0.6457, std=0.0251, months=3
- `futodds_original`: monthly mean=0.5873, std=0.0040, months=3

### correct_score_ft (common support n=32399)

| Model | n | Log-loss | Block CI 95% | Brier | ECE | Monthly mean | Monthly std |
|---|---:|---:|---|---:|---:|---:|---:|
| empirical_baseline | 32399 | 3.0074 | [2.9949, 3.0171] | 0.9411 | 0.0025 | 3.0071 | 0.0158 |
| poisson | 32399 | 2.9783 | [2.9667, 2.9881] | 0.9386 | 0.0042 | 2.9777 | 0.0137 |
| dixon_coles | 32399 | 2.9783 | [2.9667, 2.9881] | 0.9386 | 0.0042 | 2.9777 | 0.0137 |
| dynamic_elo | 32399 | 3.0111 | [3.0015, 3.0204] | 0.9422 | 0.0057 | 3.0101 | 0.0141 |
| gamma_poisson | 32399 | 2.9727 | [2.9618, 2.9822] | 0.9387 | 0.0046 | 2.9719 | 0.0154 |
| hierarchical_eb | 32399 | 2.9905 | [2.9791, 3.0004] | 0.9396 | 0.0044 | 2.9902 | 0.0124 |

## V1 vs V2 comparison (common-support log-loss)

Deltas are descriptive (V2 minus V1 log-loss on each model's reported common-support sample). Samples are not guaranteed to be identical: V2 excludes unresolved/conflicting collisions and uses availability-aware state. This table does not claim superiority over Futodds.

| Market | Model | V1 n | V2 n | V1 log-loss | V2 log-loss | V2−V1 | V1 monthly mean | V2 monthly mean |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1x2_ft | bookmaker_shin | 172309 | 172338 | 1.0231 | 1.0231 | 0.0000 | 1.0194 | 1.0194 |
| 1x2_ft | dixon_coles | 172309 | 172338 | 1.0382 | 1.0385 | 0.0003 | 1.0389 | 1.0397 |
| 1x2_ft | dynamic_elo | 172309 | 172338 | 1.0324 | 1.0329 | 0.0005 | 1.0322 | 1.0327 |
| 1x2_ft | empirical_baseline | 172309 | 172338 | 1.0604 | 1.0600 | -0.0005 | 1.0586 | 1.0582 |
| 1x2_ft | futodds_original | 172309 | 172338 | 0.9951 | 0.9951 | 0.0000 | 0.9927 | 0.9927 |
| 1x2_ft | gamma_poisson | 172309 | 172338 | 1.0388 | 1.0389 | 0.0001 | 1.0389 | 1.0394 |
| 1x2_ft | hierarchical_eb | 172309 | 172338 | 1.0468 | 1.0477 | 0.0010 | 1.0477 | 1.0491 |
| 1x2_ft | poisson | 172309 | 172338 | 1.0381 | 1.0385 | 0.0004 | 1.0388 | 1.0397 |
| over_under_2_5_ft | bookmaker_shin | 160441 | 160469 | 0.6775 | 0.6775 | 0.0000 | 0.6770 | 0.6770 |
| over_under_2_5_ft | dixon_coles | 160441 | 160469 | 0.6658 | 0.6658 | 0.0000 | 0.6633 | 0.6633 |
| over_under_2_5_ft | dynamic_elo | 160441 | 160469 | 0.6883 | 0.6883 | 0.0000 | 0.6867 | 0.6866 |
| over_under_2_5_ft | empirical_baseline | 160441 | 160469 | 0.6697 | 0.6679 | -0.0017 | 0.6667 | 0.6650 |
| over_under_2_5_ft | futodds_original | 160441 | 160469 | 0.6593 | 0.6593 | 0.0000 | 0.6558 | 0.6558 |
| over_under_2_5_ft | gamma_poisson | 160441 | 160469 | 0.6676 | 0.6672 | -0.0004 | 0.6650 | 0.6645 |
| over_under_2_5_ft | hierarchical_eb | 160441 | 160469 | 0.6672 | 0.6668 | -0.0003 | 0.6646 | 0.6642 |
| over_under_2_5_ft | poisson | 160441 | 160469 | 0.6658 | 0.6658 | 0.0000 | 0.6633 | 0.6633 |
| btts_ft | bookmaker_shin | 125286 | 125299 | 0.6975 | 0.6976 | 0.0000 | 0.6980 | 0.6980 |
| btts_ft | dixon_coles | 125286 | 125299 | 0.6878 | 0.6885 | 0.0007 | 0.6915 | 0.6922 |
| btts_ft | dynamic_elo | 125286 | 125299 | 0.6965 | 0.6966 | 0.0000 | 0.6961 | 0.6962 |
| btts_ft | empirical_baseline | 125286 | 125299 | 0.6852 | 0.6843 | -0.0009 | 0.6842 | 0.6833 |
| btts_ft | futodds_original | 125286 | 125299 | 0.6812 | 0.6812 | 0.0000 | 0.6792 | 0.6792 |
| btts_ft | gamma_poisson | 125286 | 125299 | 0.6877 | 0.6882 | 0.0006 | 0.6876 | 0.6882 |
| btts_ft | hierarchical_eb | 125286 | 125299 | 0.6890 | 0.6896 | 0.0006 | 0.6930 | 0.6935 |
| btts_ft | poisson | 125286 | 125299 | 0.6877 | 0.6885 | 0.0007 | 0.6913 | 0.6921 |
| over_0_5_ht | bookmaker_shin | 88963 | 88974 | 0.6437 | 0.6437 | -0.0000 | 10.0602 | 0.6400 |
| over_0_5_ht | dixon_coles | 88963 | 88974 | 0.5980 | 0.5986 | 0.0006 | 9.6492 | 0.5851 |
| over_0_5_ht | dynamic_elo | 88963 | 88974 | 0.6069 | 0.6069 | -0.0000 | 9.6492 | 0.5926 |
| over_0_5_ht | empirical_baseline | 88963 | 88974 | 0.5993 | 0.5990 | -0.0004 | 9.6492 | 0.5847 |
| over_0_5_ht | futodds_original | 88963 | 88974 | 0.6176 | 0.6176 | -0.0000 | 9.8008 | 0.6053 |
| over_0_5_ht | gamma_poisson | 88963 | 88974 | 0.5980 | 0.5986 | 0.0006 | 9.6492 | 0.5851 |
| over_0_5_ht | hierarchical_eb | 88963 | 88974 | 0.5980 | 0.5986 | 0.0006 | 9.6492 | 0.5851 |
| over_0_5_ht | poisson | 88963 | 88974 | 0.5980 | 0.5986 | 0.0006 | 9.6492 | 0.5851 |
| correct_score_ft | dixon_coles | 182965 | 182981 | 2.9528 | 2.9537 | 0.0009 | 2.9557 | 2.9571 |
| correct_score_ft | dynamic_elo | 182965 | 182981 | 2.9977 | 2.9987 | 0.0009 | 3.0016 | 3.0027 |
| correct_score_ft | empirical_baseline | 182965 | 182981 | 2.9930 | 2.9931 | 0.0001 | 2.9951 | 2.9952 |
| correct_score_ft | gamma_poisson | 182965 | 182981 | 2.9453 | 2.9458 | 0.0006 | 2.9472 | 2.9481 |
| correct_score_ft | hierarchical_eb | 182965 | 182981 | 2.9673 | 2.9685 | 0.0012 | 2.9707 | 2.9723 |
| correct_score_ft | poisson | 182965 | 182981 | 2.9528 | 2.9537 | 0.0009 | 2.9558 | 2.9571 |

## Independent holdout — frozen V1-selected lab models

Independent temporal holdout (2026-09-01 .. 2026-11-26) evaluating lab models selected on Benchmark V1 (full OOS). Model choice is frozen; the holdout was not used for selection. Not a superiority claim versus Futodds.

- **1x2_ft** — V1-selected `dynamic_elo`: n=32399, log-loss=1.0295.
- **over_under_2_5_ft** — V1-selected `poisson`: n=32399, log-loss=0.6661.
- **btts_ft** — V1-selected `empirical_baseline`: n=32399, log-loss=0.6848.
- **over_0_5_ht** — V1-selected `poisson`: n=32267, log-loss=0.5802.
- **correct_score_ft** — V1-selected `gamma_poisson`: n=32399, log-loss=2.9727.

## Availability-lag sensitivity

Log-loss of headline lab models on full OOS common support as the conservative lag changes. Availability remains estimated, not verified.

### Policy `lag_120m`

- 1x2_ft: empirical_baseline=1.0586 (n=182981); poisson=1.0391 (n=182981); dynamic_elo=1.0327 (n=182981); dixon_coles=1.0391 (n=182981); gamma_poisson=1.0391 (n=182981)
- over_under_2_5_ft: empirical_baseline=0.6660 (n=182981); poisson=0.6642 (n=182981); dynamic_elo=0.6872 (n=182981); dixon_coles=0.6642 (n=182981); gamma_poisson=0.6656 (n=182981)
- btts_ft: empirical_baseline=0.6835 (n=182981); poisson=0.6919 (n=182981); dynamic_elo=0.6951 (n=182981); dixon_coles=0.6920 (n=182981); gamma_poisson=0.6883 (n=182981)
- over_0_5_ht: empirical_baseline=0.5859 (n=180855); poisson=0.5860 (n=180855); dynamic_elo=0.5937 (n=180855); dixon_coles=0.5860 (n=180855); gamma_poisson=0.5860 (n=180855)
- correct_score_ft: empirical_baseline=2.9930 (n=182981); poisson=2.9537 (n=182981); dynamic_elo=2.9997 (n=182981); dixon_coles=2.9536 (n=182981); gamma_poisson=2.9458 (n=182981)

### Policy `lag_150m`

- 1x2_ft: empirical_baseline=1.0587 (n=182981); poisson=1.0391 (n=182981); dynamic_elo=1.0327 (n=182981); dixon_coles=1.0392 (n=182981); gamma_poisson=1.0392 (n=182981)
- over_under_2_5_ft: empirical_baseline=0.6660 (n=182981); poisson=0.6641 (n=182981); dynamic_elo=0.6872 (n=182981); dixon_coles=0.6641 (n=182981); gamma_poisson=0.6655 (n=182981)
- btts_ft: empirical_baseline=0.6835 (n=182981); poisson=0.6918 (n=182981); dynamic_elo=0.6951 (n=182981); dixon_coles=0.6919 (n=182981); gamma_poisson=0.6883 (n=182981)
- over_0_5_ht: empirical_baseline=0.5859 (n=180855); poisson=0.5860 (n=180855); dynamic_elo=0.5937 (n=180855); dixon_coles=0.5860 (n=180855); gamma_poisson=0.5860 (n=180855)
- correct_score_ft: empirical_baseline=2.9931 (n=182981); poisson=2.9537 (n=182981); dynamic_elo=2.9997 (n=182981); dixon_coles=2.9537 (n=182981); gamma_poisson=2.9458 (n=182981)

### Policy `lag_180m`

- 1x2_ft: empirical_baseline=1.0587 (n=182981); poisson=1.0392 (n=182981); dynamic_elo=1.0327 (n=182981); dixon_coles=1.0392 (n=182981); gamma_poisson=1.0392 (n=182981)
- over_under_2_5_ft: empirical_baseline=0.6660 (n=182981); poisson=0.6641 (n=182981); dynamic_elo=0.6872 (n=182981); dixon_coles=0.6641 (n=182981); gamma_poisson=0.6655 (n=182981)
- btts_ft: empirical_baseline=0.6835 (n=182981); poisson=0.6918 (n=182981); dynamic_elo=0.6951 (n=182981); dixon_coles=0.6919 (n=182981); gamma_poisson=0.6883 (n=182981)
- over_0_5_ht: empirical_baseline=0.5859 (n=180855); poisson=0.5861 (n=180855); dynamic_elo=0.5937 (n=180855); dixon_coles=0.5861 (n=180855); gamma_poisson=0.5861 (n=180855)
- correct_score_ft: empirical_baseline=2.9931 (n=182981); poisson=2.9538 (n=182981); dynamic_elo=2.9997 (n=182981); dixon_coles=2.9538 (n=182981); gamma_poisson=2.9459 (n=182981)

### Policy `lag_240m`

- 1x2_ft: empirical_baseline=1.0587 (n=182981); poisson=1.0393 (n=182981); dynamic_elo=1.0327 (n=182981); dixon_coles=1.0393 (n=182981); gamma_poisson=1.0393 (n=182981)
- over_under_2_5_ft: empirical_baseline=0.6660 (n=182981); poisson=0.6641 (n=182981); dynamic_elo=0.6872 (n=182981); dixon_coles=0.6641 (n=182981); gamma_poisson=0.6655 (n=182981)
- btts_ft: empirical_baseline=0.6835 (n=182981); poisson=0.6918 (n=182981); dynamic_elo=0.6951 (n=182981); dixon_coles=0.6919 (n=182981); gamma_poisson=0.6883 (n=182981)
- over_0_5_ht: empirical_baseline=0.5859 (n=180855); poisson=0.5860 (n=180855); dynamic_elo=0.5937 (n=180855); dixon_coles=0.5860 (n=180855); gamma_poisson=0.5860 (n=180855)
- correct_score_ft: empirical_baseline=2.9931 (n=182981); poisson=2.9539 (n=182981); dynamic_elo=2.9997 (n=182981); dixon_coles=2.9539 (n=182981); gamma_poisson=2.9460 (n=182981)

### Policy `next_day_utc`

- 1x2_ft: empirical_baseline=1.0587 (n=182981); poisson=1.0391 (n=182981); dynamic_elo=1.0327 (n=182981); dixon_coles=1.0392 (n=182981); gamma_poisson=1.0391 (n=182981)
- over_under_2_5_ft: empirical_baseline=0.6660 (n=182981); poisson=0.6641 (n=182981); dynamic_elo=0.6872 (n=182981); dixon_coles=0.6641 (n=182981); gamma_poisson=0.6654 (n=182981)
- btts_ft: empirical_baseline=0.6835 (n=182981); poisson=0.6918 (n=182981); dynamic_elo=0.6952 (n=182981); dixon_coles=0.6919 (n=182981); gamma_poisson=0.6883 (n=182981)
- over_0_5_ht: empirical_baseline=0.5859 (n=180855); poisson=0.5860 (n=180855); dynamic_elo=0.5937 (n=180855); dixon_coles=0.5860 (n=180855); gamma_poisson=0.5860 (n=180855)
- correct_score_ft: empirical_baseline=2.9932 (n=182981); poisson=2.9536 (n=182981); dynamic_elo=2.9997 (n=182981); dixon_coles=2.9536 (n=182981); gamma_poisson=2.9457 (n=182981)

## Unavailable-result perturbation test

- Cutoff T: `2025-10-04T15:30:00+00:00`.
- Predictions at cutoffs ≤ T with all later results mutated: **BIT_IDENTICAL** (compared 35001 fingerprints).

## Per-league analysis (top leagues by certified OOS volume, canonical league_id)

- `World` / `Club Friendlies 3` (`LG_03ad74a986d689ba`), n=2563
- `United States` / `USL League Two` (`LG_4f9fad854856c283`), n=804
- `Argentina` / `Reserve League` (`LG_17deb5ad995c5aea`), n=802
- `Argentina` / `Primera B Nacional` (`LG_c558280efc33a79d`), n=788
- `Brazil` / `Serie D` (`LG_ac9cc87784f73761`), n=748
- `England` / `Enterprise National League` (`LG_dd7c9a7bd6e2e25f`), n=740
- `Czech Republic` / `3. Liga CFL` (`LG_16d8ef3769dd17f3`), n=732
- `Argentina` / `Torneo Federal A` (`LG_e1cb160f5ca6505d`), n=732
- `England` / `Enterprise National League South` (`LG_6b059f695ed63bfa`), n=731
- `England` / `Enterprise National League North` (`LG_eb709e022f22d4a7`), n=731
- `England` / `Championship` (`LG_f97ff47a392aeab4`), n=720
- `England` / `League One` (`LG_46f0a8de5860a76a`), n=706
- `England` / `League Two` (`LG_59e0e439407182a7`), n=706
- `Europe` / `Europa Conference League` (`LG_dbd20d5cf5a89b8a`), n=692
- `United States` / `Major League Soccer` (`LG_731287fde19e2e3d`), n=658

## Nine-slot provisional reclassification

Slots 1, 3, 5, 36, 37, 44, 48, 68, 71 remain OOS-evaluated and are provisionally reclassified as `OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` until Benchmark V2 is independently reviewed and accepted. `scientifically_validated_oos` stays **NO**.

## Status vocabulary

- `IMPLEMENTED` means code exists.
- `TRAINED` means parameters were fit on past folds only.
- `OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` means measured out of sample under V2 availability rules, awaiting independent review. It is **not** scientific validation and not a superiority claim.
