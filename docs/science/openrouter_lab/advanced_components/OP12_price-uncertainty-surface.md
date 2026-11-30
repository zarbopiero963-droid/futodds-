# OP12 — Stochastic Log-Odds Dynamics with SABR-like Volatility

- Family: `SCIENTIFIC_COMPONENT`
- Category: Odds Pricing
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{aligned} &dL_i(t) = \mu_i(t)dt + \sigma_i(t)dW_i(t) \\ &d\sigma_i(t) = \alpha_i \sigma_i(t)dZ_i(t) \\ &\mathbb{E}[dW_i(t)dW_j(t)] = \rho_{ij}dt \\ &\mathbb{E}[dW_i(t)dZ_j(t)] = \gamma_{ij}dt \\ &\mathbb{E}[dZ_i(t)dZ_j(t)] = \eta_{ij}dt \\ &p_i(t) = \frac{\exp(L_i(t))}{1 + \sum_{k=1}^{n-1} \exp(L_k(t))} \quad (i = 1,\dots,n-1) \end{aligned}
$$

## Derivation

The model extends the SABR framework to log-odds dynamics: \\ 1. Log-odds ratios $L_i(t) = \ln\left(\frac{p_i(t)}{p_n(t)}\right)$ enforce probability normalization. \\ 2. Geometric Brownian motion for $\sigma_i(t)$ captures volatility clustering. \\ 3. Correlated Brownian motions $W_i(t), Z_i(t)$ model joint uncertainty. \\ 4. Implied probabilities $p_i(t)$ derive from multinomial logistic transform.

## Variables

```json
[
  {
    "name": "L_i(t)",
    "meaning": "Log-odds ratio for outcome i vs reference outcome n",
    "unit": "Dimensionless"
  },
  {
    "name": "\\sigma_i(t)",
    "meaning": "Instantaneous volatility of log-odds",
    "unit": "1/\\sqrt{\\text{time}}"
  },
  {
    "name": "p_i(t)",
    "meaning": "Implied probability of outcome i",
    "unit": "Dimensionless"
  },
  {
    "name": "t",
    "meaning": "Time relative to event start",
    "unit": "Days"
  },
  {
    "name": "W_i(t), Z_i(t)",
    "meaning": "Correlated standard Brownian motions",
    "unit": "\\sqrt{\\text{time}}"
  }
]
```

## Theoretical algorithm

- 1. Initialize log-odds $L_i(0)$ from opening odds using $L_i(0) = \ln(p_i(0)/p_n(0))$
- 2. Set initial volatility $\sigma_i(0)$ via historical estimation or implied volatility
- 3. Specify correlation matrices $(\rho_{ij})$, $(\gamma_{ij})$, $(\eta_{ij})$
- 4. Evolve SDE system numerically (e.g., Euler-Maruyama) with time step $\Delta t$
- 5. Compute probabilities via softmax: $p_i(t) = \exp(L_i(t)) / (1 + \sum \exp(L_k(t)))$
- 6. Apply boundary conditions to ensure $p_i(t) \in (0,1)$ and $\sum p_i(t) \approx 1$

## Numeric examples

