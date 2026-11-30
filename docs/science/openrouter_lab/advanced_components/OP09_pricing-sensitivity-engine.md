# OP09 — Odds Sensitivity to Implied Probability

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\frac{\partial d}{\partial p} = -\frac{1}{p^2 (1 + m)}
$$

## Derivation

Given decimal odds $d = \frac{1}{p(1 + m)}$ where $p$ is true probability and $m$ is margin. Apply quotient rule: \\ $d = [p(1+m)]^{-1} \implies \frac{\partial d}{\partial p} = -1 \cdot [p(1+m)]^{-2} \cdot (1+m) = -\frac{1}{p^2(1+m)}$.

## Variables

```json
[
  {
    "name": "d",
    "meaning": "Decimal odds",
    "unit": "dimensionless"
  },
  {
    "name": "p",
    "meaning": "True probability of outcome",
    "unit": "dimensionless (0 < p < 1)"
  },
  {
    "name": "m",
    "meaning": "Bookmaker's profit margin",
    "unit": "dimensionless (m ≥ 0)"
  }
]
```

## Theoretical algorithm

- 1. Obtain true probability estimate p for the outcome
- 2. Determine bookmaker's margin parameter m
- 3. Compute baseline decimal odds: d = 1/(p(1+m))
- 4. Calculate sensitivity: ∂d/∂p = -1/(p²(1+m))
- 5. Evaluate magnitude |∂d/∂p| for decision thresholds

## Numeric examples

