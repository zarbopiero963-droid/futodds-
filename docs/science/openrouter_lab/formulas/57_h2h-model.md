# 57 — H2H Model (head-to-head historical adjustment)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\hat{\theta}^{H2H}_{ij} = \frac{\sum_{m\in\mathcal{H}_{ij}} \omega_m\, s_m + \kappa\, \theta_{ij}^{\,prior}}{\sum_{m\in\mathcal{H}_{ij}} \omega_m + \kappa}, \qquad \omega_m = \exp\!\big(-\beta\,(t-t_m)\big)
$$

## Derivation

Let \mathcal H_{ij} be past meetings between teams i and j with score s_m ∈ [0,1] (1 = win for i, 0.5 = draw, 0 = loss) and time stamps t_m. Treating s_m as a Bernoulli-type outcome with a conjugate Beta prior, the posterior mean of the head-to-head win probability is (α + Σω s)/(α+β+Σω), which is equivalent to the expression above with κ = α+β and θ^{prior}=α/(α+β). Exponential time decay ω_m = e^{-β(t−t_m)} discounts stale fixtures and yields a convex shrinkage of the historical rate toward the prior, which in practice is the strength-implied probability (e.g., from Elo or a Poisson model). The adjustment is then combined with the model prediction via a log-odds offset γ, p_{adj}=σ(logit(p_{base})+γ·logit(\hat θ^{H2H}) − γ·logit(θ^{prior})) so that H2H only corrects the base model in proportion to deviation from prior.

## Variables