```json
[
  {
    "setup": "Binary match: Team A vs Team B. $t=0$, $T=1$ day. $p_A(0)=0.6$, $p_B(0)=0.4$. Parameters: $\\mu=0$, $\\sigma_0=0.2\\text{ day}^{-1/2}$, $\\alpha=0.3\\text{ day}^{-1/2}$, $\\gamma=-0.5$",
    "steps": "Euler step $\\Delta t=0.1$: Generate $dW=0.1$, $dZ = -0.5\\cdot0.1 + \\sqrt{1-0.25}\\cdot\\sqrt{0.1}\\cdot0.15 \\approx 0.0048$. Then $dL_A = 0.2\\cdot0.1=0.02$, $d\\sigma_A=0.3\\cdot0.2\\cdot0.0048\\approx0.0003$. New $L_A=0.405+0.02=0.425$ ($p_A=\\frac{e^{0.425}}{1+e^{0.425}} \\approx 0.605$)",
    "expected": "Probability surface shows $p_A$ increasing from 0.60 to 0.61±0.02 with volatility decay"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Volatility and Local Volatility", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Hull, J.C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/9781118958264", "doi": "10.1002/9781118958264", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The SABR Model", "doi": "", "status": "pending_verification"}
- {"title": "Hagan, P.S., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/imafin/1.1.1", "doi": "10.1093/imafin/1.1.1", "status": "pending_verification"}
- {"title": "A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options", "authors": "Steven L. Heston", "year": 1993, "doi": "10.2307/2331355", "url": "https://doi.org/10.2307/2331355", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "No-Arbitrage and Market Microstructure: Models and Tests", "authors": "Rama Cont, Adrien de Larrard", "year": 2013, "doi": "10.1287/mnsc.1120.1617", "url": "https://doi.org/10.1287/mnsc.1120.1617", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Realized Kernels in the Presence of Microstructure Noise", "authors": "H. O. Hansen, Y. L. Lunde, A. Shephard", "year": 2006, "doi": "10.1093/rfs/hhl006", "url": "https://doi.org/10.1093/rfs/hhl006", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Nonparametric Approach to Estimate and Forecast Time-Varying Volatility", "authors": "Peter C. B. Phillips, Jun Yu", "year": 2011, "doi": "10.1007/s00181-011-0572-0", "url": "https://doi.org/10.1007/s00181-011-0572-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Managing Smile Risk", "authors": "Hagan, P.S. et al.", "year": 2002, "doi": "10.2139/ssrn.976358", "url": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=976358", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dynamic Forecasting of Football Match Results: An Ordered-Probit Approach", "authors": "Koopman, S.J., Lit, R.", "year": 2019, "doi": "10.1111/rssc.12306", "url": "https://rss.onlinelibrary.wiley.com/doi/abs/10.1111/rssc.12306", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\begin{aligned}\n&\\text{Price Uncertainty Surface } U(t,T,p) := \\sigma_{eff}^2(t,T,p) = \\underbrace{\\mathbb{E}\\Big[\\big(\\ln P_{T}-\\ln\\bar P_{t\\to T}(p)\\big)^2\\,\\Big|\\,\\mathcal{F}_t\\Big]}_{\\text{conditional log-price variance}}\\\\[6pt]\n&\\text{with } \\bar P_{t\\to T}(p) = P_t\\exp\\Big(\\int_t^T\\mu_s(p)\\,ds -\\tfrac12\\int_t^T\\nu_s(p)\\,ds\\Big),\\\\[4pt]\n&\\text{and the effective local variance decomposed as }\\sigma_{eff}^2(t,T,p)=\\underbrace{\\int_t^T v_s^{SV}(p)\\,ds}_{\\text{stochastic vol. term}}+\\underbrace{\\int_t^T v_s^{MM}(p)\\,ds}_{\\text{microstructure term}}+\\underbrace{\\gamma(p)\\,\\frac{1-e^{-\\kappa(p)(T-t)}}{\\kappa(p)}}_{\\text{mean-reversion residual}}.\\\\\n&\\text{Where } v_s^{SV}(p) \\text{ follows a Heston-type process conditioned on price band }p:\\quad dv_s^{SV}(p)=\\kappa(p)\\big(\\theta(p)-v_s^{SV}(p)\\big)ds+\\xi(p)\\sqrt{v_s^{SV}(p)}\\,dW_s^{(v)},\\\\[4pt]\n&\\text{and microstructure variance } v_s^{MM}(p)=\\alpha(p)\\lambda_s(p)^{-1}+\\beta(p)\\,\\mathrm{Var}\\big(\\Delta q_s\\big),\\\\[4pt]\n&\\text{observed mid-price } P_s,\\quad p\\in\\mathcal{P} \\text{ (price band / strike / market depth index)}.\n\\end{aligned}",
    "formula_name": "Price Uncertainty Surface (PUS) — Stochastic Volatility and Microstructure Combined Model"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{aligned} &dL_i(t) = \\mu_i(t)dt + \\sigma_i(t)dW_i(t) \\\\ &d\\sigma_i(t) = \\alpha_i \\sigma_i(t)dZ_i(t) \\\\ &\\mathbb{E}[dW_i(t)dW_j(t)] = \\rho_{ij}dt \\\\ &\\mathbb{E}[dW_i(t)dZ_j(t)] = \\gamma_{ij}dt \\\\ &\\mathbb{E}[dZ_i(t)dZ_j(t)] = \\eta_{ij}dt \\\\ &p_i(t) = \\frac{\\exp(L_i(t))}{1 + \\sum_{k=1}^{n-1} \\exp(L_k(t))} \\quad (i = 1,\\dots,n-1) \\end{aligned}",
    "formula_name": "Stochastic Log-Odds Dynamics with SABR-like Volatility"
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
      "qwen/qwen3.7-flash": "sigma(kt)=sigma_{atm}(1+\\beta_1frac{k-f}{f}+\\beta_2(frac{k-f}{f})^2+\\gammae^{-\\delta(\\ln(k/f))^2})",
      "openai/gpt-5-mini": "\\begin{aligned}&\\text{priceuncertaintysurface}u(ttp):=sigma_{eff}^2(ttp)=\\underbrace{\\mathbb{e}\\big[\\big(\\lnp_{t}-\\ln\\barp_{t\\tot}(p)\\big)^2\\\\big|\\\\mathcal{f}_t\\big]}_{\\text{conditionallog-pricevariance}}\\\\[6pt]&\\text{with}\\barp_{t\\tot}(p)=p_t\\exp\\big(int_t^tmu_s(p)\\ds-\\tfrac12int_t^t\\nu_s(p)\\ds\\big)\\\\[4pt]&\\text{andtheeffectivelocalvariancedecomposedas}sigma_{eff}^2(ttp)=\\underbrace{int_t^tv_s^{sv}(p)\\ds}_{\\text{stochasticvol.term}}+\\underbrace{int_t^tv_s^{mm}(p)\\ds}_{\\text{microstructureterm}}+\\underbrace{\\gamma(p)\\frac{1-e^{-\\kappa(p)(t-t)}}{\\kappa(p)}}_{\\text{mean-reversionresidual}}.\\\\&\\text{where}v_s^{sv}(p)\\text{followsaheston-typeprocessconditionedonpriceband}p:\\quaddv_s^{sv}(p)=\\kappa(p)\\big(\\theta(p)-v_s^{sv}(p)\\big)ds+\\xi(p)\\sqrt{v_s^{sv}(p)}\\dw_s^{(v)}\\\\[4pt]&\\text{andmicrostructurevariance}v_s^{mm}(p)=\\alpha(p)lambda_s(p)^{-1}+\\beta(p)\\\\mathrm{var}\\big(\\deltaq_s\\big)\\\\[4pt]&\\text{observedmid-price}p_s\\quadp\\in\\mathcal{p}\\text{(priceband/strike/marketdepthindex)}.\\end{aligned}",
      "deepseek/deepseek-r1-0528": "\\begin{aligned}&dl_i(t)=mu_i(t)dt+sigma_i(t)dw_i(t)\\\\&dsigma_i(t)=\\alpha_isigma_i(t)dz_i(t)\\\\&\\mathbb{e}[dw_i(t)dw_j(t)]=\\rho_{ij}dt\\\\&\\mathbb{e}[dw_i(t)dz_j(t)]=\\gamma_{ij}dt\\\\&\\mathbb{e}[dz_i(t)dz_j(t)]=\\eta_{ij}dt\\\\&p_i(t)=frac{\\exp(l_i(t))}{1+sum_{k=1}^{n-1}\\exp(l_k(t))}\\quad(i=1\\dotsn-1)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$f$",
        "$k$",
        "$sigma(kt)$",
        "$sigma_{atm}$"
      ],
      "openai/gpt-5-mini": [
        "\\alpha(p)",
        "\\beta(p)",
        "\\deltaq_s",
        "\\gamma(p)",
        "\\kappa(p)",
        "\\theta(p)",
        "\\varepsilon",
        "\\xi(p)",
        "lambda_s(p)",
        "p",
        "p_sp_tp_t",
        "t",
        "v_s^{mm}(p)",
        "v_s^{sv}(p)"
      ],
      "deepseek/deepseek-r1-0528": [
        "l_i(t)",
        "p_i(t)",
        "sigma_i(t)",
        "t",
        "w_i(t)z_i(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1002/9781118958264",
        "10.1093/imafin/1.1.1",
        "authors",
        "doi",
        "haganp.s.etal.",
        "https://doi.org/10.1002/9781118958264",
        "https://doi.org/10.1093/imafin/1.1.1",
        "hullj.c.",
        "stochasticvolatilityandlocalvolatility",
        "thesabrmodel",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s00181-011-0572-0",
        "10.1093/rfs/hhl006",
        "10.1287/mnsc.1120.1617",
        "10.2307/2331355"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1111/rssc.12306",
        "10.2139/ssrn.976358"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.192",
      "openai/gpt-5-mini": "Total U ≈0.0032232+0.0002137+\\gamma(1-e^{-\\kappa\\tau})/\\kappa =0.0034369+0.001*(0.1515)/2=0.0034369+0.00007575=0.00351265. Annualized RMS vol over horizon ≈\\sqrt{U/\\tau}? If we want annualized variance per year this is U (variance-year fraction). The implied annualized volatility ≈\\sqrt{U/\\tau}=\\sqrt{0.00351265/0.08219}=\\sqrt{0.04274}=0.2067→20.67%.",
      "deepseek/deepseek-r1-0528": "Probability surface shows $p_A$ increasing from 0.60 to 0.61±0.02 with volatility decay"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

