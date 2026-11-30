# OpenRouter theoretical drafts vs existing implementations

**Baseline:** `origin/main` commit [`ea3358c`](https://github.com/zarbopiero963-droid/futodds-/commit/ea3358c) (PR #21 official-docs sync, which sits on the PL-16 code fix `8b166fbc` / PR #19).  
**Updated:** 2026-11-30 21:36 CET (Europe/Rome).  
**This is a documentation comparison, not a scientific certification.**

## Honesty rules (read first)

- Every card in this laboratory is marked `NOT_SCIENTIFICALLY_VALIDATED` / `NOT_CERTIFIED`. Multi-AI agreement is **never** a mathematical proof and must not be used as a training or certification formula.
- Consultations were theory-only. No Python, tests, or datasets were sent to OpenRouter. Existing science code was read read-only; this stream does not edit `futodds.science` or the main registry.
- `scientifically_validated_oos` remains **NO**. `VERIFIED_INDEPENDENT` and `HARD PASS` on main mean mathematical agreement with an independent reference and/or a hard numerical test at `ea3358c`, not predictive certification.
- Automatic divergence flags in `docs/science/verification/DIVERGENCES.json` are heuristics (often notation, variable-name, or messy source-schema differences). They are not a claim that one model is correct.

## 1. What was compared

For each of the 511 catalog slots we compared:

1. **Formulas and derivations** drafted by the consulted models against the equation / assumptions recorded on main and, where a module was available in the `8b166fbc` snapshot, against the Python implementation on current main.
2. **Sources**: DOIs and citations on the main registry and in consultant cards. Format-valid DOIs were resolved via the Crossref Works API where the API was not rate-limited. Unresolved, rate-limited, or **mismatched** (DOI exists but points at a different work) citations are marked unverifiable.
3. **Divergences between models** on equation, variables, sources, numerical examples, and formula class.
4. **Edge cases and numerical stability** called out in code, independent tests, and (when present) consultant limitations.
5. **Theory vs implemented code** for IMPLEMENTED slots, especially Shin (220 / PB17), Zero-Inflated Poisson (slot 6), and the skewness / kurtosis wrappers in `futodds.science.descriptive`.
6. **Independent test results already on main** (`tests/scientific/test_independent_formula_verification.py`, `tests/science/test_markets_and_scoring.py`, `tests/science/test_batch2_unit.py`, and the registry `hard_test_state` / `math_equivalence_state` columns). Those tests were **not re-executed** in the original documentation pass; the FULL pytest suite is run after integrating `ea3358c`. Registry DOI lines below follow PR #21.

The 511 slot cards and 598 consultation records live under `docs/science/` in this PR and are the permanent GitHub evidence.

## 2. Official registry at ea3358c (do not confuse with this PR's draft lab registry)

Counts from [`MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv`](https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv) at `ea3358c`, consistent with `src/futodds/science/data/catalog_511.json` and `docs/catalog_511_status.json`:

| Field | Counts |
| --- | --- |
| `catalog_technical_status` | IMPLEMENTED 273, CATALOGUED 194, UNRESOLVED 44 |
| `math_equivalence_state` | VERIFIED_INDEPENDENT 122, SPEC_DOCUMENTED 151, NOT_YET_VERIFIED 194, UNRESOLVED 44, DISCREPANCY 0 |
| `overall_scientific_certification` | NOT_CERTIFIED 345, MATHEMATICALLY_VERIFIED_ONLY 98, UNRESOLVED 44, PROPRIETARY_LAB_UNVALIDATED 24 |
| `doi_or_standard_ref` | PENDING_LITERATURE_VERIFICATION 235, NONE_APPLICABLE 269, explicit `10.` DOI on 7 slots (Dixon–Coles, bivariate Poisson, Lambert ZIP, Shin, Štrumbelj, Brier ×2) |

## 3. Laboratory coverage (this PR)

- **511 / 511** slots have a markdown + JSON card. Certification state on every card: `NOT_SCIENTIFICALLY_VALIDATED`. All 44 UNRESOLVED slots are kept explicitly unidentified.
- Consultations used to build cards (parsed opinions, a slot may have several models): Qwen 548 opinions (Pass 1 + truncation-repair), Gemini 132, Haiku 132, GPT-5-mini 165, DeepSeek R1 130, Claude Sonnet 4.
- Pass 1 (Qwen, after truncation repair) is complete for all 511 slots. Pass 2 covered 428 unique slots split across GPT-5-mini, Gemini 2.5 Flash (reasoning off), and Haiku. Pass 3 DeepSeek R1 covered the planned UNRESOLVED, engine, and scientific batches (79 paid requests).
- **Known gaps (no further paid calls):**
  - Pass 3 DeepSeek batch AI09–AI10 ended `finish_reason=error` and parsed only AI09 (text cut mid-JSON). Pass 1 and Pass 2 already have complete AI09 and AI10 cards. Not re-billed.
  - Automatic Sonnet review started on UNRESOLVED slots 233–236 (complete, `finish=stop`) before the runner was stopped. Slots 237–238 were in flight at SIGTERM: no local response body; OpenRouter key usage shows an unmatched **$0.014354425** (see spend reconciliation). Slots 239–240 were never sent to Sonnet. Those slots still have Pass 1, Pass 2, and Pass 3 DeepSeek coverage.

## 4. PL-16 focus: Shin inversion (slots 220 and PB17)

### 4.1 Corrected implementation on main

`futodds.science.scoring.devig_shin` at `ea3358c` implements the standard inversion with **β = Σπ_j**, not Σπ_j²:

$$
p_i^{\mathrm{Shin}}=\frac{\sqrt{z^2+4(1-z)\pi_i^2/\beta}-z}{2(1-z)},\qquad \beta=\sum_j\pi_j,\qquad \pi_i=1/o_i,
$$

with $z\in[0,1)$ solved by bisection so that $\sum_i p_i=1$. Overround ≈ 0 falls back to multiplicative de-vig. If the gap at the interval ends has the same sign, the function returns `shin_fallback_multiplicative`. A tiny renormalization is applied for residual numerical error. See [`scoring.py`](https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/src/futodds/science/scoring.py) (`devig_shin`).

Registry rows 220 (No-Vig Model) and PB17 (Market Probability Engine):

- `math_equivalence_state`: **VERIFIED_INDEPENDENT**
- `hard_test_state`: **PASS**
- `real_data_test_state` / `predictive_oos_state`: **NOT_RUN**
- `doi_or_standard_ref`: **Shin 1993 `10.2307/2234240`** and **Štrumbelj 2014 `10.1016/j.ijforecast.2014.02.008`**, Crossref-verified on official main (PR #21). These official DOIs are recorded on the lab cards as official-registry sources; they do not certify the consultant rewrites.
- `known_limitations`: explicitly records the pre-fix bug (Σπ_j² in the discriminant) and the PL-16 correction.

Independent tests at `ea3358c` include `devig_shin` mass-to-one checks in `tests/science/test_markets_and_scoring.py` and a high-precision independent solver (`shin_probabilities_mpmath`) in `tests/scientific/independent_references.py`, used by `tests/scientific/test_independent_formula_verification.py`.

### 4.2 Official derivation note (updated on main in PR #21)

[`docs/science/derivations/shin.md`](https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/docs/science/derivations/shin.md) at `ea3358c` now states the corrected formula with $\beta=\sum_j\pi_j$, records the pre-fix $\sum_j\pi_j^2$ defect as historical only, and cites the official Crossref-verified Shin / Štrumbelj DOIs. This PR prefers that official file and does not overwrite it.

### 4.3 What the models actually drafted

| Source | What it wrote for 220 / PB17 |
| --- | --- |
| Card primary equation (220) | Multiplicative / proportional de-vig only: $P'_i=(1/O_i)/\sum_j(1/O_j)$. Consulted models: Qwen, Gemini. |
| Gemini 2.5 Flash (220 variants) | Listed a “Power Method **(Shin's Method)**”. That **conflates Shin inversion with the power method** ($p_i\propto \pi_i^c$). This is a conceptual error, not an equivalent formula. |
| Card primary equation (PB17) | Again proportional / additive normalization of raw implied probabilities. |
| DeepSeek R1 (PB17 variants) | Wrote a “Shin model” $\pi_i=(\sqrt{z^2+4(1-z)p_i}-z)/(2(1-z))$. This **omits $\pi_i^2/\beta$** and is not the corrected (or the standard Štrumbelj / Jullien–Salanié) inversion. |
| GPT-5-mini (PB17) | Drafted an unrelated “Bayesian exponential-tilt / information-weighted” engine. Not Shin, not the implemented market de-vig API. |
| Qwen (PB17) | Drafted Bayesian model averaging of hypotheses. Not the implemented `devig_*` symbols. |

**Conclusion for Shin:** the corrected code on main is **ahead of** most consultant drafts. Several drafts are multiplicative-only (which *is* independently verified on the same slots, and is the overround≈0 fallback). Others are wrong or off-topic. These drafts must **not** be copied back into `devig_shin`. Multi-AI agreement on the multiplicative formula is not a reason to drop Shin, and disagreement is not a reason to reopen the Σπ_j vs Σπ_j² fix.

Official literature DOIs (PR #21): Shin `10.2307/2234240`, Štrumbelj `10.1016/j.ijforecast.2014.02.008`. The consultant identifier `10.1016/j.ijforecast.2013.12.003` is **REJECTED_MISMATCHED_CITATION** (Crossref: Sestieri 2014 nowcasting comments) and is flagged on the lab cards, not treated as a source.

## 5. PL-16 focus: Zero-Inflated Poisson (slot 6)

### 5.1 Formula

Consultant primary equation (Gemini; Qwen is algebraically the same PMF, written with a $\delta_{y0}$ point mass):

$$
P(Y=k)=
\begin{cases}
\pi+(1-\pi)e^{-\lambda} & k=0\\
(1-\pi)\,e^{-\lambda}\lambda^k/k! & k>0
\end{cases}
$$

This matches `zero_inflated_poisson_pmf` and the registry domain statement at `ea3358c`. Mean / variance side-formulas on the Gemini card are the standard ZIP moments; they were not independently re-derived here.

### 5.2 Edge cases — code and official registry (aligned in PR #21)

`_validate_mixture_weight` on `ea3358c` uses explicit precedence:

1. **NaN** — do not raise; propagate NaN (same policy as λ).
2. **+inf** — raise `DistributionError`.
3. **−inf** — raise `DistributionError`.
4. Finite values outside $[0,1]$ — raise `DistributionError`.

Independent tests `test_zip_pi_neginf_raises`, `test_zip_pi_finite_out_of_domain_raises`, and `test_zip_pi_precedence_neginf_before_out_of_domain` in `tests/scientific/test_independent_formula_verification.py` encode that order. `math_equivalence_state` is VERIFIED_INDEPENDENT; `hard_test_state` is still **NOT_RUN** on the registry row.

The official registry `known_limitations` text for slot 6 at `ea3358c` now records that precedence (NaN is propagated; +inf raises; −inf raises; finite values outside $[0,1]$ raise) and describes the pre-fix ±inf bug as repaired. The official Lambert DOI is `10.2307/1269547`. The consultant identifier `10.2307/2532662` is **REJECTED_MISMATCHED_CITATION** (Thompson 1991 adaptive cluster sampling, not Lambert) and is flagged on the lab cards for slots 6 and 7.

### 5.3 Inter-model notes

Qwen and Gemini agree on the PMF and disagree on worked numerical examples (different $P(Y=0)$ figures because the examples are not the same input). That is not a PMF discrepancy. Some ZIP source lists are messy or wrong (see §7).

## 6. PL-16 focus: skewness and kurtosis

These helpers live in [`futodds.science.descriptive`](https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/src/futodds/science/descriptive.py) at `ea3358c`. They are not first-class named rows in the 511-slot registry (slot 48 maps `sample_mean` onto a “League Strength Model” label; there is no dedicated skewness / kurtosis slot). They were still compared because PR #19 changed their defaults.

- `skewness(..., bias=False)` by default — bias-corrected Fisher–Pearson $G_1$, matching `scipy.stats.skew(..., bias=False)`, **opposite** SciPy’s default `bias=True`.
- `kurtosis_excess(..., fisher=True, bias=False)` by default — bias-corrected *excess* kurtosis (Gaussian = 0).
- Non-finite observations are dropped; $n<3$ or zero variance returns NaN.

Independent test `test_skewness_and_kurtosis_match_scipy_conventions` checks the wrappers against both SciPy (with explicit `bias` / `fisher`) and a separate reference implementation, and asserts that the lab defaults **differ** from bare `scipy.stats.skew(x)` / `kurtosis(x)` (which use `bias=True`).

No OpenRouter draft should be used to flip those defaults.

## 7. Sources (verified vs unverifiable)

### 7.1 Official registry DOIs at ea3358c (Crossref, PR #21)

| Slot | Registry DOI | Crossref resolution | Status in this comparison |
| --- | --- | --- | --- |
| 3 Dixon–Coles | `10.1111/1467-9876.00065` | 1997, *JRSS Series C*, “Modelling Association Football Scores and Inefficiencies in the Football Betting Market” | **Format valid and bibliographic match** |
| 4 Bivariate Poisson | `10.1111/1467-9884.00366` | 2003, *JRSS Series D*, “Analysis of sports data by using bivariate Poisson models” | **Format valid and bibliographic match** |
| 281 / 282 Brier | `10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2` | 1950, *Monthly Weather Review*, “VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY” | **Format valid and bibliographic match** |
| 6 Zero-Inflated Poisson | `10.2307/1269547` | Lambert 1992 *Technometrics*, Crossref-verified in PR #21 | **Official, verified** |
| 220 / PB17 Shin | `10.2307/2234240` and `10.1016/j.ijforecast.2014.02.008` | Shin 1993 *Economic Journal*; Štrumbelj 2014 *IJF*; Crossref-verified in PR #21 | **Official, verified** |
| 235 other PENDING rows | PENDING_LITERATURE_VERIFICATION | Not a DOI | **Unverified** (kept explicit on official main and on lab cards) |
| 269 NONE_APPLICABLE rows | — | — | No DOI claimed |

A bibliographic match is **not** scientific validation of the FUTODDS implementation or of a consultant rewrite.

### 7.2 Consultant-cited DOIs checked in this batch

| DOI (as cited by a model) | Result | Treatment |
| --- | --- | --- |
| `10.2307/2532662` (appeared on ZIP lab source lists for slots 6 and 7) | Crossref: Thompson 1991 *Biometrics*, “Adaptive Cluster Sampling” — **not** Lambert 1992. Official Lambert DOI is `10.2307/1269547`. | **REJECTED_MISMATCHED_CITATION** (kept flagged, not used as a source) |
| `10.1016/j.ijforecast.2013.12.003` (attempted Štrumbelj identifier) | Crossref: Sestieri 2014 IJF nowcasting comments — **not** Štrumbelj 2014. Official Štrumbelj DOI is `10.1016/j.ijforecast.2014.02.008`. | **REJECTED_MISMATCHED_CITATION** (kept flagged, not used as a source) |
| `10.2307/2987626` | Crossref 404; doi.org 404 | **Unverifiable** |
| `10.1080/13504851.2018.1437171` | Crossref 404; doi.org 404 | **Unverifiable** |
| `10.1080/01621459.1992.10476214`, Shin Economic Journal identifiers, and several MLJ / JSTOR links | Crossref 429 (rate-limited) or doi.org 404 in this environment | **Not marked verified in this batch** |

Many card `verified_scientific_sources` entries are still `pending_verification` and some are schema junk (flattened JSON keys such as “title”, “authors”, “doi”). Those are **not** scientifically verified sources. Cards that list a DOI must not be read as “the DOI was checked.”

## 8. Divergences between models

`docs/science/verification/DIVERGENCES.json` records **429** slots with at least one heuristic divergence (1264 flagged `major`, 418 `minor`). By field: variables 421, sources 418, equation 406, numerical-example expected values 380, formula_class 57.

**How to read this:** the detector normalizes LaTeX lightly and then compares strings. Qwen writing $\pi_i=\frac{1/o_i}{\sum 1/o_j}$ and Gemini writing $p'_i=\frac{1/O_i}{\sum(1/O_j)}$ is often flagged `major` even when the mathematics is the same. Source-list flags are frequently dirty metadata, not competing literatures. Treat the 429-count as an upper bound on *textual* disagreement, not as 429 distinct mathematical errors.

**Substantive divergences worth keeping explicit:**

- **PB17 identity:** Qwen (BMA), GPT-5-mini (exponential tilt), and DeepSeek (normalized implied probabilities + a defective Shin variant) do not describe the same object. The implemented symbols are `devig_multiplicative`, `devig_shin`, and `overround`.
- **Shin vs power method** (Gemini on slot 220) and **Shin without $\pi_i^2/\beta$** (DeepSeek on PB17), as in §4.
- **UNRESOLVED slots 233–236 (Sonnet):** Sonnet labelled them `STILL_UNRESOLVED` and refused to invent an equation — consistent with the honesty rule. Other models sometimes proposed named formulas for unidentified slots; those proposals remain interpretation-only and are not certified.
- **ZIP / Poisson numeric examples** differ because the worked inputs differ, not because the PMF differs.
- Pass 3 did not automatically escalate the 429 heuristic flags to Sonnet (Sonnet was pre-queued on UNRESOLVED 233–240 only, then stopped). Hardest remaining identity questions (especially PB17) are documented here rather than re-billed.

## 9. Edge cases and numerical stability (theory vs code)

| Topic | Implemented behaviour at ea3358c | Consultant drafts |
| --- | --- | --- |
| Shin $z\to 1$ | Raises `ScoringError` if $1-z$ underflows; same-sign bracket gap → multiplicative fallback; residual mass renormalized | Rarely discussed; R1 formula is already algebraically incomplete |
| Shin fair book (overround ≈ 0) | Returns $z=0$ multiplicative probabilities | Multiplicative cards are consistent with this fallback only |
| ZIP π / λ NaN | Propagate NaN | Not generally specified |
| ZIP +inf / −inf / out-of-domain | Raise, in that order (official registry at ea3358c now matches the code) | Not generally specified in consultant drafts |
| Skewness / kurtosis short or constant samples | NaN for $n<3$ or zero variance | Not a dedicated 511-slot discussion |

## 10. Improvements vs existing implementations (honest list)

What this laboratory **does** add:

- Theoretical cards and consultation records for all 511 slots, including 194 CATALOGUED and 44 UNRESOLVED items that have no (or no complete) formula card on main.
- A permanent, cited comparison of consultant drafts against the **corrected** Shin, ZIP, and descriptive-stats code, including places where the drafts are weaker than the code.
- Cross-references to the official PR #21 updates: `shin.md` and slot 6 `known_limitations` on main now match the corrected code and record the official Crossref-verified DOIs. This PR does not overwrite those official files.
- Alternative de-vig / count-model variants recorded as variants, not as replacements.

What this laboratory **does not** add, and must not be used for:

- A better Shin formula than `devig_shin` at `ea3358c`. Several drafts are worse.
- A change to ZIP domain checks or to skewness / kurtosis defaults.
- Scientific validation, OOS certification, or a claim that consensus equals proof.
- Any edit to production science code (forbidden in this stream).

## 11. Independent test results (on main, not re-run here)

| Area | Evidence at ea3358c | This lab |
| --- | --- | --- |
| Shin 220 / PB17 | Registry HARD **PASS**, VERIFIED_INDEPENDENT; unit + independent mpmath reference tests in the paths cited in §4.1 | Not re-run |
| ZIP slot 6 | VERIFIED_INDEPENDENT; independent PMF + NaN / +inf / −inf / out-of-domain precedence tests; registry HARD still NOT_RUN | Not re-run |
| Skewness / kurtosis | `test_skewness_and_kurtosis_match_scipy_conventions` vs SciPy and a separate reference | Not re-run |
| This PR’s own tests | `tests/unit/test_openrouter_lab.py` and `tests/hard/test_openrouter_lab_hard.py` cover the documentation pipeline, BudgetGuard, parser, and completeness validator — not football-science certification | Run in this PR’s CI / local pytest |

## 12. Spend (local ledger vs OpenRouter; details in SPEND_RECONCILIATION)

Local BudgetGuard ledger after closing the interrupted Sonnet reservations: **spent $3.40292830**, reserved $0.00, hard cap $5.00, soft stop $4.60. OpenRouter `GET /api/v1/key` usage was **$3.402928295** (residual $0.000000005 from 8-decimal quantization of an unmatched in-flight charge).

| Model | Paid requests (local commits) | Local USD |
| --- | --- | --- |
| `qwen/qwen3.7-flash` | 265 | 0.18309935 |
| `google/gemini-2.5-flash` | 79 | 1.28666010 |
| `anthropic/claude-haiku-5.5` | 75 | 0.16785590 |
| `openai/gpt-5-mini` | 96 | 0.96865075 |
| `deepseek/deepseek-r1-0528` | 79 | 0.68834977 |
| `anthropic/claude-sonnet-5.5` | 4 committed + 1 unattributed in-flight (no local body) | 0.09395800 + 0.01435443 = 0.10831243 |
| **Total** | **598 committed + unmatched OR delta** | **3.40292830** |

Per-request official generation stats, complete / truncated / reworked counts, and mismatch flags are in `docs/science/consultations/SPEND_RECONCILIATION.md`.

Card, consultation, official-registry, and spend-reconciliation links were re-checked after the rebase onto `ea3358c`. See [`docs/science/consultations/LINK_AUDIT.md`](consultations/LINK_AUDIT.md). Unverified sources and the unattributed in-flight Sonnet charge remain explicitly marked. Wrong consultant DOIs are flagged `REJECTED_MISMATCHED_CITATION`. AI-generated formulas were not adopted into official code or the official registry. The 44 UNRESOLVED slots stay unresolved.

## 13. GitHub pointers

- Baseline commit: https://github.com/zarbopiero963-droid/futodds-/commit/ea3358c
- Corrected Shin implementation: https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/src/futodds/science/scoring.py
- ZIP implementation: https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/src/futodds/science/distributions.py
- Skewness / kurtosis: https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/src/futodds/science/descriptive.py
- Main registry: https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv
- Official Shin derivation note (PR #21): https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/docs/science/derivations/shin.md
- Independent verification tests: https://github.com/zarbopiero963-droid/futodds-/blob/ea3358c/tests/scientific/test_independent_formula_verification.py
- Cards, consultations, this file, and spend reconciliation: this PR, branch `feat/openrouter-scientific-lab-511-docs` (URL filled when the PR is opened).
