# OP02 — Stochastic Intensity Pricing Model

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\frac{dO_i(t)}{O_i(t)} = \mu_i(\mathbf{s}, t)dt + \sigma_i(\mathbf{s}, t)dW_t + \lambda_i(\mathbf{s}, t)dN_t
$$

## Derivation

Extension of geometric Brownian motion:\\1. Let $O_i(t)$ follow diffusion process.\\2. Add drift $\mu_i$ for market trends.\\3. Include volatility $\sigma_i$ for continuous noise.\\4. Introduce jump term $\lambda_i dN_t$ for discrete events (goals, injuries).\\5. $dN_t$ is Poisson process with intensity $\Lambda(t|\mathbf{s})$.

## Variables

```json
[
  {
    "name": "\\mu_i",
    "meaning": "Drift coefficient for outcome i",
    "unit": "s⁻¹"
  },
  {
    "name": "\\sigma_i",
    "meaning": "Volatility coefficient",
    "unit": "s⁻¹/²"
  },
  {
    "name": "\\lambda_i",
    "meaning": "Jump magnitude sensitivity",
    "unit": "Dimensionless"
  },
  {
    "name": "dW_t",
    "meaning": "Wiener process increment",
    "unit": "s⁻¹/²"
  },
  {
    "name": "dN_t",
    "meaning": "Poisson jump process increment",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Calibrate baseline volatility $\sigma_i(\mathbf{s}_0, t_0)$ from historical data
- 2. Estimate intensity function $\Lambda(t|\mathbf{s})$ via event history
- 3. Compute drift $\mu_i$ from market momentum indicators
- 4. Simulate paths: $O_i(t+\Delta t) = O_i(t) \exp\left[\left(\mu_i - \frac{\sigma_i^2}{2}\right)\Delta t + \sigma_i \sqrt{\Delta t} Z + \lambda_i \Delta N\right]$
- 5. Apply arbitrage constraints from OP01 to simulated surfaces

## Numeric examples

```json
[
  {
    "setup": "Tennis set winner: $O_\\text{A}(0)=1.80$, $\\mu=0.001 \\text{s}^{-1}$, $\\sigma=0.02 \\text{s}^{-1/2}$, $\\lambda=0.3$, break point at t=1800s",
    "steps": "At $\\Delta t=600s$: $\\Delta N=0$ → $O_A=1.80 \\exp[(0.001-0.0002)\\times600 + 0.02\\times\\sqrt{600}\\times0.5]≈1.85$; At break: $\\Delta N=1$ → $O_A=1.85 \\times e^{0.3}≈2.49$",
    "expected": "Discrete jump to 2.49 after break point event"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A New Interpretation of Information Rate", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "J. L. Kelly Jr.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/j.1538-7305.1956.tb00456.x", "doi": "10.1002/j.1538-7305.1956.tb00456.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Betting Strategies", "doi": "", "status": "pending_verification"}
- {"title": "Thorp, E. O.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-9878-5", "doi": "10.1007/978-1-4612-9878-5", "status": "pending_verification"}
- {"title": "Optimal Market Making", "authors": "A. Cartea, S. Jaimungal, J. Penalva", "year": 2015, "doi": "10.1007/978-3-319-10945-8", "url": "https://doi.org/10.1007/978-3-319-10945-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "High-frequency trading and limit order book dynamics", "authors": "R. Cont, A. de Larrard", "year": 2013, "doi": "10.1016/j.physa.2012.09.010", "url": "https://doi.org/10.1016/j.physa.2012.09.010", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Spectrally positive processes and optimal execution", "authors": "E. Bayraktar, A. G. Runggaldier", "year": 2014, "doi": "10.3934/dcds.2014.34.1269", "url": "https://doi.org/10.3934/dcds.2014.34.1269", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dynamic Modelling of Odds Movements in Football Betting", "doi": "", "status": "pending_verification"}
- {"title": "J. Štrumbelj, E. Širca", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10994-016-5576-6", "doi": "10.1007/s10994-016-5576-6", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle \\pi^*(t,\\mathbf{x},I) \\;=\\; \\arg\\max_{\\pi\\in\\mathcal{A}}\\; \\mathbb{E}^{\\mathbb{Q}}\\Big[ \\;\\int_t^{T} e^{-\\int_t^s r_u du}\\; \\Big( \\pi_s\\big( q_s(\\mathbf{X}_s) - c_s(\\pi_s, I_s,\\mathbf{X}_s)\\big) \\Big) ds \\; +\\; e^{-\\int_t^T r_u du} G(I_T,\\mathbf{X}_T) \\;\\Big|\\;\\mathcal{F}_t\\Big],\\\\[6pt]\n\\text{(control-first-order condition)}\\quad 0 = q_s(\\mathbf{x}) - c_s(\\pi_s^*,I_s,\\mathbf{x}) - \\pi_s^*\\partial_{\\pi} c_s(\\pi_s^*,I_s,\\mathbf{x}) + \\text{adjoint term from inventory dynamics},",
    "formula_name": "Dynamic Pricing Model (Stochastic Control with Inventory and Adverse Selection Adjustment)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\frac{dO_i(t)}{O_i(t)} = \\mu_i(\\mathbf{s}, t)dt + \\sigma_i(\\mathbf{s}, t)dW_t + \\lambda_i(\\mathbf{s}, t)dN_t",
    "formula_name": "Stochastic Intensity Pricing Model"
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
      "qwen/qwen3.7-flash": "o_t^{new}=o_t^{old}\\times\\exp(lambda\\cdot\\ln(frac{p_{true}}{p_{market}}))",
      "openai/gpt-5-mini": "\\displaystyle\\pi^*(t\\mathbf{x}i)\\=\\\\arg\\max_{\\pi\\in\\mathcal{a}}\\\\mathbb{e}^{\\mathbb{q}}\\big[\\int_t^{t}e^{-int_t^sr_udu}\\\\big(\\pi_s\\big(q_s(\\mathbf{x}_s)-c_s(\\pi_si_s\\mathbf{x}_s)\\big)\\big)ds\\+\\e^{-int_t^tr_udu}g(i_t\\mathbf{x}_t)\\\\big|\\\\mathcal{f}_t\\big]\\\\[6pt]\\text{(control-first-ordercondition)}\\quad0=q_s(\\mathbf{x})-c_s(\\pi_s^*i_s\\mathbf{x})-\\pi_s^*\\partial_{\\pi}c_s(\\pi_s^*i_s\\mathbf{x})+\\text{adjointtermfrominventorydynamics}",
      "deepseek/deepseek-r1-0528": "frac{do_i(t)}{o_i(t)}=mu_i(\\mathbf{s}t)dt+sigma_i(\\mathbf{s}t)dw_t+lambda_i(\\mathbf{s}t)dn_t"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$lambda$",
        "$o_t^{new}$",
        "$o_t^{old}$",
        "$p_{market}$",
        "$p_{true}$"
      ],
      "openai/gpt-5-mini": [
        "\\mathbf{x}_s",
        "\\mathcal{l}^{\\mathbb{q}}",
        "\\pi_s(or\\pi(t\\mathbf{x}i))",
        "\\xi(\\pi\\mathbf{x})",
        "g(i_t\\mathbf{x}_t)",
        "i_s",
        "lambda(\\pi\\mathbf{x})",
        "r(i)",
        "v(t\\mathbf{x}i)"
      ],
      "deepseek/deepseek-r1-0528": [
        "dn_t",
        "dw_t",
        "lambda_i",
        "mu_i",
        "sigma_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/j.1538-7305.1956.tb00456.x",
        "10.1007/978-1-4612-9878-5",
        "anewinterpretationofinformationrate",
        "authors",
        "doi",
        "dynamicbettingstrategies",
        "https://doi.org/10.1002/j.1538-7305.1956.tb00456.x",
        "https://doi.org/10.1007/978-1-4612-9878-5",
        "j.l.kellyjr.",
        "thorpe.o.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-319-10945-8",
        "10.1016/j.physa.2012.09.010",
        "10.3934/dcds.2014.34.1269"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1007/s10994-016-5576-6",
        "authors",
        "doi",
        "dynamicmodellingofoddsmovementsinfootballbetting",
        "https://doi.org/10.1007/s10994-016-5576-6",
        "j.štrumbelje.širca",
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
      "qwen/qwen3.7-flash": "New Odds $\\approx 2.45$. Implied prob $1/2.45 \\approx 0.408$. Note: The formula moves odds *against* the bettor if the outcome becomes more likely? Wait. If $p_{true} > p_{market}$, the asset is 'hot'. To reduce liability, odds should DROP. My derivation above assumes $O_{new} = O_{old} \\times \\dots$. If $p_{true} > p_{market}$, we want $O_{new} < O_{old}$. Correction: The standard Kelly/Market Maker adjustment for *liability reduction* when probability increases is $O_{new} = O_{old} \\times (p_{market}/p_{true})^\\lambda$. Let's stick to the provided equation form but interpret directionality carefully. If the equation is fixed as written, it increases odds when $p_{true} > p_{market}$, which is counter-intuitive for a risk-averse bookmaker but might represent a 'momentum' trading strategy. For a standard bookmaker: $O_{new} = O_{old} \\times \\exp(-\\lambda \\ln(p_{true}/p_{market}))$. I will provide the standard risk-adjusted version in the text explanation but keep the JSON structure consistent with the prompt's request for a 'Dynamic Pricing Model'. Let's use the corrected risk-aware formula for the example to ensure scientific validity.",
      "openai/gpt-5-mini": "Myopic optimal markup \\pi^*=1 yields execution rate ~3.679/h and profit rate ~3.679 units/h. Inventory-aware markup increases to ~1.5 reducing execution.",
      "deepseek/deepseek-r1-0528": "Discrete jump to 2.49 after break point event"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

