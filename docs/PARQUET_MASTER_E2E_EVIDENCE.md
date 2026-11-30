# Parquet MASTER — isolated E2E evidence (P0 corrective PR #16)

This document maps the 10 ChatGPT P0 production findings to code, tests, and
live isolated Google Drive evidence. It records the 7-day isolated E2E run,
the 2025-09-16 recertification, the forced SIGKILL + clean-environment `--resume`
(t442u), and the concurrent double-run lock test.

**PR:** https://github.com/zarbopiero963-droid/futodds-/pull/16  
**Branch:** `fix/parquet-master-p0-production`  
**Isolated Drive folder:** [PL11_E2E_ISOLATED_7DAYS](https://drive.google.com/drive/folders/1zOOAQOhglXhX8YNJgaDc109IV6eArL-X) (`1zOOAQOhglXhX8YNJgaDc109IV6eArL-X`), parent `CSV_MASTER/AUDIT` (`10Wiyoa4cCfCVKM44WSYg-5hLIyDt03D2`).  
**This document is an isolated E2E artifact only.** It was never written to the official Codex MASTER, Codex lock, Codex checkpoint, LOSSLESS_PRODUCTS, or original Parquets.

## 1. Scope and hard constraints (honoured)

- Isolated mode only. Default pipeline remains fail-closed. `--authorize-takeover` is still refused against a live or corrupt Codex lock.
- Zero writes to official Codex reserved folders:
  - MASTER `1YY48NyTQhXCWFpwNHZ8U3VsDfCzNvFKV`
  - LOSSLESS `19iKUW-bLjDar09JNoyhOht0BS_mzcx2X`
  - CHECKPOINTS `1NTC4t1tBHVl7zju91gj5fSCB9ZLM6PiF`
  - MANIFEST `1hGLDz7Fd7oF7CGq9Cti3lyKb_3A-HZjH`
  - SCRIPTS `1oqSRTlfdgwfTgi-VYN7DaeJcNoerN3Ic`
  - AUDIT `10fUWKHboTXdYJHFYo9Hi3skF8tbtNXY3` (the isolated folder lives under a *child* of AUDIT, never in the Codex MASTER tree)
- Zero access to Windows VPS, BETWATCH, TXODDS, MatchPilot, Pickfair, or the Futodds API.
- No `.github/workflows/` edits. No secrets committed.
- Codex was not suspended. The official Codex lock was not touched.

## 2. Isolated Drive control-plane objects

| Object | Drive id | Notes |
|---|---|---|
| Isolated root `PL11_E2E_ISOLATED_7DAYS` | `1zOOAQOhglXhX8YNJgaDc109IV6eArL-X` | Under `CSV_MASTER/AUDIT` |
| Isolated `MASTER_CHECKPOINT.json` | `1pIJDf89yoDEXZQYe_sZVdoT_Wi_nZ_63` | Final size **67167**, sha256 `8d6f0f18b61f8ac3d53866c5028ae787ad5922583df791e994292ca76dcd8515`, Drive modified 2026-11-30 19:01:55 Europe/Rome. Days 16–22 are isolated `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`. |
| Isolated `MASTER_LOCK.json` | `165AMW25ARs5zy3yk07uJSIwSvN6w6uc0` | Released cleanly after the 7-day run. Final status `RELEASED`, `run_id=374c3683469c4ee38417024bb97e280e`, `fencing_token=3`, `released_at` 2026-11-30 19:02:03 Europe/Rome, size **738**. |
| Originals archive (read-only source) | `1PB_vaUp7q_vo11BU9YxO1OoW7xzEBvna` | Seven consecutive originals 2025-09-16..22 downloaded from here only |

## 3. Seven consecutive original days — upload + remote SHA-256 restore

Every product of every day was uploaded into a dedicated `products_YYYY-MM-DD` folder under the isolated root, then re-downloaded and SHA-256 compared locally vs remote. All products matched. Counts: 13+15+14+15+19+17+14 = **107** product files.

### 2025-09-16.parquet

- Original Drive id `1CnwqcovypbxHBUt9AWp6--dmeULBpMDG`, size 10464832, sha256 `52f02f2f107b1f781b30dbdb2da2f72874720233ea3fa90099a1503f25ccc117` (matches `source_sha256` in the isolated checkpoint).
- Product folder `1oL6WxvB017BfVH_B1dAjdJqv9jsTF57v`.
- Isolated commit: `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`, official intra-file gates all True, `n_products_verified=13`.
- Committed at 2026-11-30 17:24:08 Europe/Rome.
- Intra-file gates: READ_PASS=True, PRESERVATION_PASS=True, ROUNDTRIP_PASS=True, TRACEABILITY_PASS=True, NESTED_COMPLETE_PASS=True, QUERY_PASS=True, TEMPORAL_PASS=True, PARTITION_SIZE_PASS=True, ANTI_LEAKAGE_PASS=True.

| Product | Drive id | SHA-256 (local == remote) |
|---|---|---|
| `fixtures__2025-09-16.parquet` | `11fzT2L7sS0yNNbyM_CqT7s1L2A-UWVCZ` | `93d33f39dd10da484bdf72cc7d354870e98e028556947dea9b97b7bb50d5a0dd` |
| `last_events__2025-09-16.parquet` | `1dCxz5xmTSep3XA0BvH6FJz76hBxcV6DT` | `e723c9109aa10994948e00c98874456ebd3e643c898dfa3ad37287f05678add0` |
| `match_snapshots__2025-09-16.parquet` | `10pf1vCRqZqMripR7Ps48bdK9BUqVpzWO` | `b4172cbbc12499d169c18163f382120f6f5884017ce53c7f3e85940086f9a6b6` |
| `nested_fields__2025-09-16.parquet` | `1kbhfnWO5Hmdog2TdleMMdo1kcBKy63T1` | `6aba751702b5ff70734b189d4cdf4ac2e6240f773f315a2cd9e709d47e1b8118` |
| `odds_levels__2025-09-16.parquet` | `1VW20vvjbWTKIJuoQh1UwwcmGt1uIWl8t` | `e573ae232317898788b3c8c9d0a6796bbeb26651a83b26a09f722c6a9e3f0ed0` |
| `opta_items__2025-09-16.parquet` | `1OCITZ-CBwhrH4eelxK2VCoQv0_VwH17N` | `c439dfa1602cef9d1c0ef9b7228111bfc349212288a3304912cfcf88c2e4d972` |
| `pressure__2025-09-16.parquet` | `10bM__98bBJBWDSXIRdV_oaYA1KoR44UH` | `04946855ac92f7e44a34ab1a3a5535e3cfe90f8d833b86b6961b24c646294215` |
| `residual_payloads__2025-09-16.parquet` | `1ldCVpAVRnN6YokHivTvfABr1wPVyRApp` | `2417312e537151e4a4287b4ef5d43d33bbe78a25070e04784be6993bedd457c0` |
| `rolling_stats__2025-09-16.parquet` | `1zVmoigL1IEw-soG6lNUBai2jgiGkVvRJ` | `5f22ba71ffd3e82bf670102dcadaab700babd7f7d35c65919b8308e40a711199` |
| `score_periods__2025-09-16.parquet` | `15hmBCAxrWmQY6QwoLICehv6FGOFc1dgr` | `c1ac6255068c042044846c8764d393f8a5a8e0d3c2027a01965ced0d0ddb3e70` |
| `snapshot_duplicates__2025-09-16.parquet` | `1OxEV_VOwmTzo0sPGxNeGlR9h9L3yv0TT` | `9cb9d215e73d4643d6915d7de1cd9aee60821a0f131a757c4e0491931b41daf4` |
| `snapshot_stats__2025-09-16.parquet` | `1qpfKaB2txdV4o7aBaZJkOVuOo8TToqJK` | `e5b3e5834fd4c5b9d9d06c81d29b07ab93f7b3eec85badb922374cac6396f0c0` |
| `timers__2025-09-16.parquet` | `1Ab6Aae-lzlse80JccdbB5uPzhJ1kCtPS` | `e8ecc51110c3542de01f222eecec73717f10e6243927bf64442f2a36dbb18fdd` |

### 2025-09-17.parquet

- Original Drive id `1QuGYJq6NaFIVJHEif0dgt4FqQoflLPrc`, size 16410117, sha256 `b399e1eae198ca24c12f889ebee417d7b88efaf5a9e853771c0ab747905ca4b1` (matches `source_sha256` in the isolated checkpoint).
- Product folder `1kATlegjj3UpsbkE9YDRBgEdWDS5Qoyts`.
- Isolated commit: `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`, official intra-file gates all True, `n_products_verified=15`.
- Committed at 2026-11-30 17:58:23 Europe/Rome.
- Intra-file gates: READ_PASS=True, PRESERVATION_PASS=True, ROUNDTRIP_PASS=True, TRACEABILITY_PASS=True, NESTED_COMPLETE_PASS=True, QUERY_PASS=True, TEMPORAL_PASS=True, PARTITION_SIZE_PASS=True, ANTI_LEAKAGE_PASS=True.

| Product | Drive id | SHA-256 (local == remote) |
|---|---|---|
| `fixtures__2025-09-17.parquet` | `1BMWwVbDS_OdX8euRmNFwnycKO-foA1_b` | `05c44a1e3b3b934dbd54beae37c19dcb6d7ff96115fbbb26a5640ac23bd94d01` |
| `last_events__2025-09-17.parquet` | `1QtS_XQtnaV34q5VEGeOj5atNlK5hdvMb` | `666712e7ada8435bfc9052e383d6c32251ee082bdc695bb2d9fc7a4a9ccc04fb` |
| `match_snapshots__2025-09-17.parquet` | `1OvMMXqKnSXJNNGQWhzY4IDnqG385FJEZ` | `91ec3e944edd913782c56bdf876a2339e3fbf654a47d2443ef1c2d2a59265780` |
| `nested_fields__2025-09-17.part-0001.parquet` | `1A4V8yiapGAJNOhNQrEs_BBYBF3eGI5p9` | `3e53ff09dc9a6acb87e0708515291b11a8544e8de0d0d9d1293e950615007c06` |
| `nested_fields__2025-09-17.part-0002.parquet` | `1NAkm55DrVO6cRc5gzYmGsKBCWQMcffNB` | `27db210accf5a92a2680cd098e7bb2b20429d31f25df3275c7253cd9e13a4a5e` |
| `nested_fields__2025-09-17.part-0003.parquet` | `143A3iUbTp2t0AkfhwyKBMfW1JMSewHEk` | `25527e0a626a66d61e5e0824a6bea58e6ffecef7d6a64f70bfdf7c5f0001f5d7` |
| `odds_levels__2025-09-17.parquet` | `1StJ5BLD3Psmlv-LaKtpf6MkAvtNXgMsZ` | `415c5ee663877a15d36f989d38b2a1792db4accd19a4da9301795886eaa0947d` |
| `opta_items__2025-09-17.parquet` | `1QdiWQeGA7S5A3wb2YrwVx5bNRbcRvNAG` | `945550092c91dbfb1d31d0a18170e3842aa502151449baa1ef2e7bde5100adad` |
| `pressure__2025-09-17.parquet` | `1bAOKersLTQs-Jw7Q8LJmzAZGcDSSyYnK` | `f5aba91f006ca6a35efd11d5cc7300b6fd8269b67397c0fd20338f09a7cbb6f2` |
| `residual_payloads__2025-09-17.parquet` | `1WD3hvT7oi8Sw1BtmNWpX9rn3MDHjyMsg` | `2417312e537151e4a4287b4ef5d43d33bbe78a25070e04784be6993bedd457c0` |
| `rolling_stats__2025-09-17.parquet` | `13pKHiQh9XUu1uRfHbq5rMDm3xGAbVAbN` | `404f423cf4db2ac6e5ef3f1114bda0af6aab6ea91c928f2cc9c930655cb15f0e` |
| `score_periods__2025-09-17.parquet` | `1O02N5jf89fRCFuPL1Mp1XjfvecTe1nXS` | `78c29a3f525b976bf87e4568f1fcbd00bb3b211c039a047ca9f79e59dbeb1513` |
| `snapshot_duplicates__2025-09-17.parquet` | `1wLGDVVNJKnLWrRLNse5QFNkOwSc_Q1KE` | `9cb9d215e73d4643d6915d7de1cd9aee60821a0f131a757c4e0491931b41daf4` |
| `snapshot_stats__2025-09-17.parquet` | `1E-BjDruJL5_xwsabZXcBFkDwrI7j7kbq` | `c9919c2daf8130c0453ef3ca9f5d20ba842dd8674b4777fecc48647df8fb81f6` |
| `timers__2025-09-17.parquet` | `14eprghaDPF7hc1TrQed35EwYsSFX3lHO` | `6a03ec03da2b409436e1e1ce06d5676c509a392d9729c552fcb5aa033e5092f8` |

### 2025-09-18.parquet

- Original Drive id `1Ib-qMZgTbQefD3lMsNZxHy9IV4B3qzO5`, size 13650793, sha256 `5066122010ac64fbf0fab3f10d8cb02e901b4215a102f6b1917e900598ce05d0` (matches `source_sha256` in the isolated checkpoint).
- Product folder `18MthGTxucndNxTzsilK81b41VmyyMl0O`.
- Isolated commit: `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`, official intra-file gates all True, `n_products_verified=14`.
- Committed at 2026-11-30 18:05:10 Europe/Rome.
- Intra-file gates: READ_PASS=True, PRESERVATION_PASS=True, ROUNDTRIP_PASS=True, TRACEABILITY_PASS=True, NESTED_COMPLETE_PASS=True, QUERY_PASS=True, TEMPORAL_PASS=True, PARTITION_SIZE_PASS=True, ANTI_LEAKAGE_PASS=True.

| Product | Drive id | SHA-256 (local == remote) |
|---|---|---|
| `fixtures__2025-09-18.parquet` | `1bJKUQVi_L8mAC7GMWq_R_fh8OiZl9581` | `eec94207a65aa7694fef941a61da2b5a0e4e2f3723a10128407a6dee81bf0222` |
| `last_events__2025-09-18.parquet` | `1H5hWq4NS8WRLtLnXeNtp7ALwGhPy6RKv` | `55fe3bbd3264516bc92aad094eb5aaa7bc0c03356ba7702edbd9fc03e3fa9b10` |
| `match_snapshots__2025-09-18.parquet` | `1TxFmG30ExwcQrhRAdo1sq05XRpgXc7sI` | `747ff3174574d38fc27b3e7d7bfcc0ed204f86c16f0f394667c2d41b9fb4c650` |
| `nested_fields__2025-09-18.part-0001.parquet` | `12mHVuHdk1orYx-q1DjmZWWv3alq2z9p-` | `5db37a6e8ac3526608448f7e947929f6d077fa38e903b591a241084ad34848fa` |
| `nested_fields__2025-09-18.part-0002.parquet` | `1s_X4kFhoX8NjhO7VwkFDgq7484Y_T9Ec` | `58e23e10842fbaafac895343c8752b9fa0087ea5f68c73dc89747eb3e30e58a2` |
| `odds_levels__2025-09-18.parquet` | `1qaGD94aQd7FG5Qwoan2QZdnIGJRpy7Uj` | `4c0c17ce6fb4455b76bb51b7509acf942852db5a6490f8ff99e0002f6c3291e5` |
| `opta_items__2025-09-18.parquet` | `11_YJcYo6S_epB-_1EwZOji7qAu0qRHnh` | `ac822b5b937960c1f47c88465392318fa49393675cf8904d13aa8dc0b27fda2f` |
| `pressure__2025-09-18.parquet` | `1vCuiXLLD_IDzToVXz_t6dEhSQ5PKYefz` | `54a8308071fe08821e6fe19308b3c37e26852e43e502dd4aa58806bcb810a1ac` |
| `residual_payloads__2025-09-18.parquet` | `1COuYp2k9X1jfjJko8hLEbtyo_YWfbn7s` | `2417312e537151e4a4287b4ef5d43d33bbe78a25070e04784be6993bedd457c0` |
| `rolling_stats__2025-09-18.parquet` | `11w9AP1eNPscOOsSoxaPdzMaTVt1kf4rK` | `99bc9d49e8c8dc43f3164b24720321c8732b3263724124000591b9147dfb132e` |
| `score_periods__2025-09-18.parquet` | `11YKrNmk7cYjQ3NXCyIteSfhT_b4uXN5T` | `d1788de4cc3617f72f89550f1a5b246269a8e957ac3c674fd902358f4e5d669f` |
| `snapshot_duplicates__2025-09-18.parquet` | `1Zjh9DLMDx8MIJx-qOj75cH_QTvsJjo5w` | `9cb9d215e73d4643d6915d7de1cd9aee60821a0f131a757c4e0491931b41daf4` |
| `snapshot_stats__2025-09-18.parquet` | `1p0nV6gJRnFR3RVKRg5EsNN0NOLvK6UQg` | `3a19676f5b22c0ed0ca6181841e445556fdf7d6ecac854a306439bbabe5661d8` |
| `timers__2025-09-18.parquet` | `1yv_K5sdpz_U0lBfEAbb8l8g491znAJGp` | `56d0ff45003480c4811f806e61d85b8ba243669b53c1dc042c77c90ad4c816ad` |

### 2025-09-19.parquet

- Original Drive id `1BeZ8AExFjzZmGJ6FtZNxK4E8Pa74sjYZ`, size 20963501, sha256 `c490a1346aa0de151cea8cb3e5ea2c060738ff613a0b5ef8622567a2d629972c` (matches `source_sha256` in the isolated checkpoint).
- Product folder `1gL9B8AKVS_WMH_8Xd3liLt-7c99oSRPj`.
- Isolated commit: `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`, official intra-file gates all True, `n_products_verified=15`.
- Committed at 2026-11-30 18:15:20 Europe/Rome.
- Intra-file gates: READ_PASS=True, PRESERVATION_PASS=True, ROUNDTRIP_PASS=True, TRACEABILITY_PASS=True, NESTED_COMPLETE_PASS=True, QUERY_PASS=True, TEMPORAL_PASS=True, PARTITION_SIZE_PASS=True, ANTI_LEAKAGE_PASS=True.

| Product | Drive id | SHA-256 (local == remote) |
|---|---|---|
| `fixtures__2025-09-19.parquet` | `1bAcilsv-JtvGQhnvNddQFGsrwgrdJ9OO` | `473a2172722894aca6fdfc9ec5d76f00fc301d244a2c9bf7e4d85aae93271d2b` |
| `last_events__2025-09-19.parquet` | `1jVBDO9ZpGtKcNgIg9AxDemQjG9EHkKoQ` | `540a19a68594fd87fb61cb5aafb920eb40ad8190ef9e71328c5a4fa4c983e1c2` |
| `match_snapshots__2025-09-19.parquet` | `1QvlarJUlEaKOwBeFMDA6ZkWcj-OV7AIE` | `aca15da26e95106fc914f4bb6bc1cff339908d7ed2f70dc697a001a13aa5693d` |
| `nested_fields__2025-09-19.part-0001.parquet` | `1-7Wq3iLkIRXqH9s72dca5YweyODf2YIm` | `19421edbb47d84d7aa7a0374a472ef3a9a1b04e4034f7b69b5e61a66be2f722c` |
| `nested_fields__2025-09-19.part-0002.parquet` | `1yMDPi4o3vteODlNumrv9k-XZ9o8pRCzm` | `a589ca6e62bf061d8443951938faa073f0f8e112901b66da4a2f66d78b0777a3` |
| `nested_fields__2025-09-19.part-0003.parquet` | `1c7XqCVNKJNczsJJOQiXErNyL84GlN9EK` | `c0837dc36dd48b8f6afd54c9acf0ed8468f7867d0818dfe2968fd4b904a90b12` |
| `odds_levels__2025-09-19.parquet` | `1Km10UQV3SGpjmAX35pRNiLaGNFd9wAF_` | `35071f17d557627b11cd127b087b1118a09d4301a1bb14271a64cf5f0321cd66` |
| `opta_items__2025-09-19.parquet` | `1ZOQf4PcWHzRh5FDc9Xpl1Q7Z7F3orMQz` | `fcda7479bf72455c7c0fb1002cdc30495e8e4383fd2766b0ec38ecd912b2942f` |
| `pressure__2025-09-19.parquet` | `1JR28Ap0xJA3en3PQi0I1-7KkA8Tv12Lm` | `aa86fc993c65969869525f40b66bc4a62d2eef0829f5d93d50b250d2de19b2b4` |
| `residual_payloads__2025-09-19.parquet` | `1Z_aOZ4dJTSLSom9vTjUcLUzHXSiw859_` | `2417312e537151e4a4287b4ef5d43d33bbe78a25070e04784be6993bedd457c0` |
| `rolling_stats__2025-09-19.parquet` | `1cNpSDLziSSyulY6USeAlm8jJDVMCtkMF` | `74fe4d73906447e9fb7c7a3f3a9d2dbb5c26b1441956e5347cf5a25292636730` |
| `score_periods__2025-09-19.parquet` | `1_ZZy4ZO09iKryqeat2GTajLsyYel0geZ` | `e8b079d9243209e211e5cc7bb388b6bc67e98d5d73c532ca2aa90a3ddadbd63e` |
| `snapshot_duplicates__2025-09-19.parquet` | `1X1m7_JZIX7bSPidKfzsbjZj8WafjIStr` | `9cb9d215e73d4643d6915d7de1cd9aee60821a0f131a757c4e0491931b41daf4` |
| `snapshot_stats__2025-09-19.parquet` | `1NA8nvNTb7iCdGVudFPzm_RCg5mGpbQU9` | `5b06456f41dad646a54e3a9fbfbe0778c207ba556e7d742e8d2da086cbfa80e3` |
| `timers__2025-09-19.parquet` | `1hk5xIezoQwKVswQC4atu0Xf2aYdV58w8` | `a8ad8d1caafb79eff97606732ac9ef6da7b674b2bf72ff12b07cd34f7cabb333` |

### 2025-09-20.parquet

- Original Drive id `1tgPj2G-uNRhKDKLkmeG09-P54hi89Ly2`, size 45676970, sha256 `f49e6c9564f556e8e6bb7193119ebf80d70b758337a4857c4c6e278478025f5e` (matches `source_sha256` in the isolated checkpoint).
- Product folder `1juFa8bwFm-a_ETPeiilvfqyqWbVn0akE`.
- Isolated commit: `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`, official intra-file gates all True, `n_products_verified=19`.
- Committed at 2026-11-30 18:33:40 Europe/Rome.
- Intra-file gates: READ_PASS=True, PRESERVATION_PASS=True, ROUNDTRIP_PASS=True, TRACEABILITY_PASS=True, NESTED_COMPLETE_PASS=True, QUERY_PASS=True, TEMPORAL_PASS=True, PARTITION_SIZE_PASS=True, ANTI_LEAKAGE_PASS=True.

| Product | Drive id | SHA-256 (local == remote) |
|---|---|---|
| `fixtures__2025-09-20.parquet` | `1hJTWnRsZaKVgtyT8LS0fUe26Trj1CZSD` | `43553514db7616a77aaafe8538f85e4434b1cbe3faf0eb2a5669966b6f20bff3` |
| `last_events__2025-09-20.parquet` | `1LDMAry8FBZEjQQrSvsIasdhagCHncgga` | `a4cc91c5aa046772e3a4fa4b86fef09c81e98188297a315af266e37310d4eb4d` |
| `match_snapshots__2025-09-20.part-0001.parquet` | `18T4qTxfPNXKV3D8sXrEd7WLMZ1fsUuRv` | `93c3aa95b90718ef3d724c58e3b8926e5ccfc5755a52a43bc767f8744ac76ffc` |
| `match_snapshots__2025-09-20.part-0002.parquet` | `1jgkf8___BlSl0OAj2PzI4E3ECwNmn-2m` | `6f86d45c9e861f776d954f155e125237d2f7b750eaf3d1ad3a0028b960b8faf2` |
| `nested_fields__2025-09-20.part-0001.parquet` | `1oJrcKEMhMJs-4QAyu560kxgs8pVscyYV` | `1a3db174d6ef73158aa0b354268643184a63d8ad38ccce1eb620f2438ae9e2a2` |
| `nested_fields__2025-09-20.part-0002.parquet` | `1Mv8lcELrbzR5ekw6Oy9WxM520lLhYD4h` | `872ac997112c7c31b36411b2fb2c45da9b16912954979d44029922163f825821` |
| `nested_fields__2025-09-20.part-0003.parquet` | `1zLCi8avxmE-c2dVIk9FBkxCHl-pgS6fP` | `5651219969802066811264595983afff04c08265973c3212a55b58f7959a26ef` |
| `nested_fields__2025-09-20.part-0004.parquet` | `1J2j0oFm59U-HsKrpZPutu3MDpN9Nh9pi` | `a94043bea467d88e270ba39d35ff3249e8100033f1412589eeaea46e31b3c55a` |
| `nested_fields__2025-09-20.part-0005.parquet` | `1_36cND9nhe3IR4RPJhImDGsSEAYvxx2Y` | `01bde26502371625e06d19399693d2ec45b907b044c4c555bb83ac560bf84bc6` |
| `nested_fields__2025-09-20.part-0006.parquet` | `1G7Mr4HXqcdE6GwGTPXiQ4A-3-uT-d0Ha` | `1ec8ac1e136157ea94f98e4535f3273bec0942ec6bb1f532507c439cb8583774` |
| `odds_levels__2025-09-20.parquet` | `1JIDJwwzxbfLMGqub24mpiyESNxIRBlfr` | `ffc6481e8db788ac14b9566e7c938b22ef4413b17686c6f0d313e1554a87d01b` |
| `opta_items__2025-09-20.parquet` | `1cdsDnRAU0_WsRe5K3_zakRgXI1QHOCC-` | `73a49b4169ab6460feb8c01136538ee1d758b4ee5156c50f5d924e7bbbf083cc` |
| `pressure__2025-09-20.parquet` | `1YuwC0w74d8PrSyHP1WQpKvtq83xQ_fH0` | `a16dc98c86e2df58c844b75e35d217c0db09fe92466d0c2497bec36e1fcdaa00` |
| `residual_payloads__2025-09-20.parquet` | `1brxJ2BpW8YhCKzktVogU4o-f-Yqt6F2z` | `2417312e537151e4a4287b4ef5d43d33bbe78a25070e04784be6993bedd457c0` |
| `rolling_stats__2025-09-20.parquet` | `1f7g8V08isnEu1USrjaTvDN4uHaWkOIH8` | `7df8f7219d1affe5d8ad40745cdd78cba56083950965465b3ebea4f35fa7930e` |
| `score_periods__2025-09-20.parquet` | `1FvSFwDALwi4rOci99rWTkWLMqiO9rFQw` | `7ae7fcbd62f38e9059d367c17121d04637ea61b7c96121a14a083cffec06583a` |
| `snapshot_duplicates__2025-09-20.parquet` | `1tobwtyvAW-m6SKcBvp9sWx7fJE2I_M26` | `9cb9d215e73d4643d6915d7de1cd9aee60821a0f131a757c4e0491931b41daf4` |
| `snapshot_stats__2025-09-20.parquet` | `1ZTWMUffsIl6LB1Uf4aUf6xPqVmdG1K0O` | `39b1e954ebd1ab1e4e359e7098182d1cb0eff560c55ae34b352c6c121738d9ca` |
| `timers__2025-09-20.parquet` | `1fAT023bD-PX9qnWgioM8MgDGj5-TSuZ8` | `8a62ad544ee6ff0792aaa70cf1e8b2c51e7401213bb3e8a35ddbba20c1cd777f` |

### 2025-09-21.parquet

- Original Drive id `1ih1MP78QcBC8RDV_HfDuhmSLt5ped2Ry`, size 45813286, sha256 `1fa273a7e1c398a7ba126bf3e4c850b453f3c42d83a09056bb2a87d277f31f98` (matches `source_sha256` in the isolated checkpoint).
- Product folder `1UmnNjMUbAzQu0UctthrwC-Ygcg4kvzgI`.
- Isolated commit: `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`, official intra-file gates all True, `n_products_verified=17`.
- Committed at 2026-11-30 18:52:12 Europe/Rome.
- Intra-file gates: READ_PASS=True, PRESERVATION_PASS=True, ROUNDTRIP_PASS=True, TRACEABILITY_PASS=True, NESTED_COMPLETE_PASS=True, QUERY_PASS=True, TEMPORAL_PASS=True, PARTITION_SIZE_PASS=True, ANTI_LEAKAGE_PASS=True.

| Product | Drive id | SHA-256 (local == remote) |
|---|---|---|
| `fixtures__2025-09-21.parquet` | `1mwb-MwRa1kp0NO6pFmvhuwUhzqQwk-xN` | `86577182b7e91fec6ceb999a4a936b766135b019ca5b17eb28bb67e19a56e2f7` |
| `last_events__2025-09-21.parquet` | `19WvpWALGen67kyVrR63eOBBp48H9ZUlX` | `921354b202f2c6bfeb141389f5bf6bcc4476bcb565a2154b4fae9946588584d4` |
| `match_snapshots__2025-09-21.parquet` | `18Y5DuBGDlxHfW7hQcLQQXx0BKcayq8vN` | `55e81a55e2021ae0caef74c99dbd9b317eb6194af7f73c9d3c528be9094f9698` |
| `nested_fields__2025-09-21.part-0001.parquet` | `1hHtmOhJCBujPH-gS6dOceIg5FeTZ48_l` | `e52a0a896b4a249361a44716ac4df62f129833c142dd8c454294b4997a8f60a0` |
| `nested_fields__2025-09-21.part-0002.parquet` | `1MSosuPIc4dYBWX1qoZGdJBqOZPZVass1` | `2ef5d0ef2129f18f71591323b043c58522813d64613c44d4a96c8cf391641a12` |
| `nested_fields__2025-09-21.part-0003.parquet` | `1wKG0S8Pt3PoHa2xE28OBGqTm2y9EOnij` | `8f14ca57edc4cabcc5700f88f153549d64402866b9e02d633b6a51e966d77a20` |
| `nested_fields__2025-09-21.part-0004.parquet` | `1Ktps3lhCTlEQtUKGDvmbAGDln8f5PLQz` | `c660e64f92312197c9a6bdae9768c9746f4479fdc49cdf97e56058db24d24601` |
| `nested_fields__2025-09-21.part-0005.parquet` | `1kZyP7XMciFoh4rb4ZHSl0uMbY3K-cz23` | `495636f28df86f9e778f689e341dc09bd92efb7f544b2d2a88895e5027230a8e` |
| `odds_levels__2025-09-21.parquet` | `1ij0QPfG312ylljoVR3ceGGnT37ys_RKH` | `5145e6efb3b2c31548bfca9cc82b62a3647db1d11104c6927fe665fd052de3d8` |
| `opta_items__2025-09-21.parquet` | `1FDagNGZypzcLoRVSEbrAccIxiTXpP_yf` | `c179f8e24ae8bed94363f231dfeade754c11f382200951cf5ba46d92cf446d60` |
| `pressure__2025-09-21.parquet` | `12ytk6gd8MpOC9CH5DJ7C2rgr_5_F_gXr` | `99f0e30c6d57aa6ac305e19603f0a4d04aa71d94bdb9dddd467d1a9ba0d4334f` |
| `residual_payloads__2025-09-21.parquet` | `1EmPszRxCXaVGj2tvHR0K5OanCd12qaSr` | `2417312e537151e4a4287b4ef5d43d33bbe78a25070e04784be6993bedd457c0` |
| `rolling_stats__2025-09-21.parquet` | `1nxBZI94prLYTgVeSOOJqmRT5VaBkwZHE` | `a962590b01a7ca964cbc57d9db0cce2d304c6bffe1c8384c99fdf15b0c2f3844` |
| `score_periods__2025-09-21.parquet` | `1jsRdGahmStikpExV1_YhqGcMpyRxSsYa` | `f65ffc195b553b7cfe714744717e0dc768185be0fcad53e8a85eb806a6c33b8b` |
| `snapshot_duplicates__2025-09-21.parquet` | `1ycpY5l8kLlUN_KM7idUBqyvfnblpmwkB` | `9cb9d215e73d4643d6915d7de1cd9aee60821a0f131a757c4e0491931b41daf4` |
| `snapshot_stats__2025-09-21.parquet` | `1Keo1mrPxwm_7MDD_pPAv3pxziRe2ZU5C` | `06f58d2ae4c0d4b770c4441ef112543c24d9d9dce28cc4c443416d5cf1b7798c` |
| `timers__2025-09-21.parquet` | `1G52l1HEgZmod8JRUvp769yINlQyUzyH3` | `1f2f5999c0c94ce5bc1eae9507a49ac4cbed6ec8240a7e51ccf200e588b4c173` |

### 2025-09-22.parquet

- Original Drive id `1sy3meDcg9HCy1Xc641Z1BdZvRgsDVgBu`, size 17357918, sha256 `2fa1671b452731a41a45dfa85f18d87ed56a2070f425a72ac47313cbf664fe09` (matches `source_sha256` in the isolated checkpoint).
- Product folder `1l99Y6setOEfREDuE97ZPaJ1iRopThzHp`.
- Isolated commit: `MASTER_PASS`, `preserved=False`, `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True`, official intra-file gates all True, `n_products_verified=14`.
- Committed at 2026-11-30 19:01:30 Europe/Rome.
- Intra-file gates: READ_PASS=True, PRESERVATION_PASS=True, ROUNDTRIP_PASS=True, TRACEABILITY_PASS=True, NESTED_COMPLETE_PASS=True, QUERY_PASS=True, TEMPORAL_PASS=True, PARTITION_SIZE_PASS=True, ANTI_LEAKAGE_PASS=True.

| Product | Drive id | SHA-256 (local == remote) |
|---|---|---|
| `fixtures__2025-09-22.parquet` | `10Nd1t-Wkz4yVP3P1QmoIWhZwiLVTuhB8` | `86a2bb607a57cbd0072778745f7e2e5c4410f0f081491c03964ff93313ab0363` |
| `last_events__2025-09-22.parquet` | `10p-8rh2TMMf97RdcxP5dIJeycrzB-RT7` | `6fe8df3a5196a2ada1326a25e5e3d4f68ae057de888586e9785eb23d368f5322` |
| `match_snapshots__2025-09-22.parquet` | `1HIIPnwjiMYvYQ4OniT2aPgB6daMCCFs1` | `650c50fbeee3ca712cdc2753a54bdc9a57849754e43a5bf0d1f776942f5d837a` |
| `nested_fields__2025-09-22.part-0001.parquet` | `1NDlC4s4XMkT-K8D1hgsbxf0B1sCPXoFF` | `d6e691141e70503d1a4d6bd3ae5f5f02e1c0c9796a572805a73e51d34e32d6ac` |
| `nested_fields__2025-09-22.part-0002.parquet` | `1nA9IRiZ2SOjkOla3NLIG_1p2kZNveQZ5` | `e852f33a98b813dbacc9aceefe3f29048a7e391325e9d772257ac3e4f13baa90` |
| `odds_levels__2025-09-22.parquet` | `18HhHrS3eiWYE1ZUGEIDZU5m6gO19i-b1` | `82379a9fc30fb0b328d06b12115d8494b5a78d89ef253fd2fc98768c674d689e` |
| `opta_items__2025-09-22.parquet` | `1XjA17zbeXs23qy_hyFzW70m_LmtKTM2g` | `e9b539189d6ad9174f6b1f8e3cc4d061b66fd69ac4896dd8a38b32842bac5da2` |
| `pressure__2025-09-22.parquet` | `1ptMdSZ8vci34LRrCEaV-Pe5iKNOnTttt` | `9f1fed5cf772e09ccfcbe759e471b6735d7609f4f291d91a5172902728af983b` |
| `residual_payloads__2025-09-22.parquet` | `1oiEbOk-G8odYmQ6bQfvuy5sUNfRWYfmT` | `2417312e537151e4a4287b4ef5d43d33bbe78a25070e04784be6993bedd457c0` |
| `rolling_stats__2025-09-22.parquet` | `1pII_QIGO81FVkMqnPqp_ve4kD-NNiuwO` | `7c518e92cf68bbdd41af6ecbbbd551c02c31c41b5c59089b7b6172b0d6b68d13` |
| `score_periods__2025-09-22.parquet` | `1Ols_5IpOqQEUearHALkfhC-Sg-IGVdd3` | `fac5f8e6e5573ddd32ff1e444a84d70bd4464dd9d26f37e7301f4159597cf800` |
| `snapshot_duplicates__2025-09-22.parquet` | `1ChjtuHcU6oZfVozp6Zb5nedKXsw4GpLx` | `9cb9d215e73d4643d6915d7de1cd9aee60821a0f131a757c4e0491931b41daf4` |
| `snapshot_stats__2025-09-22.parquet` | `1ec_llQDHfLSAVR2wYzaevE2n4kr-CA0v` | `4efb4a8f7e011c437efe52a3c7623ac76daca8c6cd2e1b31da1fac6b946622a2` |
| `timers__2025-09-22.parquet` | `1D8fUfQFxdG0LLC2sZ8gfVP-NYDUWF4Wu` | `4fe630e51430d238f867fee4aede49b4f375a6778d2182e2048b3bbdd629352b` |

## 4. 2025-09-16 recertification

Codex imported the official checkpoint/manifest with real schema compatibility. Genuinely certified Codex days are preserved verbatim in the isolated checkpoint (`codex_checkpoint_verbatim` / `codex_certified_days_preserved`). The import **does not** blindly skip every date `< 2025-09-27`.

`2025-09-16.parquet` was PARTIAL in Codex and was explicitly placed on `recertify_queue`. The isolated E2E run then produced a **fresh** isolated `MASTER_PASS` (`preserved=False`) for 2025-09-16:

- Source sha256 `52f02f2f107b1f781b30dbdb2da2f72874720233ea3fa90099a1503f25ccc117`.
- All 9 official intra-file gates True: `READ_PASS`, `PRESERVATION_PASS`, `ROUNDTRIP_PASS`, `TRACEABILITY_PASS`, `NESTED_COMPLETE_PASS`, `QUERY_PASS`, `TEMPORAL_PASS`, `PARTITION_SIZE_PASS`, `ANTI_LEAKAGE_PASS`.
- `CROSS_FILE_RECONSTRUCTION_PASS=True`, `DRIVE_RESTORE_PASS=True` (13/13 products, see table above).
- Isolated product folder `1oL6WxvB017BfVH_B1dAjdJqv9jsTF57v`.
- Committed 2026-11-30 17:24:08 Europe/Rome.

Days 17–22, which Codex had marked as certified, were also recertified in this isolated `--days` window into a fresh isolated `MASTER_PASS` (`preserved=False`). Codex-preserved entries were replaced only in the isolated checkpoint (see `commit_day` and `test_commit_day_replaces_codex_preserved_with_isolated_pass`). Official Codex checkpoint/MASTER were not written.

## 5. Forced interruption + resume, and t442u clean-environment resume

### 5.1 SIGKILL mid-run

On 2026-11-30 17:44:03 Europe/Rome, runner pid `499408` (run2, work dir `/workspace/futodds-p0-resume-work`, checkout at 6458a99 then 31e5309) was SIGKILL'd mid `process_one` of 2025-09-18 (work dir ~23M, 9 files). Isolated lock at kill:

- status `ACTIVE`, `fencing_token=2`, `run_id=c3ec32e6080f418c81f2fabfa711668f`
- `heartbeat_at` 2026-11-30 17:39:11 Europe/Rome (`2026-11-30T16:39:11Z`)
- `expires_at` 2026-11-30 19:39:11 Europe/Rome (`2026-11-30T18:39:11Z`) — the 2h lease had **not** expired; expiry was not forged.
- Stale-heartbeat window (`STALE_HEARTBEAT_SECONDS=600`, requires an explicit `heartbeat_at`) became ready at 2026-11-30 17:49:11 Europe/Rome.

### 5.2 Clean-environment `--resume` (t442u)

Resume used **only** a fresh GitHub checkout of the branch plus Google Drive. Zero reliance on `/workspace/futodds/parquet_master_bench/` or prior Grok work-dir product caches.

| Fact | Value |
|---|---|
| Clean checkout | `/workspace/futodds-p0-resume-checkout-2` (`git clone --branch fix/parquet-master-p0-production --single-branch`) |
| Code SHA | `31e5309f95214fb32f62409cab05d689b4f9568a` |
| `PYTHONPATH` | `/workspace/futodds-p0-resume-checkout-2/src` |
| Work dir | `/workspace/futodds-p0-resume-work-2`, empty at start |
| Checkpoint source | Drive hydrate of isolated `MASTER_CHECKPOINT.json` `1pIJDf89yoDEXZQYe_sZVdoT_Wi_nZ_63` via `--resume` / `_hydrate_checkpoint_from_drive()` |
| Originals source | Drive archive `1PB_vaUp7q_vo11BU9YxO1OoW7xzEBvna` via DownloadFile only |
| Bench / prior e2e caches used? | No |
| Started | 2026-11-30 17:49:27 Europe/Rome, runner pid `515212` |
| Lock acquired | stale-heartbeat resume: `fencing_token` **3**, `run_id=374c3683469c4ee38417024bb97e280e`, `stolen_from.fencing_token=2` / `run_id=c3ec32e6080f418c81f2fabfa711668f` (expiry was still in the future; not forged) |
| Already-certified isolated days | 2025-09-16 skipped (already isolated `MASTER_PASS`); 17–22 recertified in this run |
| Finished | 2026-11-30 19:02:24 Europe/Rome; `errors: []`; isolated lock released |

## 6. Concurrent double-run (second instance fail-closed)

During run1, a second process `GROK_PARQUET_MASTER_CHALLENGER` attempted to acquire the same isolated lock while it was ACTIVE and non-expired.

- Challenger window: 2026-11-30 17:14:37–17:14:38 Europe/Rome.
- Remote lock then: `ACTIVE`, owner `GROK_PARQUET_MASTER`, `run_id=e1f65ca7c2ba418ea810c3dc0bd4e772`, `fencing_token=1`, `expires_at` 2026-11-30 19:14:23 Europe/Rome.
- Result: **FAIL_CLOSED** with `TakeoverRefused`: *refusing to touch active non-expired lock at MASTER_LOCK.json ... authorize_takeover=False*.
- Unit coverage: `test_distributed_lock_on_in_memory_drive_rejects_second_holder`, `test_second_runner_is_rejected_while_lock_is_held`, `test_active_non_expired_codex_lock_is_not_touched_even_with_authorization`.

## 7. Mapping of the 10 ChatGPT P0 points

### P0-1 — `checkpoint.py`: refuse `MASTER_PASS` unless all 9 intra-file gates AND `CROSS_FILE_RECONSTRUCTION_PASS` AND `DRIVE_RESTORE_PASS` are explicitly present and True

- **Code:** `src/futodds/parquet_master/checkpoint.py` — `assert_positive_evidence()` (line 90), `commit_day()` (line 385). Missing/`None` is fail-closed. Intra-file names live in `config.INTRA_GATES`; cross-file and restore gates are `CROSS_FILE_RECONSTRUCTION_PASS` and `DRIVE_RESTORE_PASS`.
- **Tests:** `test_commit_day_refuses_master_pass_without_restore_or_cross_file`, `test_commit_day_records_master_pass_with_full_evidence`, `test_all_ten_official_gates_pass_on_synthetic_day`, `test_hard_all_official_gates_named_and_pass`.
- **Evidence:** Isolated checkpoint `1pIJDf89yoDEXZQYe_sZVdoT_Wi_nZ_63` records all 7 days as `MASTER_PASS` with intra-file all True, CROSS=True, DRIVE=True, and per-product SHA-256.

### P0-2 — `lock.py`: real distributed Drive lock

- **Code:** `src/futodds/parquet_master/lock.py` — `acquire()` (288), `heartbeat()` (387, every 60s), `assert_fence()` (409). Fields: `run_id`, monotonic `fencing_token`, host/PID, lease TTL, post-write read-back, duplicate `MASTER_LOCK.json` detection. Unreadable/corrupt JSON, missing required fields, or invalid/unparseable expiry raise `LockCorruptError` (never treated as expired). `STALE_HEARTBEAT_SECONDS=600` applies only when an explicit `heartbeat_at` is older than 10 minutes, so a live official Codex lock that omits `heartbeat_at` cannot be stolen.
- **Tests:** `test_unreadable_lock_is_corrupt_and_blocks_acquisition`, `test_invalid_expiry_is_corrupt_not_expired`, `test_missing_required_lock_fields_are_corrupt`, `test_authorized_takeover_of_expired_lock_increments_fencing_token`, `test_distributed_lock_on_in_memory_drive_rejects_second_holder`, `test_stale_heartbeat_is_treated_as_expired_and_can_be_acquired`, `test_active_non_expired_codex_lock_is_not_touched_even_with_authorization`, `test_hard_fail_closed_lock_guard_refuses_live_codex_lock`.
- **Evidence:** Isolated lock `165AMW25ARs5zy3yk07uJSIwSvN6w6uc0` — token 1 (run1, dual-instance rejected), token 2 (run2, SIGKILL'd), token 3 (t442u stale-heartbeat resume), then `RELEASED` at 2026-11-30 19:02:03 Europe/Rome. Every commit validated `assert_fence()` against the remote lock.

### P0-3 — Production `GoogleDriveStore` (no silent LocalDir fallback)

- **Code:** `src/futodds/parquet_master/drive.py` — `GoogleDriveStore` (441), `GoogleApiBackend`, `ConnectorBridgeBackend` (378). Resumable upload, MD5/SHA-256, folder create, listing, re-download restore, batched `upload_and_verify_products`. `LocalDirBackend` / `LocalDirStore` are unit-test only; production CLI refuses a silent LocalDir fallback.
- **Tests:** `test_google_drive_store_upload_and_verify_products`, `test_sha256_restore_mismatch_is_fail_closed`, `test_archive_runner_on_in_memory_drive_two_days`.
- **Evidence:** All 107 isolated product uploads + remote SHA-256 restores in §3 used `GoogleDriveStore` against the isolated root. No LocalDir production path.

### P0-4 — Autonomous CLI `run` / `run-archive`

- **Code:** `src/futodds/parquet_master/cli.py` and `runner.py`. Commands: discovery of originals, Codex import, 2025-09-16 recertification queue, distributed lock + heartbeat, adaptive workers, overlapped I/O, all 10 gates, chronological commit, `--resume`. `--authorize-takeover` is fail-closed on real Codex folders. `--isolated-root-folder-id` selects the isolated E2E root.
- **Tests:** `test_cli_resume_imports_codex_and_lists_recertify_queue`, `test_archive_runner_on_in_memory_drive_two_days`, `test_resume_hydrates_remote_isolated_checkpoint_and_skips_completed_day`, `test_isolated_selected_days_recertify_codex_preserved_until_local_pass`.
- **Evidence:** Run3 command used `--isolated-root-folder-id 1zOOAQOhglXhX8YNJgaDc109IV6eArL-X --originals-folder-id 1PB_vaUp7q_vo11BU9YxO1OoW7xzEBvna --days 2025-09-16.parquet,…,2025-09-22.parquet --workers 2 --import-codex … --resume` and completed 16–22 with `errors: []`.

### P0-5 — Codex checkpoint import; never blindly skip all dates `< 2025-09-27`; queue 2025-09-16

- **Code:** `checkpoint.import_codex_state()` (283), `recertify_queue()` (218), `runner._import_codex_if_needed()` (202). Certified Codex days are preserved verbatim; `2025-09-16.parquet` is queued for full recertification; target remains 437/437.
- **Tests:** `test_import_codex_checkpoint_preserves_standard_days_and_queues_09_16`, `test_cli_resume_imports_codex_and_lists_recertify_queue`.
- **Evidence:** Isolated checkpoint still carries `codex_certified_days_preserved` and `recertify_queue: ["2025-09-16.parquet"]` from import, and §4 shows 2025-09-16 recertified to a fresh isolated `MASTER_PASS`. Codex 23–26 remain preserved in the isolated import snapshot and were outside this `--days` window.

### P0-6 — `workers.py`: real process pool, adaptive 4/2/1, suspend when unsafe

- **Code:** `src/futodds/parquet_master/workers.py` — `plan_workers()` (82) and a real `ProcessPoolExecutor` (`_ensure_executor`, line 164). Adaptive up to 4, down to 2 or 1. If RAM or free disk is below the safe minimum for even 1 worker, it **suspends** (`workers=0`, `suspended=True`) rather than forcing 1.
- **Tests:** `test_plan_workers_keeps_four_when_ram_is_comfortable`, `test_plan_workers_scales_to_two_under_memory_pressure`, `test_plan_workers_suspends_when_even_one_worker_is_unsafe`, `test_plan_workers_suspends_when_disk_is_too_low`, `test_plan_workers_never_exceeds_four`, `test_hard_adaptive_scaling_ladder_under_simulated_pressure`.
- **Evidence:** Run3 plan logged `workers=2`, `reason=target-fits`, `suspended=false` (available RAM ~6.5 GiB, free disk ~92 GiB). The worker PIDs `515922` / `515923` were real child processes of runner `515212`.

### P0-7 — Wire `CROSS_FILE_RECONSTRUCTION_PASS` into the production commit path

- **Code:** `gates.py` (cross-file reconstruction), `promote.py` (mandatory before promotion), `checkpoint.assert_positive_evidence()` / `commit_day()` — `MASTER_PASS` cannot be recorded if CROSS is missing or False.
- **Tests:** `test_cross_file_reconstruction_pass_on_shared_event`, `test_commit_day_refuses_master_pass_without_restore_or_cross_file`.
- **Evidence:** All 7 isolated days have `CROSS_FILE_RECONSTRUCTION_PASS=True` in the remote checkpoint.

### P0-8 — Isolated E2E on ≥7 consecutive original Parquets

- **Code:** isolated CLI path above. Evidence lives in this document and the isolated Drive folder.
- **Tests:** unit/hard coverage listed in P0-1..7 plus live Drive E2E (not simulated).
- **Evidence:** §3 (upload + remote SHA-256 for all 7 days), §5 (SIGKILL + t442u clean-env resume), §6 (concurrent second instance fail-closed). Isolated lock released afterwards. Official Codex MASTER/lock untouched.

### P0-9 — Compatibility with the real Codex checkpoint/manifest schema

- **Code:** `import_codex_state()` preserves Codex fields (`codex_checkpoint_verbatim`, `codex_fields`, certified days 17–26 as imported). Isolated `--days` recertifies Codex-preserved days into a fresh isolated pass without dropping Codex fields. `commit_day` only treats a *non-preserved isolated* `MASTER_PASS` as idempotent.
- **Tests:** `test_import_codex_checkpoint_preserves_standard_days_and_queues_09_16`, `test_isolated_selected_days_recertify_codex_preserved_until_local_pass`, `test_commit_day_replaces_codex_preserved_with_isolated_pass`.
- **Evidence:** Isolated checkpoint keys include `codex_certified_days_preserved`, `codex_checkpoint_verbatim`, `codex_fields`, `last_codex_certified_day`. After this run, 16–22 are isolated `MASTER_PASS` (`preserved=False`); Codex days 23–26 remain preserved in the import snapshot.

### P0-10 — Versioned auto-resume routine

- **Code / docs:** `docs/routines/PARQUET_MASTER_AUTO_RESUME_ROUTINE.md`, `scripts/parquet_master_resume_watchdog.sh`.
- **Tests:** `test_resume_hydrates_remote_isolated_checkpoint_and_skips_completed_day`, `test_stale_heartbeat_is_treated_as_expired_and_can_be_acquired`, plus this E2E resume.
- **Evidence:** The t442u resume in §5 exercised `_hydrate_checkpoint_from_drive()` and stale-heartbeat acquire from a clean checkout.

## 8. What this E2E did *not* do

- Did not merge PR #16 (left OPEN).
- Did not write to Codex MASTER, Codex `MASTER_LOCK.json`, Codex `MASTER_CHECKPOINT.json`, `LOSSLESS_PRODUCTS`, or original Parquets.
- Did not suspend Codex or touch BETWATCH.

## 9. Provenance commits (P0 branch, before the evidence-doc commit)

- `da7080a` — close all 10 P0 findings
- `4509bfe` — batch connector-bridge product restore + real ProcessPoolExecutor submit
- `fa63c53` — write Drive JSON temps under the workspace bridge dir
- `6458a99` — hydrate isolated checkpoint from Drive on `--resume`; isolated `--days` recertifies Codex-preserved days unless this isolated run already recorded a fresh MASTER_PASS
- `31e5309` — allow isolated recertify of Codex-preserved days in `commit_day`; stale-heartbeat resume (`STALE_HEARTBEAT_SECONDS=600`, explicit `heartbeat_at` only)
- `e8926d0` — merge `origin/main` `b1b3763` (PR #17 Benchmark V2 + PR #18 catalog batch 2)

## 10. Drive copy of this document

Raw `text/markdown` (not a Google Doc; `convertToGoogleFormat=false`) in the isolated root: file id `1NZpNpDTT0QMUfLNyUn383TzrQZQFC4Ry` ([open](https://drive.google.com/file/d/1NZpNpDTT0QMUfLNyUn383TzrQZQFC4Ry/view)). After this section was added, the same id was overwritten in place so the Drive bytes match the git copy.
