# 290 — Reliability Diagram (Calibration Curve) with Expected Calibration Error

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{For } M \text{ bins } B_m=\{i:\, \hat p_i \in (\tfrac{m-1}{M},\tfrac{m}{M}]\}:\quad \mathrm{acc}(B_m)=\frac{1}{|B_m|}\sum_{i\in B_m} y_i,\quad \mathrm{conf}(B_m)=\frac{1}{|B_m|}\sum_{i\in B_m}\hat p_i,\quad \mathrm{ECE}=\sum_{m=1}^{M}\frac{|B_m|}{N}\,\bigl|\mathrm{acc}(B_m)-\mathrm{conf}(B_m)\bigr|
$$

## Derivation

Let (\hat p_i, y_i), i=1..N, be predicted probabilities for a binary event and outcomes y_i\in\{0,1\}. Perfect calibration means \Pr(Y=1\mid \hat P=p)=p for all p. Partitioning [0,1] into M equal-width intervals and replacing the conditional expectation by its empirical bin average gives \mathrm{acc}(B_m)\approx\mathrm{conf}(B_m) under calibration. The reliability diagram plots \mathrm{acc}(B_m) against \mathrm{conf}(B_m) for each non-empty bin; the diagonal is the calibration identity. ECE is the weighted L1 deviation of the diagram from the diagonal, a discrete approximation of E_{\hat P}\bigl|\Pr(Y=1\mid\hat P)-\hat P\bigr|. Weighting by |B_m|/N makes ECE the expectation of the bin-level miscalibration under the empirical distribution of \hat P. Binning bias: the bin-averaged estimate of the conditional expectation is consistent as N\to\infty for fixed M, but for finite N the within-bin variance of \hat p contributes a systematic term that makes ECE biased upward when M is large relative to N.

## Variables

```json
[
  {
    "name": "N",
    "meaning": "number of forecast-outcome pairs",
    "unit": "count (dimensionless)"
  },
  {
    "name": "\\hat p_i",
    "meaning": "predicted probability of the event for case i",
    "unit": "probability (dimensionless, in [0,1])"
  },
  {
    "name": "y_i",
    "meaning": "observed binary outcome for case i",
    "unit": "indicator in {0,1}"
  },
  {
    "name": "M",
    "meaning": "number of equal-width bins",
    "unit": "count"
  },
  {
    "name": "B_m",
    "meaning": "set of indices falling in bin m",
    "unit": "set of integers"
  },
  {
    "name": "acc(B_m)",
    "meaning": "observed event frequency in bin m",
    "unit": "probability (dimensionless)"
  },
  {
    "name": "conf(B_m)",
    "meaning": "mean predicted probability in bin m",
    "unit": "probability (dimensionless)"
  },
  {
    "name": "ECE",
    "meaning": "expected calibration error, weighted mean absolute bin gap",
    "unit": "probability (dimensionless)"
  }
]
```

## Theoretical algorithm

- 1. Collect the N pairs (\hat p_i, y_i) from forecasts whose outcomes are fully resolved.
- 2. Choose the binning scheme and M; if using quantile bins, compute the cut-points as empirical quantiles of \hat p.
- 3. Assign each index i to its bin B_m according to \hat p_i.
- 4. For each non-empty bin compute |B_m|, acc(B_m) and conf(B_m).
- 5. Compute pointwise intervals for acc(B_m), for example Wilson intervals with level 1-\alpha.
- 6. Plot acc(B_m) against conf(B_m) with the diagonal as reference; mark bin sizes or histogram of \hat p underneath.
- 7. Compute ECE as the |B_m|/N-weighted sum of absolute gaps.
- 8. Optionally compute a significance statement: under calibration the standardised gap z_m=(acc-conf)/\sqrt{conf(1-conf)/|B_m|} is approximately N(0,1).

## Numeric examples

