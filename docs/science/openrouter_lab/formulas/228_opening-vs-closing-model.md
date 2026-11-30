# 228 — Opening-vs-Closing Model (opening-to-closing odds movement analysis)

- Family: `MATH_CALCULATION`
- Category: Analisi matematica delle quote
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Implied prob.:}\quad \hat p_{i,t} = \frac{1}{O_{i,t}}\cdot\frac{1}{\Lambda_t},\qquad \Lambda_t=\sum_{j}\frac{1}{O_{j,t}}\quad\text{(Shin/proportional normalisation)}\\
\text{Movement (log-odds):}\quad \Delta_i=\ln O_{i,\text{close}}-\ln O_{i,\text{open}}\\
\text{Opening-vs-closing efficiency gap:}\quad G_i=\hat p_{i,\text{close}}-\hat p_{i,\text{open}}\\
\text{Opening-to-closing regression:}\quad \hat p_{i,\text{close}}=\alpha+\beta\,\hat p_{i,\text{open}}+\varepsilon_i\\
\text{Calibration (Brier-type):}\quad \mathrm{BS}=\frac{1}{N}\sum_{n=1}^{N}\left(\hat p_{n,\text{close}}-y_n\right)^2
$$

## Derivation

Step 1. Decimal odds O define the bookmaker's implied probability q_i=1/O_i. Across m outcomes the overround is \Lambda=\sum_i q_i>1 (the margin).
Step 2. Proportional normalisation sets \hat p_i=q_i/\Lambda, enforcing \sum_i\hat p_i=1. The Shin (1993) model instead solves for an insider-proportion z such that the implied true probabilities satisfy \hat p_i = \frac{\sqrt{z^2+4(1-z)q_i^2/\Lambda}-z}{2(1-z)}, with z chosen so \sum\hat p_i=1; this corrects favourite–longshot bias.
Step 3. Taking the difference between closing and opening normalised probabilities isolates information arriving between the two price snapshots. Under a martingale-efficiency hypothesis E[\hat p_{\text{close}}\mid \mathcal F_{\text{open}}]=\hat p_{\text{open}} the expected gap G is zero; systematic non-zero G signals either informed flow (Kyle-type price discovery) or noise-trader bias.
Step 4. Linearising the close-on-open relation gives the regression above; efficiency corresponds to (\alpha,\beta)=(0,1). Deviation \beta>1 indicates overreaction to late information, \beta<1 underreaction.
Step 5. The Brier score quantifies calibration of closing prices against realised outcomes y_n\in\{0,1\}; comparing BS of opening vs closing measures whether late movement improved accuracy.

## Variables

