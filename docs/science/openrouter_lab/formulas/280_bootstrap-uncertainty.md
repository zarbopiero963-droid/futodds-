# 280 — Bootstrap Uncertainty for Market-Implied Probabilities (Resampling Odds with Block Bootstrap and De-vig Correction)

- Family: `MATH_CALCULATION`
- Category: Incertezza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\begin{aligned}
&\text{Let }\{o_i^{(t)}\}_{t=1}^{T}\text{ be a time series of decimal odds for outcome }i.\\
&\text{Define devigging transform for snapshot }t:\quad \tilde p^{(m,t)}_i = \frac{1/o_i^{(t)}}{\sum_j 1/o_j^{(t)}}.\\
&\text{Generate B bootstrap resamples of the T snapshots with block size b (non-overlapping or moving-block): }\mathcal{I}_b^{(b')}\ (b'=1..B).\\
&\text{For bootstrap draw }b':\quad \tilde p^{*(b')}_i = \frac{1/\bar o^{*(b')}_i}{\sum_j 1/\bar o^{*(b')}_j},\\
&\text{where }\bar o^{*(b')}_i = \frac{1}{m}\sum_{t\in\mathcal{I}_b^{(b')}} o_i^{(t)} \text{ (average odds in resample)}.\\
&\text{Compute empirical distribution of }\tilde p^{*(b')}_i,\ b'=1..B.\\
&\text{Bootstrap standard error: }\mathrm{SE}_{\mathrm{boot}}(\tilde p_i)=\sqrt{\frac{1}{B-1}\sum_{b'=1}^B\left(\tilde p^{*(b')}_i-\overline{\tilde p^{*}_i}\right)^2}.\\
\end{aligned}
$$

## Derivation

