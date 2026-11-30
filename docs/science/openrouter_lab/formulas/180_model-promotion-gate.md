# 180 — Model Promotion Gate

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\text{Promote } M_{c} \text{ iff } \Big[\Delta\hat{\mathcal{L}}(M_c,M_p)=\hat{\mathcal{L}}(M_p)-\hat{\mathcal{L}}(M_c)\ge \delta\Big]\wedge\Big[\,\mathrm{LCB}_{1-\alpha}\big(\Delta\hat{\mathcal{L}}\big)>0\,\Big]\wedge\Big[\,\forall k:\ \mathrm{Cal}_k(M_c)\le \tau_k\,\Big]
$$

## Derivation

Let \ell_i(M) be the per-observation loss (e.g. log-loss or Brier score) on a held-out evaluation sample i=1,\dots,n. Define the paired loss difference d_i=\ell_i(M_p)-\ell_i(M_c). Under i.i.d. (or weakly dependent, mixing) sampling, the sample mean \bar d=\frac1n\sum_i d_i satisfies the CLT: \sqrt{n}(\bar d-\mu_d)/\sigma_d\Rightarrow\mathcal N(0,1), with \sigma_d^2 estimated by \hat\sigma_d^2=\frac{1}{n-1}\sum(d_i-\bar d)^2. A one-sided (1-\alpha) lower confidence bound is \mathrm{LCB}=\bar d - z_{1-\alpha}\hat\sigma_d/\sqrt n. Promotion requires the candidate to be superior by a materiality margin \delta (practical significance) and statistically distinguishable from zero (LCB>0). The calibration check is a separate necessary condition: a model with superior loss but miscalibrated probabilities is not promoted, since downstream decisions consume probabilities. The gate is the conjunction of these three independent checks, so the family-wise false-promotion rate is controlled by \alpha for the single pre-registered comparison.

## Variables

```json
[
  {
    "name": "M_c, M_p",
    "meaning": "candidate and incumbent (production) model",
    "unit": "dimensionless (model identifiers)"
  },
  {
    "name": "\\ell_i",
    "meaning": "per-observation loss on evaluation sample i",
    "unit": "nats (log-loss) or dimensionless (Brier)"
  },
  {
    "name": "n",
    "meaning": "number of paired held-out observations",
    "unit": "count"
  },
  {
    "name": "\\bar d, \\hat\\sigma_d",
    "meaning": "mean and sample std. of paired loss difference",
    "unit": "same as loss"
  },
  {
    "name": "\\delta",
    "meaning": "minimum practically relevant loss improvement",
    "unit": "same as loss"
  },
  {
    "name": "\\alpha",
    "meaning": "one-sided type-I error level",
    "unit": "dimensionless"
  },
  {
    "name": "\\mathrm{Cal}_k, \\tau_k",
    "meaning": "calibration statistic k (e.g. ECE) and its tolerance",
    "unit": "dimensionless probability"
  }
]
```

## Theoretical algorithm

- 1. Fix \alpha, \delta, \tau_k and the loss before observing candidate performance.
- 2. Compute paired losses \ell_i(M_c), \ell_i(M_p) on the same held-out sample.
- 3. Form d_i and estimate \bar d and \hat\sigma_d (block-based if dependence is present).
- 4. Compute LCB_{1-\alpha} = \bar d - z_{1-\alpha}\hat\sigma_d/\sqrt n.
- 5. Compute calibration statistics Cal_k(M_c) on the same sample.
- 6. Promote only if \bar d\ge\delta, LCB>0 and all Cal_k\le\tau_k; otherwise retain M_p and log the failing criterion.

## Numeric examples

```json
[
  {
    "setup": "n=2000 paired log-losses, \\bar d=0.012 nats, \\hat\\sigma_d=0.15, \\alpha=0.05, \\delta=0.005, ECE_c=0.018, \\tau=0.02.",
    "steps": "SE=0.15/\\sqrt{2000}=0.00335; LCB=0.012-1.645(0.00335)=0.0065>0; \\bar d=0.012\\ge0.005; ECE 0.018\\le0.02.",
    "expected": "All three conditions hold: promote M_c."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Ensemble Selection: A Survey", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Gomes, H. M., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.neucom.2018.02.095", "doi": "10.1016/j.neucom.2018.02.095", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Comparing Predictive Accuracy", "authors": "Diebold, F.X.; Mariano, R.S.", "year": 1995, "doi": "10.1080/07350015.1995.10524599", "url": "https://doi.org/10.1080/07350015.1995.10524599", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Test for Superior Predictive Ability", "authors": "Hansen, P.R.", "year": 2005, "doi": "10.1198/073500105000000063", "url": "https://doi.org/10.1198/073500105000000063", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On Calibration of Modern Neural Networks", "authors": "Guo, C.; Pleiss, G.; Sun, Y.; Weinberger, K.Q.", "year": 2017, "doi": "10.48550/arXiv.1706.04599", "url": "https://arxiv.org/abs/1706.04599", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Promote } M_{c} \\text{ iff } \\Big[\\Delta\\hat{\\mathcal{L}}(M_c,M_p)=\\hat{\\mathcal{L}}(M_p)-\\hat{\\mathcal{L}}(M_c)\\ge \\delta\\Big]\\wedge\\Big[\\,\\mathrm{LCB}_{1-\\alpha}\\big(\\Delta\\hat{\\mathcal{L}}\\big)>0\\,\\Big]\\wedge\\Big[\\,\\forall k:\\ \\mathrm{Cal}_k(M_c)\\le \\tau_k\\,\\Big]",
    "formula_name": "Model Promotion Gate"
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
      "qwen/qwen3.7-flash": "\\text{score}_i(t)=frac{sum_{k=1}^{t-1}w_k\\cdot\\mathbb{i}(\\hat{y}_{ik}=y_k)}{sum_{k=1}^{t-1}w_k+\\epsilon}-lambda\\cdot\\text{complexity}_i",
      "anthropic/claude-haiku-5.5": "\\text{promote}m_{c}\\text{iff}\\big[\\delta\\hat{\\mathcal{l}}(m_cm_p)=\\hat{\\mathcal{l}}(m_p)-\\hat{\\mathcal{l}}(m_c)\\ge\\delta\\big]\\wedge\\big[\\\\mathrm{lcb}_{1-\\alpha}\\big(\\delta\\hat{\\mathcal{l}}\\big)>0\\\\big]\\wedge\\big[\\\\forallk:\\\\mathrm{cal}_k(m_c)\\le\\tau_k\\\\big]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "i(*)",
        "lambda",
        "score_i(t)",
        "w_k",
        "β"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\bard\\hatsigma_d",
        "\\delta",
        "\\ell_i",
        "\\mathrm{cal}_k\\tau_k",
        "m_cm_p",
        "n"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.neucom.2018.02.095",
        "authors",
        "doi",
        "dynamicensembleselection:asurvey",
        "gomesh.m.etal.",
        "https://doi.org/10.1016/j.neucom.2018.02.095",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/07350015.1995.10524599",
        "10.1198/073500105000000063",
        "10.48550/arxiv.1706.04599"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Promotion Probability M1: 0.71, M2: 0.29",
      "anthropic/claude-haiku-5.5": "All three conditions hold: promote M_c."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