```json
[
  {
    "name": "O_{i,t}",
    "meaning": "Decimal odds for outcome i at time t (open or close)",
    "unit": "dimensionless (decimal odds ≥1)"
  },
  {
    "name": "q_i",
    "meaning": "Raw implied probability 1/O_i",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\Lambda_t",
    "meaning": "Overround (book sum of implied probabilities)",
    "unit": "dimensionless, typically 1.02–1.12"
  },
  {
    "name": "\\hat p_{i,t}",
    "meaning": "Margin-free implied probability",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "\\Delta_i",
    "meaning": "Log-odds movement open→close",
    "unit": "dimensionless (natural-log units)"
  },
  {
    "name": "G_i",
    "meaning": "Opening-to-closing probability gap",
    "unit": "dimensionless in [−1,1]"
  },
  {
    "name": "\\alpha,\\beta",
    "meaning": "Intercept and slope of close-on-open regression",
    "unit": "dimensionless"
  },
  {
    "name": "y_n",
    "meaning": "Realised binary outcome of event n",
    "unit": "dimensionless {0,1}"
  },
  {
    "name": "N",
    "meaning": "Number of events in sample",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. For each event and each outcome, collect opening and closing decimal odds O_open and O_close.
- 2. Compute raw implied probabilities q=1/O for both snapshots.
- 3. Normalise each snapshot to margin-free \hat p using proportional or Shin normalisation (solve for z by root-finding when using Shin).
- 4. Compute movement measures Δ=ln O_close−ln O_open and gap G=\hat p_close−\hat p_open.
- 5. Estimate α,β in the regression \hat p_close = α + β \hat p_open + ε by least squares (or robust M-estimation).
- 6. Test H0:(α,β)=(0,1) with a Wald statistic W=(\hat θ−θ_0)^\top\hat V^{-1}(\hat θ−θ_0) ~ χ²_2 asymptotically.
- 7. For calibration, compute the Brier score of opening and closing \hat p against y and compare via paired difference with a Diebold–Mariano-type test.

## Numeric examples

```json
[
  {
    "setup": "Two-outcome event. Opening odds O_open=(2.00, 2.00); closing odds O_close=(1.80, 2.20). Overround check: at open q=(0.5,0.5), Λ_open=1.00 (no margin, illustrative).",
    "steps": "Proportional normalisation at close: q_close=(0.5556, 0.4545), Λ_close=1.0101, \\hat p_close=(0.5500, 0.4500). At open \\hat p_open=(0.5000, 0.5000). Gap G=(+0.0500, −0.0500). Log-odds movement Δ_1=ln1.80−ln2.00=−0.1054, Δ_2=ln2.20−ln2.00=+0.0953.",
    "expected": "Gap of +5 pp toward outcome 1 indicates late information favouring outcome 1; with a single event this is descriptive only. Across N events, a mean G significantly different from 0 (t-test) signals a non-zero opening-to-closing drift; a regression slope β near 1 with α near 0 supports efficiency."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Informational Efficiency in Sports Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Vulcano, G., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1287/mksc.1120.0749", "doi": "10.1287/mksc.1120.0749", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Economics of Football Betting", "doi": "", "status": "pending_verification"}
- {"title": "Garcia, B., & Tercero, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.socnet.2009.11.002", "doi": "10.1016/j.socnet.2009.11.002", "status": "pending_verification"}
- {"title": "Measuring the Favourite-Longshot Bias: Shin's Model Revisited / Insider Trading in Betting Markets", "authors": "Shin, H. S.", "year": 1993, "doi": "10.1111/j.1468-0297.1993.tb00733.x", "url": "https://doi.org/10.1111/j.1468-0297.1993.tb00733.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Efficiency of Betting Markets", "authors": "Sauer, R. D.", "year": 1998, "doi": "10.1257/jel.36.4.2051", "url": "https://doi.org/10.1257/jel.36.4.2051", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Forecasting with the Brier Score", "authors": "Brier, G. W.", "year": 1950, "doi": "10.1175/1520-0493(1950)078", "url": "https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEWW>2.0.CO;2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Price Discovery in Efficient Markets / Kyle's Model of Continuous Auctions", "authors": "Kyle, A. S.", "year": 1985, "doi": "10.2307/1913210", "url": "https://doi.org/10.2307/1913210", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Comparing Predictive Accuracy", "authors": "Diebold, F. X.; Mariano, R. S.", "year": 1995, "doi": "10.1080/07350015.1995.10524599", "url": "https://doi.org/10.1080/07350015.1995.10524599", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Testing the Efficiency of Betting Markets / Market Efficiency and the Favourite-Longshot Bias", "authors": "Cain, M.; Law, D.; Peel, D.", "year": 2000, "doi": "10.1111/1468-0084.00177", "url": "https://doi.org/10.1111/1468-0084.00177", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Implied prob.:}\\quad \\hat p_{i,t} = \\frac{1}{O_{i,t}}\\cdot\\frac{1}{\\Lambda_t},\\qquad \\Lambda_t=\\sum_{j}\\frac{1}{O_{j,t}}\\quad\\text{(Shin/proportional normalisation)}\\\\\n\\text{Movement (log-odds):}\\quad \\Delta_i=\\ln O_{i,\\text{close}}-\\ln O_{i,\\text{open}}\\\\\n\\text{Opening-vs-closing efficiency gap:}\\quad G_i=\\hat p_{i,\\text{close}}-\\hat p_{i,\\text{open}}\\\\\n\\text{Opening-to-closing regression:}\\quad \\hat p_{i,\\text{close}}=\\alpha+\\beta\\,\\hat p_{i,\\text{open}}+\\varepsilon_i\\\\\n\\text{Calibration (Brier-type):}\\quad \\mathrm{BS}=\\frac{1}{N}\\sum_{n=1}^{N}\\left(\\hat p_{n,\\text{close}}-y_n\\right)^2",
    "formula_name": "Opening-vs-Closing Model (opening-to-closing odds movement analysis)"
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
      "qwen/qwen3.7-flash": "\\delta_{\\text{drift}}=\\ln(frac{o_{\\text{close}}}{o_{\\text{open}}})=\\beta_0+\\beta_1\\cdoti_{\\text{volume}}+\\epsilon",
      "anthropic/claude-haiku-5.5": "\\text{impliedprob.:}\\quad\\hatp_{it}=frac{1}{o_{it}}\\cdotfrac{1}{lambda_t}\\qquadlambda_t=sum_{j}frac{1}{o_{jt}}\\quad\\text{(shin/proportionalnormalisation)}\\\\\\text{movement(log-odds):}\\quad\\delta_i=\\lno_{i\\text{close}}-\\lno_{i\\text{open}}\\\\\\text{opening-vs-closingefficiencygap:}\\quadg_i=\\hatp_{i\\text{close}}-\\hatp_{i\\text{open}}\\\\\\text{opening-to-closingregression:}\\quad\\hatp_{i\\text{close}}=\\alpha+\\beta\\\\hatp_{i\\text{open}}+\\varepsilon_i\\\\\\text{calibration(brier-type):}\\quad\\mathrm{bs}=frac{1}{n}sum_{n=1}^{n}(\\hatp_{n\\text{close}}-y_n)^2"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "epsilon",
        "i_volume",
        "o_close",
        "o_open"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha\\beta",
        "\\delta_i",
        "\\hatp_{it}",
        "g_i",
        "lambda_t",
        "n",
        "o_{it}",
        "q_i",
        "y_n"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.socnet.2009.11.002",
        "10.1287/mksc.1120.0749",
        "authors",
        "doi",
        "garciab.&tercerom.",
        "https://doi.org/10.1016/j.socnet.2009.11.002",
        "https://doi.org/10.1287/mksc.1120.0749",
        "informationalefficiencyinsportsbettingmarkets",
        "theeconomicsoffootballbetting",
        "title",
        "url",
        "vulcanog.etal.",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/07350015.1995.10524599",
        "10.1111/1468-0084.00177",
        "10.1111/j.1468-0297.1993.tb00733.x",
        "10.1175/1520-0493(1950)078<0001:vofeww>2.0.co2",
        "10.1257/jel.36.4.2051",
        "10.2307/1913210"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Observed drift (-0.105) is smaller than predicted positive drift (0.4) if beta was positive for backing. This suggests heavy lay-side pressure or correction.",
      "anthropic/claude-haiku-5.5": "Gap of +5 pp toward outcome 1 indicates late information favouring outcome 1; with a single event this is descriptive only. Across N events, a mean G significantly different from 0 (t-test) signals a non-zero opening-to-closing drift; a regression slope β near 1 with α near 0 supports efficiency."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