\textbf{Theoretical justification and derivation:}\\
1) Goal: quantify sampling variability of the market-implied probabilities computed from observed odds over time, without relying on strong parametric assumptions. Bootstrap provides a nonparametric approximation to the sampling distribution by resampling observed snapshots.\\
2) Because odds time series often exhibit serial dependence (drift toward fair odds as news arrives), use block bootstrap (moving-block or stationary bootstrap) to preserve temporal dependence structure. Let observed snapshots t=1..T be taken at roughly regular intervals up to decision time.\\
3) For each bootstrap replicate b', draw indices forming a resampled series of length m (often m=T) by concatenating randomly chosen blocks of length b (or using stationary bootstrap with geometric block lengths). For each outcome i, compute summary statistic (here we choose average odds over the resampled snapshots) \bar o^{*(b')}_i. Convert averaged odds back into de-vigged probabilities via proportional inversion: \tilde p^{*(b')}_i = (1/\bar o^{*(b')}_i)/\sum_j(1/\bar o^{*(b')}_j). This transform is applied inside each replicate to account for nonlinear mapping from odds to probabilities.\\
4) The empirical distribution across B replicates approximates the sampling distribution of the de-vigged implied probabilities. Bootstrap standard errors, confidence intervals (percentile, BCa) and skewness/kurtosis may be computed.\\
5) The block size b trades bias and variance: larger blocks preserve dependence but increase variance of estimator; selection can follow data-driven methods (e.g., optimal block length selection by Politis & White 2004).

## Variables

```json
[
  {
    "name": "o_i^{(t)}",
    "meaning": "observed decimal odds for outcome i at time snapshot t",
    "unit": "dimensionless"
  },
  {
    "name": "T",
    "meaning": "number of observed snapshots (time points)",
    "unit": "count"
  },
  {
    "name": "b",
    "meaning": "block length in time units (number of snapshots) for block bootstrap",
    "unit": "count"
  },
  {
    "name": "B",
    "meaning": "number of bootstrap replicates",
    "unit": "count"
  },
  {
    "name": "\\mathcal{I}_b^{(b')}",
    "meaning": "index set of snapshots composing bootstrap replicate b' (possibly concatenated blocks)",
    "unit": "indices"
  },
  {
    "name": "\\bar o^{*(b')}_i",
    "meaning": "resampled-average odds for outcome i in replicate b'",
    "unit": "dimensionless"
  },
  {
    "name": "\\tilde p^{*(b')}_i",
    "meaning": "de-vigged implied probability computed from resampled-average odds in replicate b'",
    "unit": "probability"
  },
  {
    "name": "\\mathrm{SE}_{\\mathrm{boot}}(\\tilde p_i)",
    "meaning": "bootstrap-estimated standard error of implied probability for outcome i",
    "unit": "probability"
  }
]
```

## Theoretical algorithm

- 1. Collect time-ordered snapshots of decimal odds o_i^{(t)} for each outcome i and t=1..T until the analysis time.
- 2. Choose de-vigging transform: here use proportional inversion per snapshot (compute \tilde p^{(m,t)}_i) and choose summary statistic for resampling (average odds or average implied probabilities). Decide to average odds then invert to avoid inconsistent de-vigging across snapshots.
- 3. Choose bootstrap scheme: moving-block, non-overlapping block, or stationary bootstrap, and select block length b and number of replicates B.
- 4. For each bootstrap replicate b'=1..B: (a) draw blocks and form a resampled sequence of indices \mathcal{I}_b^{(b')} of length m; (b) compute \bar o^{*(b')}_i = (1/m)\sum_{t\in\mathcal{I}_b^{(b')}} o_i^{(t)}; (c) compute de-vigged implied probabilities \tilde p^{*(b')}_i = (1/\bar o^{*(b')}_i)/\sum_j (1/\bar o^{*(b')}_j).
- 5. From the B replicates obtain empirical distribution for each \tilde p_i. Compute SE, percentile intervals, BCa-adjusted intervals, and other summaries.
- 6. Optionally, compare bootstrap distribution with parametric alternatives (Dirichlet posterior from slot 279) to gauge model risk.

## Numeric examples

```json
[
  {
    "setup": "Suppose we observe T=12 pre-match snapshots (hourly) for a two-outcome market (K=2) with odds for outcome A: o_A = [2.10,2.05,2.00,1.95,2.00,2.05,2.00,2.10,2.20,2.15,2.05,2.00]; outcome B odds complement accordingly via market (observed separately). Choose B=2000 bootstrap replicates, block length b=3, resample length m=T.",
    "steps": "1) For each replicate, sample blocks of length 3 (moving-block stationary style) until m=12 indices collected. 2) For replicate b', compute \\bar o^{*(b')}_A, then compute 1/\\bar o^{*(b')}_A and analogous for B and normalize to de-vigged \\tilde p^{*(b')}_A. 3) After B replicates, compute empirical SE as sqrt(1/(B-1) sum (\\tilde p^{*(b')}_A - mean)^2).",
    "expected": "Given small variability in o_A (~2.00 ±0.1), the bootstrap SE for \\tilde p_A will be small. For instance, average odds \\bar o_A ≈2.048, so baseline implied p_A ≈1/2.048=0.488; de-vigging with B yields mean ≈0.49 with SE ≈0.01-0.02 depending on correlation structure. Bootstrap percentiles give 95% CI approximately [0.46,0.52]."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "An Introduction to the Bootstrap", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bradley Efron, Robert J. Tibshirani", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780429246593", "doi": "10.1201/9780429246593", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bootstrap Methods: Another Look at the Jackknife", "doi": "", "status": "pending_verification"}
- {"title": "Bradley Efron", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aos/1176344552", "doi": "10.1214/aos/1176344552", "status": "pending_verification"}
- {"title": "Automatic Block-Length Selection for the Dependent Bootstrap", "authors": "Dimitris N. Politis, Halbert White", "year": 2004, "doi": "10.1214/009053604000000314", "url": "https://doi.org/10.1214/009053604000000314", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bootstrap Methods for Time Series", "authors": "B. Politis, J. Romano, M. Wolf", "year": 1999, "doi": "10.1017/CBO9780511753135", "url": "https://doi.org/10.1017/CBO9780511753135", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Let }\\{o_i^{(t)}\\}_{t=1}^{T}\\text{ be a time series of decimal odds for outcome }i.\\\\\n&\\text{Define devigging transform for snapshot }t:\\quad \\tilde p^{(m,t)}_i = \\frac{1/o_i^{(t)}}{\\sum_j 1/o_j^{(t)}}.\\\\\n&\\text{Generate B bootstrap resamples of the T snapshots with block size b (non-overlapping or moving-block): }\\mathcal{I}_b^{(b')}\\ (b'=1..B).\\\\\n&\\text{For bootstrap draw }b':\\quad \\tilde p^{*(b')}_i = \\frac{1/\\bar o^{*(b')}_i}{\\sum_j 1/\\bar o^{*(b')}_j},\\\\\n&\\text{where }\\bar o^{*(b')}_i = \\frac{1}{m}\\sum_{t\\in\\mathcal{I}_b^{(b')}} o_i^{(t)} \\text{ (average odds in resample)}.\\\\\n&\\text{Compute empirical distribution of }\\tilde p^{*(b')}_i,\\ b'=1..B.\\\\\n&\\text{Bootstrap standard error: }\\mathrm{SE}_{\\mathrm{boot}}(\\tilde p_i)=\\sqrt{\\frac{1}{B-1}\\sum_{b'=1}^B\\left(\\tilde p^{*(b')}_i-\\overline{\\tilde p^{*}_i}\\right)^2}.\\\\\n\\end{aligned}",
    "formula_name": "Bootstrap Uncertainty for Market-Implied Probabilities (Resampling Odds with Block Bootstrap and De-vig Correction)"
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
      "qwen/qwen3.7-flash": "\\hat{\\theta}^*=t(\\mathbf{x}^*)\\quad\\mathbf{x}^*\\sim\\text{empiricalcdf}(\\mathbf{x})\\\\\\hat{f}_{\\hat{\\theta}}(t)=frac{1}{b}sum_{b=1}^{b}i(\\hat{\\theta}_b^*\\leqt)\\\\ci_{\\alpha}=[q_{\\alpha/2}(\\hat{f}_{\\hat{\\theta}})q_{1-\\alpha/2}(\\hat{f}_{\\hat{\\theta}})]",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{let}\\{o_i^{(t)}\\}_{t=1}^{t}\\text{beatimeseriesofdecimaloddsforoutcome}i.\\\\&\\text{definedeviggingtransformforsnapshot}t:\\quad\\tildep^{(mt)}_i=frac{1/o_i^{(t)}}{sum_j1/o_j^{(t)}}.\\\\&\\text{generatebbootstrapresamplesofthetsnapshotswithblocksizeb(non-overlappingormoving-block):}\\mathcal{i}_b^{(b')}\\(b'=1..b).\\\\&\\text{forbootstrapdraw}b':\\quad\\tildep^{*(b')}_i=frac{1/\\baro^{*(b')}_i}{sum_j1/\\baro^{*(b')}_j}\\\\&\\text{where}\\baro^{*(b')}_i=frac{1}{m}sum_{t\\in\\mathcal{i}_b^{(b')}}o_i^{(t)}\\text{(averageoddsinresample)}.\\\\&\\text{computeempiricaldistributionof}\\tildep^{*(b')}_i\\b'=1..b.\\\\&\\text{bootstrapstandarderror:}\\mathrm{se}_{\\mathrm{boot}}(\\tildep_i)=\\sqrt{frac{1}{b-1}sum_{b'=1}^b(\\tildep^{*(b')}_i-\\overline{\\tildep^{*}_i})^2}.\\\\\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\alpha",
        "\\hat{\\theta}",
        "\\hat{\\theta}_b^*",
        "b",
        "n"
      ],
      "openai/gpt-5-mini": [
        "\\baro^{*(b')}_i",
        "\\mathcal{i}_b^{(b')}",
        "\\mathrm{se}_{\\mathrm{boot}}(\\tildep_i)",
        "\\tildep^{*(b')}_i",
        "b",
        "o_i^{(t)}",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1201/9780429246593",
        "10.1214/aos/1176344552",
        "anintroductiontothebootstrap",
        "authors",
        "bootstrapmethods:anotherlookatthejackknife",
        "bradleyefron",
        "bradleyefronrobertj.tibshirani",
        "doi",
        "https://doi.org/10.1201/9780429246593",
        "https://doi.org/10.1214/aos/1176344552",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1017/cbo9780511753135",
        "10.1201/9780429246593",
        "10.1214/009053604000000314"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "With large B, the CI would center around 4. For illustration, if sorted estimates were [3.5, 4.0, 4.5, 5.0], the 95% CI might be [3.5, 5.0].",
      "openai/gpt-5-mini": "Given small variability in o_A (~2.00 ±0.1), the bootstrap SE for \\tilde p_A will be small. For instance, average odds \\bar o_A ≈2.048, so baseline implied p_A ≈1/2.048=0.488; de-vigging with B yields mean ≈0.49 with SE ≈0.01-0.02 depending on correlation structure. Bootstrap percentiles give 95% CI approximately [0.46,0.52]."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