```json
[
  {
    "setup": "N=1000 forecasts, M=5 equal-width bins, bin counts |B_1..5| = 200, 200, 200, 200, 200.",
    "steps": "Bin 3 (p in (0.4,0.6]): conf=0.52, observed acc=0.45, gap=0.07. Bin 5 (p in (0.8,1.0]): conf=0.90, acc=0.93, gap=0.03. Remaining gaps 0.02, 0.01, 0.04. ECE = (200/1000)(0.02+0.03+0.07+0.01+0.04) = 0.2·0.17 = 0.034.",
    "expected": "ECE ≈ 0.034; the diagram shows a mild over-prediction in the 0.4–0.6 range; overall miscalibration is small but bin 3 gap of 0.07 with SE ≈ sqrt(0.52·0.48/200)≈0.035 is about 2 SE, borderline significant."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Well-Calibrated Probabilities Using Logarithmic Scoring", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Thorsten Joachims", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.5555/1102351.1102426", "doi": "10.5555/1102351.1102426", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Simple Generalization of the Area Under the ROC Curve for Multiple Class Classification Problems", "doi": "", "status": "pending_verification"}
- {"title": "Chang-Tsun Li", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TPAMI.2013.126", "doi": "10.1109/TPAMI.2013.126", "status": "pending_verification"}
- {"title": "Probabilistic Forecasting", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, T., & Raftery, A.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/106186007X224840", "doi": "10.1198/106186007X224840", "status": "pending_verification"}
- {"title": "Predicting Good Probabilities with Supervised Learning", "authors": "Niculescu-Mizil, A.; Caruana, R.", "year": 2005, "doi": "10.1145/1102351.1102430", "url": "https://doi.org/10.1145/1102351.1102430", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Measuring Calibration in Deep Learning", "authors": "Nixon, J.; Dusenberry, M.W.; Zhang, L.; Jerfel, G.; Tran, D.", "year": 2019, "doi": "", "url": "https://arxiv.org/abs/1904.01685", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "A New Vector Partition of the Probability Score", "authors": "Murphy, A.H.", "year": 1973, "doi": "10.1175/1520-0450(1973)012", "url": "https://doi.org/10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Beyond temperature scaling: Obtaining well-calibrated multiclass probabilities with Dirichlet calibration", "authors": "Kull, M.; Perello-Nieto, M.; Kängsepp, M.; Silva Filho, T.; Song, H.; Flach, P.", "year": 2019, "doi": "", "url": "https://arxiv.org/abs/1910.12656", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Probabilistic forecasting", "authors": "Gneiting, T.; Katzfuss, M.", "year": 2014, "doi": "10.1146/annurev-statistics-062713-085831", "url": "https://doi.org/10.1146/annurev-statistics-062713-085831", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Wilson score interval for a binomial proportion", "authors": "Wilson, E.B.", "year": 1927, "doi": "10.1080/01621459.1927.10502953", "url": "https://doi.org/10.1080/01621459.1927.10502953", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{For } M \\text{ bins } B_m=\\{i:\\, \\hat p_i \\in (\\tfrac{m-1}{M},\\tfrac{m}{M}]\\}:\\quad \\mathrm{acc}(B_m)=\\frac{1}{|B_m|}\\sum_{i\\in B_m} y_i,\\quad \\mathrm{conf}(B_m)=\\frac{1}{|B_m|}\\sum_{i\\in B_m}\\hat p_i,\\quad \\mathrm{ECE}=\\sum_{m=1}^{M}\\frac{|B_m|}{N}\\,\\bigl|\\mathrm{acc}(B_m)-\\mathrm{conf}(B_m)\\bigr|",
    "formula_name": "Reliability Diagram (Calibration Curve) with Expected Calibration Error"
  }
]
```

## Divergences

```json
[
  {
    "field": "equation",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\text{ece}=sum_{m=1}^{m}frac{|b_m|}{n}|\\bar{y}_{b_m}-\\bar{p}_{b_m}|",
      "anthropic/claude-haiku-5.5": "\\text{for}m\\text{bins}b_m=\\{i:\\\\hatp_i\\in(\\tfrac{m-1}{m}\\tfrac{m}{m}]\\}:\\quad\\mathrm{acc}(b_m)=frac{1}{|b_m|}sum_{i\\inb_m}y_i\\quad\\mathrm{conf}(b_m)=frac{1}{|b_m|}sum_{i\\inb_m}\\hatp_i\\quad\\mathrm{ece}=sum_{m=1}^{m}frac{|b_m|}{n}\\\\bigl|\\mathrm{acc}(b_m)-\\mathrm{conf}(b_m)\\bigr|"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "bar_p_bm",
        "bar_y_bm",
        "m",
        "n",
        "p_i",
        "y_i",
        "|b_m|"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hatp_i",
        "acc(b_m)",
        "b_m",
        "conf(b_m)",
        "ece",
        "m",
        "n",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/tpami.2013.126",
        "10.1198/106186007x224840",
        "10.5555/1102351.1102426",
        "asimplegeneralizationoftheareaundertheroccurveformultipleclassclassificationproblems",
        "authors",
        "chang-tsunli",
        "doi",
        "gneitingt.&rafterya.e.",
        "probabilisticforecasting",
        "thorstenjoachims",
        "title",
        "url",
        "well-calibratedprobabilitiesusinglogarithmicscoring",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/01621459.1927.10502953",
        "10.1145/1102351.1102430",
        "10.1146/annurev-statistics-062713-085831",
        "10.1175/1520-0450(1973)012<0595:anvpot>2.0.co2",
        "beyondtemperaturescaling:obtainingwell-calibratedmulticlassprobabilitieswithdirichletcalibration",
        "measuringcalibrationindeeplearning"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "ECE = 0.10. The model is slightly overconfident in Bin 2 (predicted 0.7, actual 1.0) and underconfident in Bin 1 (predicted 0.3, actual 0.5).",
      "anthropic/claude-haiku-5.5": "ECE ≈ 0.034; the diagram shows a mild over-prediction in the 0.4–0.6 range; overall miscalibration is small but bin 3 gap of 0.07 with SE ≈ sqrt(0.52·0.48/200)≈0.035 is about 2 SE, borderline significant."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

