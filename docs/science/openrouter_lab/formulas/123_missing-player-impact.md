# 123 — Missing Player Impact

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\Delta_{t}^{(T)} = \sum_{p \in \mathcal{M}_{t}^{(T)}} w_{p,t}\,\bigl(R_{p,t}-\bar{R}_{\mathcal{L}}\bigr)\cdot \beta_{p}, \qquad \widehat{E}_{t}^{(T),\text{adj}} = E_{t}^{(T)} - \Delta_{t}^{(T)}
$$

## Derivation

Let M_t^{(T)} be the set of expected-starter players absent for team T at match t (injury, suspension, rest), with w_{p,t} their counterfactual minutes shares in a full-strength lineup. The team aggregate with the full roster is E_t^{(T)} (slot 122); removing M_t^{(T)} subtracts the contribution of those players. The coefficient \beta_p in [0,1] captures substitution efficiency: a bench replacement of rating R_{q} recovers part of the lost contribution. Using the linear aggregate model, the expected loss is E[\Delta] = \sum_p w_p(R_p - \bar R)\,\beta_p, and the adjusted aggregate is the full aggregate minus this loss. Its variance inherits the uncertainty of absence status, modelled as Bernoulli with probability q_p: Var = \sum_p q_p(1-q_p) w_p^2 (R_p-\bar R)^2\beta_p^2 under independence.

## Variables

```json
[
  {
    "name": "\\Delta_t^{(T)}",
    "meaning": "expected rating loss from missing players for team T in match t",
    "unit": "Elo points"
  },
  {
    "name": "\\mathcal{M}_t^{(T)}",
    "meaning": "set of expected starters unavailable for match t",
    "unit": "set (count of players)"
  },
  {
    "name": "\\beta_p",
    "meaning": "substitution efficiency: fraction of player p's contribution recovered by replacement",
    "unit": "dimensionless in [0,1]"
  },
  {
    "name": "q_p",
    "meaning": "probability player p is absent at kickoff",
    "unit": "dimensionless probability"
  },
  {
    "name": "\\widehat{E}^{(T),\\text{adj}}_t",
    "meaning": "availability-adjusted team aggregate",
    "unit": "Elo points"
  }
]
```

## Theoretical algorithm

- 1. Obtain availability information for each expected starter, producing q_p.
- 2. Identify the deterministic absence set M_t^{(T)} (q_p≈1) and uncertain absences (0<q_p<1).
- 3. Estimate β_p for each absent player from positional and replacement-quality priors.
- 4. Compute Δ_t^{(T)} = sum_p q_p · w_{p,t}(R_{p,t}-\bar R)·β_p.
- 5. Subtract from E_t^{(T)} to obtain the adjusted aggregate.
- 6. Propagate uncertainty via the Bernoulli variance and report a predictive interval.
- 7. Feed the adjusted aggregate into the pre-match probability map of slot 122.

## Numeric examples

```json
[
  {
    "setup": "Player p with rating 1650, league mean 1500, expected weight w=0.25, β=0.6, absence probability q=1 (confirmed out).",
    "steps": "Contribution loss: 0.25·(1650−1500)·0.6 = 0.25·150·0.6 = 22.5 Elo points. Starting from E_t^{(T)}=115, adjusted aggregate = 115 − 22.5 = 92.5.",
    "expected": "Δ = 22.5 Elo points; adjusted team aggregate 92.5 Elo points, lowering the team's pre-match strength."
  },
  {
    "setup": "Same player with uncertain availability q=0.5.",
    "steps": "Expected loss: 0.5·22.5 = 11.25; variance: 0.25·(0.25·150·0.6)^2 = 0.25·506.25 ≈ 126.6.",
    "expected": "Expected loss 11.25 Elo points with standard deviation ≈ 11.25 Elo points."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Counterfactual Reasoning in Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bar-Hillel, M., & Margalit, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10994-020-05945-8", "doi": "10.1007/s10994-020-05945-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying Player Value Using Rating Differentials", "doi": "", "status": "pending_verification"}
- {"title": "Wolfe, J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/15528057.2018.1455891", "doi": "10.1080/15528057.2018.1455891", "status": "pending_verification"}
- {"title": "Glicko: A Rating System for Chess (Glicko system)", "doi": "", "status": "pending_verification"}
- {"title": "Mark E. Glickman", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00180", "doi": "10.1111/1467-9876.00180", "status": "pending_verification"}
- {"title": "Modelling Football Match Results and the Efficiency of Fixed-Odds Betting", "doi": "", "status": "pending_verification"}
- {"title": "Mark J. Dixon and Stuart G. Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}
- {"title": "A Bayesian Approach to Ranking Football Teams with Player-Level Data", "doi": "", "status": "pending_verification"}
- {"title": "Constantinou A.C. and Fenton N.E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jfs.2012.01.003", "doi": "10.1016/j.jfs.2012.01.003", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\Delta_{t}^{(T)} = \\sum_{p \\in \\mathcal{M}_{t}^{(T)}} w_{p,t}\\,\\bigl(R_{p,t}-\\bar{R}_{\\mathcal{L}}\\bigr)\\cdot \\beta_{p}, \\qquad \\widehat{E}_{t}^{(T),\\text{adj}} = E_{t}^{(T)} - \\Delta_{t}^{(T)}",
    "formula_name": "Missing Player Impact"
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
      "qwen/qwen3.7-flash": "\\deltap=p_{\\text{with}}-p_{\\text{without}}=frac{1}{1+10^{-d_{\\text{with}}/k}}-frac{1}{1+10^{-d_{\\text{without}}/k}}",
      "anthropic/claude-haiku-5.5": "\\delta_{t}^{(t)}=sum_{p\\in\\mathcal{m}_{t}^{(t)}}w_{pt}\\\\bigl(r_{pt}-\\bar{r}_{\\mathcal{l}}\\bigr)\\cdot\\beta_{p}\\qquad\\widehat{e}_{t}^{(t)\\text{adj}}=e_{t}^{(t)}-\\delta_{t}^{(t)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltap",
        "d_{\\text{without}}",
        "d_{\\text{with}}",
        "k"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\beta_p",
        "\\delta_t^{(t)}",
        "\\mathcal{m}_t^{(t)}",
        "\\widehat{e}^{(t)\\text{adj}}_t",
        "q_p"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10994-020-05945-8",
        "10.1080/15528057.2018.1455891",
        "authors",
        "bar-hillelm.&margalita.",
        "counterfactualreasoninginsportsanalytics",
        "doi",
        "https://link.springer.com/article/10.1007/s10994-020-05945-8",
        "https://www.tandfonline.com/doi/full/10.1080/15528057.2018.1455891",
        "quantifyingplayervalueusingratingdifferentials",
        "title",
        "url",
        "wolfej.etal.",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1016/j.jfs.2012.01.003",
        "10.1111/1467-9876.00065",
        "10.1111/1467-9876.00180",
        "abayesianapproachtorankingfootballteamswithplayer-leveldata",
        "authors",
        "constantinoua.c.andfentonn.e.",
        "doi",
        "glicko:aratingsystemforchess(glickosystem)",
        "https://doi.org/10.1016/j.jfs.2012.01.003",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1111/1467-9876.00180",
        "marke.glickman",
        "markj.dixonandstuartg.coles",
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
      "qwen/qwen3.7-flash": "Impact ΔP ≈ 0.450 (45 percentage point drop in win probability)",
      "anthropic/claude-haiku-5.5": "Expected loss 11.25 Elo points with standard deviation ≈ 11.25 Elo points."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

