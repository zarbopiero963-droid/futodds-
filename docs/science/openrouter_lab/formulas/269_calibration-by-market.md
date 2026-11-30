# 269 — Calibration by Market (Market-Weighted Bayesian Pooling with Liquidity Adjustment)

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Given bookmakers/markets }m\text{ offering implied probabilities }r_{m,j}\\
\text{and model raw }p_j,\text{ define market-aggregated }r_j=\sum_m w_{m,j} r_{m,j},\\
\text{with weights }w_{m,j}\propto L_{m,j}^\kappa\,\exp\left(-\lambda\,\mathrm{dist}(r_{m,j},p_j)\right),\\
\text{and calibrated probability modeled by: }\text{logit}(q_j)=\alpha+\beta\,\text{logit}(p_j)+\gamma\,\text{logit}(r_j)+\epsilon_j,\\
\epsilon_j\sim\mathcal{N}(0,\sigma^2).
$$

## Derivation

1. Market information: bookmakers' implied probabilities r_{m,j} represent additional noisy signals about the true probability. Weighting should reflect market liquidity L_{m,j} (stakes, volume) and disagreement with the model.\\
2. Define weights normalized: w_{m,j}=\dfrac{L_{m,j}^\kappa\,e^{-\lambda\,\mathrm{dist}(r_{m,j},p_j)}}{\sum_{m'}L_{m',j}^\kappa\,e^{-\lambda\,\mathrm{dist}(r_{m',j},p_j)}}.\\
3. Aggregate market implied probability r_j as weighted average: r_j=\sum_m w_{m,j} r_{m,j}. This produces a single market signal per match.\\
4. Fuse market and model via logistic regression on logit scale: logit(q_j)=\alpha+\beta\,logit(p_j)+\gamma\,logit(r_j)+\epsilon_j.\\
5. Priors: \alpha\sim\mathcal{N}(0,5),\; (\beta,\gamma)\sim\mathcal{N}([1,1],\mathrm{diag}(0.5^2,0.5^2)),\;\sigma\sim\mathrm{HalfNormal}(0,1).\\
6. The hyperparameters \kappa (liquidity sensitivity) and \lambda (disagreement penalty) control weight formation and can be estimated by cross-validation or included in hierarchical inference with priors (e.g. \kappa\sim\mathrm{Gamma}(2,0.5), \lambda\sim\mathrm{Gamma}(2,1)).

## Variables

```json
[
  {
    "name": "p_j",
    "meaning": "raw model probability for match j",
    "unit": "dimensionless (0-1)"
  },
  {
    "name": "r_{m,j}",
    "meaning": "implied probability from market/odds source m for match j",
    "unit": "dimensionless (0-1)"
  },
  {
    "name": "L_{m,j}",
    "meaning": "liquidity measure (e.g., matched stakes, turnover) for market m on match j",
    "unit": "currency units or normalized volume"
  },
  {
    "name": "w_{m,j}",
    "meaning": "weight for market m on match j",
    "unit": "dimensionless, sums to 1 across m"
  },
  {
    "name": "r_j",
    "meaning": "market-aggregated implied probability for match j",
    "unit": "dimensionless (0-1)"
  },
  {
    "name": "q_j",
    "meaning": "calibrated probability for match j",
    "unit": "dimensionless (0-1)"
  },
  {
    "name": "\\alpha,\\beta,\\gamma",
    "meaning": "fusion coefficients (intercept, model weight, market weight) on logit scale",
    "unit": "log-odds or dimensionless"
  },
  {
    "name": "\\kappa",
    "meaning": "liquidity exponent controlling how L affects weights",
    "unit": "dimensionless"
  },
  {
    "name": "\\lambda",
    "meaning": "penalty scaling for disagreement between market and model",
    "unit": "1/(probability unit)"
  },
  {
    "name": "\\epsilon_j,\\sigma",
    "meaning": "residual noise and its SD on logit scale",
    "unit": "log-odds"
  }
]
```

## Theoretical algorithm

- 1. For each match j, collect model probability p_j, all available market implied probabilities r_{m,j}, and liquidity measures L_{m,j}.
- 2. Stabilize probabilities to (\epsilon,1-\epsilon) and compute logits x_j=logit(p_j), s_{m,j}=logit(r_{m,j}).
- 3. Choose or infer hyperparameters \kappa,\lambda. If estimating, include them in likelihood and place priors; else set by cross-validation.
- 4. Compute weights w_{m,j}\propto L_{m,j}^\kappa e^{-\lambda\,\mathrm{dist}(r_{m,j},p_j)} and normalize across m.
- 5. Aggregate r_j=\sum_m w_{m,j} r_{m,j} and compute its logit s_j=logit(r_j).
- 6. Specify fusion model logit(q_j)=\alpha+\beta x_j+\gamma s_j+\epsilon_j with priors and perform Bayesian or frequentist estimation.
- 7. Obtain calibrated probabilities \hat q_j=logit^{-1}(\hat\alpha+\hat\beta x_j+\hat\gamma s_j).
- 8. Validate calibration using out-of-sample Brier score, log-loss, and market-implied benchmarking; iterate hyperparameter tuning as needed.

## Numeric examples

```json
[
  {
    "setup": "Single match j. Model p_j=0.65. Two markets: m=1 with r_{1,j}=0.60, L_{1,j}=1000; m=2 with r_{2,j}=0.70, L_{2,j}=100. Choose \\kappa=0.5, \\lambda=2, distance measured as squared error.",
    "steps": "1. Compute distance to model: dist_1=(0.60-0.65)^2=0.0025, dist_2=(0.70-0.65)^2=0.0025. 2. Compute unnormalized weights: u_1=1000^{0.5} e^{-2*0.0025}=31.62 * e^{-0.005}≈31.46; u_2=100^{0.5} e^{-0.005}=10 * 0.995≈9.95. 3. Normalize: w_1=31.46/(31.46+9.95)=0.76, w_2=0.24. 4. Aggregate r_j=0.76*0.60+0.24*0.70=0.456+0.168=0.624. 5. Compute logits: x=logit(0.65)=0.619, s=logit(0.624)=0.493. 6. Assume fitted fusion coefficients \\alpha=0,\\beta=0.9,\\gamma=0.6. Compute logit(q)=0+0.9*0.619+0.6*0.493=0.557+0.296=0.853. 7. q=logit^{-1}(0.853)=0.700.",
    "expected": "Calibrated fused probability q≈0.70, moved up from model p=0.65 towards higher-liquidity market-influenced consensus."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "The Odds and Inverse Odds: A Source of Value", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Combining probability forecasts", "authors": "Ranjan, Gneiting", "year": 2010, "doi": "10.1111/j.1467-985X.2010.00639.x", "url": "https://doi.org/10.1111/j.1467-985X.2010.00639.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Probability forecasting", "authors": "Gneiting, Raftery", "year": 2007, "doi": "10.1080/00031305.2007.10845663", "url": "https://doi.org/10.1080/00031305.2007.10845663", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The wisdom of crowds in markets", "authors": "Surowiecki", "year": 2004, "doi": "", "url": "https://www.hup.harvard.edu/catalog.php?isbn=9780307276785", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Given bookmakers/markets }m\\text{ offering implied probabilities }r_{m,j}\\\\\n\\text{and model raw }p_j,\\text{ define market-aggregated }r_j=\\sum_m w_{m,j} r_{m,j},\\\\\n\\text{with weights }w_{m,j}\\propto L_{m,j}^\\kappa\\,\\exp\\left(-\\lambda\\,\\mathrm{dist}(r_{m,j},p_j)\\right),\\\\\n\\text{and calibrated probability modeled by: }\\text{logit}(q_j)=\\alpha+\\beta\\,\\text{logit}(p_j)+\\gamma\\,\\text{logit}(r_j)+\\epsilon_j,\\\\\n\\epsilon_j\\sim\\mathcal{N}(0,\\sigma^2).",
    "formula_name": "Calibration by Market (Market-Weighted Bayesian Pooling with Liquidity Adjustment)"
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
      "qwen/qwen3.7-flash": "\\tilde{p}_i=frac{\\hat{\\pi}_i}{sum_{r\\in\\mathcal{r}}\\hat{\\pi}_{ir}}\\quad\\hat{p}_i=c_{\\mathcal{m}}(\\tilde{p}_i)",
      "openai/gpt-5-mini": "\\text{givenbookmakers/markets}m\\text{offeringimpliedprobabilities}r_{mj}\\\\\\text{andmodelraw}p_j\\text{definemarket-aggregated}r_j=sum_mw_{mj}r_{mj}\\\\\\text{withweights}w_{mj}\\proptol_{mj}^\\kappa\\\\exp(-lambda\\\\mathrm{dist}(r_{mj}p_j))\\\\\\text{andcalibratedprobabilitymodeledby:}\\text{logit}(q_j)=\\alpha+\\beta\\\\text{logit}(p_j)+\\gamma\\\\text{logit}(r_j)+\\epsilon_j\\\\\\epsilon_j\\sim\\mathcal{n}(0sigma^2)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\hat{\\pi}_{ir}$",
        "$\\tilde{p}_i$",
        "$c_{\\mathcal{m}}$",
        "$z_{\\mathcal{m}}$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha\\beta\\gamma",
        "\\epsilon_jsigma",
        "\\kappa",
        "l_{mj}",
        "lambda",
        "p_j",
        "q_j",
        "r_j",
        "r_{mj}",
        "w_{mj}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "theoddsandinverseodds:asourceofvalue"
      ],
      "openai/gpt-5-mini": [
        "10.1080/00031305.2007.10845663",
        "10.1111/j.1467-985x.2010.00639.x",
        "thewisdomofcrowdsinmarkets"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Calibrated probabilities sum to $1.00$, removing vig-induced overconfidence",
      "openai/gpt-5-mini": "Calibrated fused probability q≈0.70, moved up from model p=0.65 towards higher-liquidity market-influenced consensus."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

