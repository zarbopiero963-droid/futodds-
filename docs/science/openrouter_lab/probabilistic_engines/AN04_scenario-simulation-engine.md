# AN04 — Monte Carlo Match Simulation

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(\text{outcome}) = \frac{1}{N} \sum_{i=1}^{N} \mathbf{1}_{\{\text{outcome occurs in sim}_i\}}
$$

## Derivation

1. Define state vector $\mathbf{s}_t = (t, \text{score}_A, \text{score}_B, \text{possession}, \text{location}, \dots)$\\
2. For simulation $i$: Initialize $\mathbf{s}_0$ with pre-match conditions\\
3. While $t < t_{\text{final}}$:\\
\quad \text{a. Sample event } e \sim P(e|\mathbf{s}_t; \theta) \text{ (e.g., goal, foul)}\\ 
\quad \text{b. Update } \mathbf{s}_{t+\Delta t} = f(\mathbf{s}_t, e)\\ 
4. Record final outcome\\
5. Repeat $N$ times; estimate probability as empirical frequency

## Variables

```json
[
  {
    "name": "$\\mathbf{s}_t$",
    "meaning": "Match state at time t",
    "unit": "Dimensionless (state vector)"
  },
  {
    "name": "$P(e|\\mathbf{s}_t; \\theta)$",
    "meaning": "Event probability given current state",
    "unit": "Probability"
  },
  {
    "name": "$N$",
    "meaning": "Number of simulations",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize match state with team strengths, venue, weather, etc.
- 2. For each timestep until match end:
-    a. Compute probabilities for all possible events (goal, corner, etc.)
-    b. Sample an event from the multinomial distribution
-    c. Update match state based on event outcome
- 3. Record final result (win/draw/loss, scoreline)
- 4. Repeat steps 1-3 N times
- 5. Calculate outcome probabilities as frequency in simulations

## Numeric examples

```json
[
  {
    "setup": "Team A (home) goal rate: 0.02/min, Team B (away): 0.015/min. Simulate 10k matches of 90 mins.",
    "steps": "Per minute: Sample U~Uniform[0,1]. If U < 0.02, Team A scores; if U < 0.015, Team B scores (mutually exclusive).",
    "expected": "After 10k runs: P(Team A win)≈48.7%, Draw≈26.1%, Team B win≈25.2% (hypothetical)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes in Financial Models", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "W. Schoutens", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-19503-8", "doi": "10.1007/978-3-642-19503-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Option Pricing when the Variance Changes Randomly", "doi": "", "status": "pending_verification"}
- {"title": "R.C. Merton", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/BF02024328", "doi": "10.1007/BF02024328", "status": "pending_verification"}
- {"title": "Monte Carlo Methods in Financial Engineering", "doi": "", "status": "pending_verification"}
- {"title": "Paul Glasserman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-0-387-21617-1", "doi": "10.1007/978-0-387-21617-1", "status": "pending_verification"}
- {"title": "Monte Carlo Statistical Methods (2nd ed.)", "doi": "", "status": "pending_verification"}
- {"title": "Christian P. Robert, George Casella", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4757-4145-2", "doi": "10.1007/978-1-4757-4145-2", "status": "pending_verification"}
- {"title": "Monte Carlo Theory, Methods and Examples", "doi": "", "status": "pending_verification"}
- {"title": "Art B. Owen", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://artowen.su.domains/mc/", "doi": "", "status": "pending_verification"}
- {"title": "Monte Carlo Simulation in Soccer Predictions", "doi": "", "status": "pending_verification"}
- {"title": "Hvattum, L.M., Arntzen, H.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10994-010-5182-y", "doi": "10.1007/s10994-010-5182-y", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Given a latent state } \\theta \\sim p(\\theta),\\quad Y_s = f(\\theta, \\varepsilon_s),\\quad \\varepsilon_s \\overset{iid}{\\sim} p_\\varepsilon,\\; s=1,\\dots,S.\\\\ \\hat{\\mu}_S(A) = \\frac{1}{S}\\sum_{s=1}^{S}\\mathbf{1}\\{Y_s \\in A\\},\\qquad \\hat{\\mathbb{E}}_S[g(Y)] = \\frac{1}{S}\\sum_{s=1}^{S} g(Y_s).\\\\ \\mathrm{SE}\\big(\\hat{\\mathbb{E}}_S[g]\\big) = \\sqrt{\\frac{\\widehat{\\mathrm{Var}}(g(Y))}{S}}.",
    "formula_name": "Scenario Simulation Engine (Monte Carlo scenario generation under a stochastic outcome model)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(\\text{outcome}) = \\frac{1}{N} \\sum_{i=1}^{N} \\mathbf{1}_{\\{\\text{outcome occurs in sim}_i\\}}",
    "formula_name": "Monte Carlo Match Simulation"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}ds_t&=mu_{x_t}s_t\\dt+sigma_{x_t}s_t\\dw_t+s_{t^-}(e^{j_t}-1)\\dn_t\\\\x_t&\\in\\{1\\dotsk\\}\\quadfrac{d}{dt}p(x_t=j)=sum_{i\\neqj}q_{ij}p(x_t=i)-(sum_{k\\neqj}q_{jk})p(x_t=j)\\\\n_t&\\sim\\text{poisson}(lambdat)\\quadj_t\\sim\\mathcal{n}(\\delta\\eta^2)\\\\s_{t+\\deltat}&\\approxs_t\\exp[(mu_{x_t}-\\tfrac{1}{2}sigma_{x_t}^2-lambdae^{\\delta+\\eta^2/2})\\deltat+sigma_{x_t}\\sqrt{\\deltat}\\z+\\ln(1+j)\\mathbb{i}_{\\{n_{t+\\deltat}>n_t\\}}]\\end{aligned}",
      "anthropic/claude-haiku-5.5": "\\text{givenalatentstate}\\theta\\simp(\\theta)\\quady_s=f(\\theta\\varepsilon_s)\\quad\\varepsilon_s\\overset{iid}{\\sim}p_\\varepsilon\\s=1\\dotss.\\\\\\hat{mu}_s(a)=frac{1}{s}sum_{s=1}^{s}\\mathbf{1}\\{y_s\\ina\\}\\qquad\\hat{\\mathbb{e}}_s[g(y)]=frac{1}{s}sum_{s=1}^{s}g(y_s).\\\\\\mathrm{se}\\big(\\hat{\\mathbb{e}}_s[g]\\big)=\\sqrt{frac{\\widehat{\\mathrm{var}}(g(y))}{s}}.",
      "deepseek/deepseek-r1-0528": "p(\\text{outcome})=frac{1}{n}sum_{i=1}^{n}\\mathbf{1}_{\\{\\text{outcomeoccursinsim}_i\\}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "j_t",
        "lambda",
        "mu_isigma_i",
        "n_t",
        "s_t",
        "w_t",
        "x_t",
        "δη"
      ],
      "anthropic/claude-haiku-5.5": [
        "epsilon_s",
        "g",
        "s",
        "theta",
        "y_s"
      ],
      "deepseek/deepseek-r1-0528": [
        "$\\mathbf{s}_t$",
        "$n$",
        "$p(e|\\mathbf{s}_t\\theta)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-19503-8",
        "10.1007/bf02024328",
        "authors",
        "doi",
        "https://link.springer.com/article/10.1007/bf02024328",
        "https://link.springer.com/book/10.1007/978-3-642-19503-8",
        "optionpricingwhenthevariancechangesrandomly",
        "r.c.merton",
        "stochasticprocessesinfinancialmodels",
        "title",
        "url",
        "w.schoutens",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1007/978-0-387-21617-1",
        "10.1007/978-1-4757-4145-2",
        "artb.owen",
        "authors",
        "christianp.robertgeorgecasella",
        "doi",
        "https://artowen.su.domains/mc/",
        "https://doi.org/10.1007/978-0-387-21617-1",
        "https://doi.org/10.1007/978-1-4757-4145-2",
        "montecarlomethodsinfinancialengineering",
        "montecarlostatisticalmethods(2nded.)",
        "montecarlotheorymethodsandexamples",
        "paulglasserman",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/s10994-010-5182-y",
        "authors",
        "doi",
        "https://doi.org/10.1007/s10994-010-5182-y",
        "hvattuml.m.arntzenh.",
        "montecarlosimulationinsoccerpredictions",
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
      "qwen/qwen3.7-flash": "Single-step realization $S_{0.01} \\approx 99.01$, demonstrating volatility drag and regime-dependent drift.",
      "anthropic/claude-haiku-5.5": "Plain simulation is unreliable here; importance sampling shifting the mean to 3 would reduce relative error substantially.",
      "deepseek/deepseek-r1-0528": "After 10k runs: P(Team A win)≈48.7%, Draw≈26.1%, Team B win≈25.2% (hypothetical)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