```json
[
  {
    "setup": "Outcome probability p=0.6, margin m=0.15",
    "steps": "d = 1/(0.6×1.15) ≈ 1.449; ∂d/∂p = -1/(0.6²×1.15) ≈ -1/0.414 ≈ -2.415",
    "expected": "For Δp=0.01 increase, odds decrease by ≈0.02415 (e.g., 1.449 → 1.425)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Conditional Logit Analysis of Qualitative Choice Behavior", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "McFadden, Daniel", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0076-5392(08)62293-0", "doi": "10.1016/S0076-5392(08)62293-0", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The Economics of Sports Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "Garcia, J., & Tzoumas, K.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.jbankfin.2019.03.008", "doi": "10.1016/j.jbankfin.2019.03.008", "status": "pending_verification"}
- {"title": "Option Pricing with Jumps: A Survey", "doi": "", "status": "pending_verification"}
- {"title": "Cont, Rama; Tankov, Peter", "doi": "", "status": "pending_verification"}
- {"title": "10.1142/9789812562204_0001", "doi": "10.1142/9789812562204_0001", "status": "pending_verification"}
- {"title": "The Pricing of Options and Corporate Liabilities", "doi": "", "status": "pending_verification"}
- {"title": "Black, Fischer; Scholes, Myron", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/1831029", "doi": "10.2307/1831029", "status": "pending_verification"}
- {"title": "Merton's Model of Jump Diffusion", "doi": "", "status": "pending_verification"}
- {"title": "Merton, Robert C.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2331802", "doi": "10.2307/2331802", "status": "pending_verification"}
- {"title": "Stochastic Calculus for Finance II: Continuous-Time Models", "doi": "", "status": "pending_verification"}
- {"title": "Shreve, Steven", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "https://link.springer.com/book/10.1007/978-1-4757-3849-0", "doi": "10.1007/978-1-4757-3849-0", "status": "pending_verification"}
- {"title": "A Practical Guide to Heavy-Tailed Distributions in Finance", "doi": "", "status": "pending_verification"}
- {"title": "Rachev, Svetlozar; Mittnik, Sergei", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9780470316862", "doi": "10.1002/9780470316862", "status": "pending_verification"}
- {"title": "The Mathematics of Bookmaking", "doi": "", "status": "pending_verification"}
- {"title": "Haigh, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/S0021900200009834", "doi": "10.1017/S0021900200009834", "status": "pending_verification"}
- {"title": "Fixed Odds Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Buchdahl, J.", "doi": "", "status": "pending_verification"}
- {"title": "ISBN 0-9544459-1-7", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n\\Pi(S,t;\\Theta) &= P_0 + \\int_t^{T} e^{-r(\\tau-t)}\\left[ \\mu_S(\\tau)\\,\\Delta(\\tau) + \\tfrac{1}{2}\\sigma_S^2(\\tau)\\,\\Gamma(\\tau) + \\nu(\\tau)\\,\\Xi(\\tau) \\right]d\\tau + \\sum_{k=1}^{N_{t,T}} e^{-r(\\tau_k-t)}\\mathcal{J}(S_{\\tau_k^-},Y_k;\\Theta)\\\\\n\\Delta(\\tau) &= \\frac{\\partial V(S,\\tau;\\Theta)}{\\partial S},\\\\\n\\Gamma(\\tau) &= \\frac{\\partial^2 V(S,\\tau;\\Theta)}{\\partial S^2},\\\\\n\\Xi(\\tau) &= \\frac{\\partial V(S,\\tau;\\Theta)}{\\partial \\sigma_S},\\\\\n\\mathcal{J}(S_{\\tau^-},Y;\\Theta) &= V(S_{\\tau^-}(1+Y),\\tau;\\Theta)-V(S_{\\tau^-},\\tau;\\Theta) - Y S_{\\tau^-}\\Delta(\\tau)\\\\\n\\mathbb{E}[\\Pi] &= P_0 + \\int_t^{T} e^{-r(\\tau-t)}\\left[ \\mu_S(\\tau)\\,\\mathbb{E}[\\Delta(\\tau)] + \\tfrac{1}{2}\\sigma_S^2(\\tau)\\,\\mathbb{E}[\\Gamma(\\tau)] + \\nu(\\tau)\\,\\mathbb{E}[\\Xi(\\tau)] + \\lambda(\\tau)\\,\\mathbb{E}\\big[\\mathcal{J}(\\cdot)\\big] \\right]d\\tau\n\\end{aligned}",
    "formula_name": "Pricing Sensitivity Engine (PSE) — Implicit Delta-Gamma-Vega Risk Pricing Model with Poisson Event Shocks"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\frac{\\partial d}{\\partial p} = -\\frac{1}{p^2 (1 + m)}",
    "formula_name": "Odds Sensitivity to Implied Probability"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}p_i\\text{betheprice(odds)foroutcome}i.\\\\&\\text{demandfunction:}q_i(p_1\\dotsp_n)=frac{e^{\\alpha_i-\\betap_i}}{sum_{j=1}^ne^{\\alpha_j-\\betap_j}}\\cdotq_{total}\\\\&\\text{revenue:}r=sum_{i=1}^np_i\\cdotq_i(p_1\\dotsp_n)\\\\&\\text{sensitivitymetric(priceelasticityofdemand):}\\epsilon_i=frac{\\partialq_i}{\\partialp_i}\\cdotfrac{p_i}{q_i}=-\\betap_i(1-q_i)\\end{aligned}",
      "openai/gpt-5-mini": "\\begin{aligned}\\pi(st\\theta)&=p_0+int_t^{t}e^{-r(\\tau-t)}[mu_s(\\tau)\\\\delta(\\tau)+\\tfrac{1}{2}sigma_s^2(\\tau)\\\\gamma(\\tau)+\\nu(\\tau)\\\\xi(\\tau)]d\\tau+sum_{k=1}^{n_{tt}}e^{-r(\\tau_k-t)}\\mathcal{j}(s_{\\tau_k^-}y_k\\theta)\\\\\\delta(\\tau)&=frac{\\partialv(s\\tau\\theta)}{\\partials}\\\\\\gamma(\\tau)&=frac{\\partial^2v(s\\tau\\theta)}{\\partials^2}\\\\\\xi(\\tau)&=frac{\\partialv(s\\tau\\theta)}{\\partialsigma_s}\\\\\\mathcal{j}(s_{\\tau^-}y\\theta)&=v(s_{\\tau^-}(1+y)\\tau\\theta)-v(s_{\\tau^-}\\tau\\theta)-ys_{\\tau^-}\\delta(\\tau)\\\\\\mathbb{e}[\\pi]&=p_0+int_t^{t}e^{-r(\\tau-t)}[mu_s(\\tau)\\\\mathbb{e}[\\delta(\\tau)]+\\tfrac{1}{2}sigma_s^2(\\tau)\\\\mathbb{e}[\\gamma(\\tau)]+\\nu(\\tau)\\\\mathbb{e}[\\xi(\\tau)]+lambda(\\tau)\\\\mathbb{e}\\big[\\mathcal{j}(\\cdot)\\big]]d\\tau\\end{aligned}",
      "deepseek/deepseek-r1-0528": "frac{\\partiald}{\\partialp}=-frac{1}{p^2(1+m)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "alpha_i",
        "beta",
        "p_i",
        "q_i",
        "q_total"
      ],
      "openai/gpt-5-mini": [
        "1/time",
        "\\delta\\gamma\\xi",
        "\\mathcal{j}",
        "\\pi(st\\theta)",
        "\\theta",
        "aggregate",
        "currency",
        "currency(e.g.usd)",
        "currenttimeintegrationtimevariablecontracthorizon/maturityk-thjumptime",
        "delta:currencyperunitpricegamma:currencyperprice^2vega:currencypervol",
        "discountrate(risk-freeorfunding)",
        "firstpricederivativew.r.ts(delta)secondderivative(gamma)vega(sensitivityw.r.tvolatility)",
        "initialpremium/basepriceattimet",
        "instantaneousdriftrateofsunderchosenmeasure(real-worldorrisk-neutral)",
        "instantaneousvolatilityofreturns(std.dev.persqrt(time))",
        "intensity(arrivalrate)ofjumpsperunittime",
        "lambda(t)",
        "mark-to-marketvalue(price)ofthecontingentclaimorimpliedoddsexposuregivenparameters\\theta",
        "meaning",
        "modelparametervector(driftvolintensityjumpdistributionparametersriskpremia)",
        "mu_s(t)",
        "n_t\\tilde{n}",
        "n_{tt}",
        "name",
        "nonlinearjumppayoffminuslinearhedgecontribution(jumppnlresidual)",
        "numberofjumpsin(tt]",
        "p_0",
        "poissoncountingprocessanditscompensatedmeasure",
        "pricingfunctional/sensitivity-adjustedprice(marketmakerp&lexpectation)",
        "r",
        "relativejumpsizerandomvariable(fractionalchangesuchthats->s(1+y))",
        "sigma_s(t)",
        "ss_ts_{\\tau^-}",
        "t\\taut\\tau_k",
        "time(daysyears)",
        "underlyingobservableprice(spot)attimetorjustbeforejumpattime\\tau",
        "unit",
        "v(st\\theta)",
        "yy_k",
        "}{"
      ],
      "deepseek/deepseek-r1-0528": [
        "d",
        "m",
        "p"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.jbankfin.2019.03.008",
        "10.1016/s0076-5392(08)62293-0",
        "authors",
        "conditionallogitanalysisofqualitativechoicebehavior",
        "doi",
        "garciaj.&tzoumask.",
        "https://doi.org/10.1016/j.jbankfin.2019.03.008",
        "https://doi.org/10.1016/s0076-5392(08)62293-0",
        "mcfaddendaniel",
        "theeconomicsofsportsbettingmarkets",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/9780470316862",
        "10.1142/9789812562204_0001",
        "10.2307/1831029",
        "10.2307/2331802",
        "apracticalguidetoheavy-taileddistributionsinfinance",
        "authors",
        "blackfischerscholesmyron",
        "contramatankovpeter",
        "doi",
        "https://doi.org/10.1002/9780470316862",
        "https://doi.org/10.1142/9789812562204_0001",
        "https://doi.org/10.2307/1831029",
        "https://doi.org/10.2307/2331802",
        "https://link.springer.com/book/10.1007/978-1-4757-3849-0",
        "merton'smodelofjumpdiffusion",
        "mertonrobertc.",
        "optionpricingwithjumps:asurvey",
        "rachevsvetlozarmittniksergei",
        "shrevesteven",
        "stochasticcalculusforfinanceii:continuous-timemodels",
        "thepricingofoptionsandcorporateliabilities",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1017/s0021900200009834",
        "authors",
        "buchdahlj.",
        "doi",
        "fixedoddssportsbetting",
        "haighj.",
        "https://doi.org/10.1017/s0021900200009834",
        "isbn0-9544459-1-7",
        "themathematicsofbookmaking",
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
      "qwen/qwen3.7-flash": "Elasticity is -0.1. This indicates inelastic demand. A 1% increase in price leads to only a 0.1% decrease in volume. Revenue optimization should favor raising prices slightly.",
      "openai/gpt-5-mini": "The jump term dominates: expected additional premium ~0.57 USD for the quarter on a position sized as V's local exposure; continuous diffusion term negligible by comparison in this parameterization.",
      "deepseek/deepseek-r1-0528": "For Δp=0.01 increase, odds decrease by ≈0.02415 (e.g., 1.449 → 1.425)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