```json
[
  {
    "name": "\\hat θ^{H2H}_{ij}",
    "meaning": "Shrunken head-to-head win-rate estimate for team i versus j",
    "unit": "probability (dimensionless, 0–1)"
  },
  {
    "name": "\\mathcal H_{ij}",
    "meaning": "Set of previous meetings between i and j before the reference date",
    "unit": "set of matches (count)"
  },
  {
    "name": "s_m",
    "meaning": "Outcome of meeting m from i's perspective (1, 0.5, 0)",
    "unit": "dimensionless"
  },
  {
    "name": "ω_m",
    "meaning": "Time-decay weight of meeting m",
    "unit": "dimensionless"
  },
  {
    "name": "t, t_m",
    "meaning": "Reference date and date of meeting m",
    "unit": "time (days or seasons)"
  },
  {
    "name": "κ",
    "meaning": "Prior pseudo-sample size (strength of shrinkage)",
    "unit": "matches (count)"
  },
  {
    "name": "θ^{prior}_{ij}",
    "meaning": "Prior probability of i beating j from the base strength model",
    "unit": "probability"
  },
  {
    "name": "γ",
    "meaning": "Weight of the H2H log-odds adjustment in the final model",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Collect all meetings between i and j strictly before the reference date t.
- 2. Encode each outcome s_m from team i's perspective (1, 0.5, 0).
- 3. Compute decay weights ω_m = exp(−β(t−t_m)).
- 4. Obtain the prior θ^{prior} from the base strength model (e.g., Elo or Poisson).
- 5. Compute the shrunken estimate \hat θ^{H2H} using κ.
- 6. Compute the log-odds deviation d = logit(\hat θ^{H2H}) − logit(θ^{prior}).
- 7. Adjust the base probability: p_adj = σ(logit(p_base) + γ d).
- 8. Calibrate γ, κ, β jointly by maximising out-of-sample log-likelihood (never on the test window).

## Numeric examples

```json
[
  {
    "setup": "Meetings of i vs j: outcomes s = (1, 1, 0.5) with ages 0.5, 1.5, 3 years; β = 0.5 per year; κ = 4; θ^{prior} = 0.45; p_base = 0.48; γ = 0.2.",
    "steps": "Weights ω = (e^{−0.25}, e^{−0.75}, e^{−1.5}) = (0.7788, 0.4724, 0.2231). Weighted sum Σωs = 0.7788+0.4724+0.5·0.2231 = 1.3627. Σω = 1.4743. \\hat θ^{H2H} = (1.3627 + 4·0.45)/(1.4743+4) = 3.1627/5.4743 ≈ 0.5778. logit(0.5778)≈0.3133; logit(0.45)≈−0.2007; d ≈ 0.5140. logit(0.48)≈−0.0800. Adjusted logit = −0.0800 + 0.2·0.5140 = 0.0228 → p_adj = σ(0.0228) ≈ 0.5057.",
    "expected": "The H2H adjustment moves the win probability from 0.48 to ≈0.506, a modest upward correction driven by recent favourable head-to-head results, heavily shrunk by κ=4 toward the prior."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling dependence in men’s and women’s soccer matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "McHale, I.G., Imrie, J., & Bullmore, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.ejor.2011.09.028", "doi": "10.1016/j.ejor.2011.09.028", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Analysis of Sporting Contests / Bradley-Terry Models for Paired Comparisons", "doi": "", "status": "pending_verification"}
- {"title": "Bradley, R.A.; Terry, M.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2334029", "doi": "10.2307/2334029", "status": "pending_verification"}
- {"title": "Dynamic Modelling and Predicting of Association Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "Modelling Football Match Results and the Efficiency of Fixed-Odds Betting", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J.; Robinson, M.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/13504859800000002", "doi": "10.1080/13504859800000002", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\hat{\\theta}^{H2H}_{ij} = \\frac{\\sum_{m\\in\\mathcal{H}_{ij}} \\omega_m\\, s_m + \\kappa\\, \\theta_{ij}^{\\,prior}}{\\sum_{m\\in\\mathcal{H}_{ij}} \\omega_m + \\kappa}, \\qquad \\omega_m = \\exp\\!\\big(-\\beta\\,(t-t_m)\\big)",
    "formula_name": "H2H Model (head-to-head historical adjustment)"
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
      "qwen/qwen3.7-flash": "p(w|h2h)=frac{n_w+\\beta}{n_{\\text{total}}+3\\beta}\\quadp(d|h2h)=frac{n_d+\\beta}{n_{\\text{total}}+3\\beta}\\quadp(l|h2h)=frac{n_l+\\beta}{n_{\\text{total}}+3\\beta}",
      "anthropic/claude-haiku-5.5": "\\hat{\\theta}^{h2h}_{ij}=frac{sum_{m\\in\\mathcal{h}_{ij}}\\omega_m\\s_m+\\kappa\\\\theta_{ij}^{\\prior}}{sum_{m\\in\\mathcal{h}_{ij}}\\omega_m+\\kappa}\\qquad\\omega_m=\\exp\\!\\big(-\\beta\\(t-t_m)\\big)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\beta",
        "n_total",
        "n_wn_dn_l",
        "p(w/d/l)"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\hatθ^{h2h}_{ij}",
        "\\mathcalh_{ij}",
        "s_m",
        "tt_m",
        "γ",
        "θ^{prior}_{ij}",
        "κ",
        "ω_m"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.ejor.2011.09.028",
        "authors",
        "doi",
        "https://doi.org/10.1016/j.ejor.2011.09.028",
        "mchalei.g.imriej.&bullmorea.",
        "modellingdependenceinmen’sandwomen’ssoccermatches",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/13504859800000002",
        "10.1111/1467-9876.00065",
        "10.2307/2334029",
        "authors",
        "bayesiananalysisofsportingcontests/bradley-terrymodelsforpairedcomparisons",
        "bradleyr.a.terrym.e.",
        "dixonm.j.coless.g.",
        "dixonm.j.robinsonm.e.",
        "doi",
        "dynamicmodellingandpredictingofassociationfootballmatches",
        "https://doi.org/10.1080/13504859800000002",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.2307/2334029",
        "modellingfootballmatchresultsandtheefficiencyoffixed-oddsbetting",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P(W)=0.50, P(D)=0.33, P(L)=0.17",
      "anthropic/claude-haiku-5.5": "The H2H adjustment moves the win probability from 0.48 to ≈0.506, a modest upward correction driven by recent favourable head-to-head results, heavily shrunk by κ=4 toward the prior."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

