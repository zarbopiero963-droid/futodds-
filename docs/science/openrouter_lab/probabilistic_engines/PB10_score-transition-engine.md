# PB10 — Continuous-Time Markov Chain Score Transition Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P_{ij}(t) = \exp\left(\int_0^t Q(s)  ds\right) \quad \text{where} \quad Q(t) = \begin{pmatrix} q_{00}(t) & q_{01}(t) & \cdots \\ q_{10}(t) & q_{11}(t) & \cdots \\ \vdots & \vdots & \ddots \end{pmatrix}
$$

## Derivation

1. \text{Define state space } S = \{(m,n) | m \geq 0, n \geq 0\} \text{ for home/away goals}\\2. \text{Assume goal arrivals follow inhomogeneous Poisson processes:}\\ \lambda_h(t), \lambda_a(t) \text{ as scoring intensities}\\3. \text{Construct generator matrix } Q(t) \text{ with:}\\ q_{(m,n)\to(m+1,n)} = \lambda_h(t), \\ q_{(m,n)\to(m,n+1)} = \lambda_a(t), \\ q_{ii} = -\sum_{j \neq i} q_{ij}\\4. \text{Solve Kolmogorov forward equation: } \frac{dP(t)}{dt} = P(t)Q(t)

## Variables

```json
[
  {
    "name": "P_{ij}(t)",
    "meaning": "Transition probability from state i to j in time t",
    "unit": "dimensionless"
  },
  {
    "name": "Q(t)",
    "meaning": "Generator matrix at time t",
    "unit": "s⁻¹"
  },
  {
    "name": "\\lambda_h(t)",
    "meaning": "Home team scoring intensity",
    "unit": "goals·s⁻¹"
  },
  {
    "name": "\\lambda_a(t)",
    "meaning": "Away team scoring intensity",
    "unit": "goals·s⁻¹"
  }
]
```

## Theoretical algorithm

- 1. Discretize match into k time intervals [t₀, t₁], ..., [t_{k-1}, t_k]
- 2. Estimate λ_h(t), λ_a(t) for each interval via historical data
- 3. Construct Q matrix for each interval assuming constant λ
- 4. Compute transition matrix: P(t) = expm(∫Q(s)ds)
- 5. Propagate state probabilities: π(t+Δt) = π(t)P(t, t+Δt)

## Numeric examples

```json
[
  {
    "setup": "t=30min, score=0-0, λ_h=0.03 goals/min, λ_a=0.02 goals/min",
    "steps": "Compute P(0-0→1-0) in Δt=1min: 1 - exp(-0.03*1) ≈ 0.0296",
    "expected": "Probability of 1-0 at 31min: 0.0296"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Matches Using a Bivariate Poisson Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karol, M.", "doi": "", "status": "pending_verification"}
- {"title": "Bakun, B.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10988-010-9073-4", "doi": "10.1007/s10988-010-9073-4", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Stochastic Processes and Applications to Diffusion Processes", "doi": "", "status": "pending_verification"}
- {"title": "Oksendal, B.", "doi": "", "status": "pending_verification"}
- {"title": "10.7551/mitpress/3253.001.0001", "doi": "10.7551/mitpress/3253.001.0001", "status": "pending_verification"}
- {"title": "A Cox process model for the occurrence of goals in football matches", "authors": "D. Dixon, S. Coles", "year": 1997, "doi": "10.1111/1467-9868.00178", "url": "https://doi.org/10.1111/1467-9868.00178", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Hawkes processes in finance and sports: an overview", "authors": "A. Laub, T. Lux", "year": 2015, "doi": "10.1007/s10985-015-9290-8", "url": "https://doi.org/10.1007/s10985-015-9290-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Time-rescaling theorem and goodness-of-fit for point processes", "authors": "O. Brown,  E. Brown", "year": 2009, "doi": "10.1007/978-3-540-74686-7_11", "url": "https://doi.org/10.1007/978-3-540-74686-7_11", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling association football scores", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664769723828", "doi": "10.1080/02664769723828", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }S_t=(G^A_t,G^B_t)\\text{ be goals of teams A,B at time }t. \\\\ \n\\text{Model: }\\quad G^A_t\\sim\\text{Nonhomogeneous Poisson process with intensity }\\lambda_A(t|\\mathcal{H}_t), \\\\ \nG^B_t\\sim\\text{Nonhomogeneous Poisson process with intensity }\\lambda_B(t|\\mathcal{H}_t), \\\\ \n\\lambda_A(t|\\mathcal{H}_t)=\\exp\\big(\\beta_{0}^A+\\beta_{1}^A x_A(t)+\\beta_{2}^A x_B(t)+\\gamma^A I_{lead}(t)+\\nu^A(t)\\big), \\\\ \n\\lambda_B(t|\\mathcal{H}_t)=\\exp\\big(\\beta_{0}^B+\\beta_{1}^B x_B(t)+\\beta_{2}^B x_A(t)+\\gamma^B I_{lead}(t)+\\nu^B(t)\\big), \\\\ \n\\text{where }\\nu^{A,B}(t)\\text{ are latent Gaussian processes (time-varying frailty): }\\\\ \n\\nu(t)\\sim\\mathcal{GP}(0,k(\\cdot,\\cdot;\\theta)), \\\n\\\\ \n\\text{Likelihood increment for small }\\Delta t:\\quad P(\\Delta G^A_t=1)\\approx\\lambda_A(t)\\Delta t,\\; P(\\Delta G^A_t\\ge2)=o(\\Delta t). \\\\ \n\\text{Score-transition kernel between score states }s=(g_A,g_B)\\text{ and }s'=(g'_A,g'_B):\\\\ \nP_{s\\to s'}(t,\\Delta t)=\\begin{cases} \n\\exp\\big(-\\int_t^{t+\\Delta t}(\\lambda_A(u)+\\lambda_B(u))du\\big) & s'=s,\\\\\n\\int_t^{t+\\Delta t}\\lambda_A(u)\\exp\\big(-\\int_t^{u}(\\lambda_A(v)+\\lambda_B(v))dv\\big)du & s'=(g_A+1,g_B),\\\\\n\\int_t^{t+\\Delta t}\\lambda_B(u)\\exp\\big(-\\int_t^{u}(\\lambda_A(v)+\\lambda_B(v))dv\\big)du & s'=(g_A,g_B+1),\\\\\no(\\Delta t) & \\text{otherwise.} \\end{cases}",
    "formula_name": "Score Transition Engine — Markov/Poisson Mixture Model for Score Evolution"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P_{ij}(t) = \\exp\\left(\\int_0^t Q(s)  ds\\right) \\quad \\text{where} \\quad Q(t) = \\begin{pmatrix} q_{00}(t) & q_{01}(t) & \\cdots \\\\ q_{10}(t) & q_{11}(t) & \\cdots \\\\ \\vdots & \\vdots & \\ddots \\end{pmatrix}",
    "formula_name": "Continuous-Time Markov Chain Score Transition Model"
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
      "qwen/qwen3.7-flash": "\\mathbf{p}(t)=\\exp(\\mathbf{q}t)=sum_{k=0}^{\\infty}frac{(\\mathbf{q}t)^k}{k!}",
      "openai/gpt-5-mini": "\\text{let}s_t=(g^a_tg^b_t)\\text{begoalsofteamsabattime}t.\\\\\\text{model:}\\quadg^a_t\\sim\\text{nonhomogeneouspoissonprocesswithintensity}lambda_a(t|\\mathcal{h}_t)\\\\g^b_t\\sim\\text{nonhomogeneouspoissonprocesswithintensity}lambda_b(t|\\mathcal{h}_t)\\\\lambda_a(t|\\mathcal{h}_t)=\\exp\\big(\\beta_{0}^a+\\beta_{1}^ax_a(t)+\\beta_{2}^ax_b(t)+\\gamma^ai_{lead}(t)+\\nu^a(t)\\big)\\\\lambda_b(t|\\mathcal{h}_t)=\\exp\\big(\\beta_{0}^b+\\beta_{1}^bx_b(t)+\\beta_{2}^bx_a(t)+\\gamma^bi_{lead}(t)+\\nu^b(t)\\big)\\\\\\text{where}\\nu^{ab}(t)\\text{arelatentgaussianprocesses(time-varyingfrailty):}\\\\\\nu(t)\\sim\\mathcal{gp}(0k(\\cdot\\cdot\\theta))\\\\\\\\text{likelihoodincrementforsmall}\\deltat:\\quadp(\\deltag^a_t=1)\\approxlambda_a(t)\\deltat\\p(\\deltag^a_t\\ge2)=o(\\deltat).\\\\\\text{score-transitionkernelbetweenscorestates}s=(g_ag_b)\\text{and}s'=(g'_ag'_b):\\\\p_{s\\tos'}(t\\deltat)=\\begin{cases}\\exp\\big(-int_t^{t+\\deltat}(lambda_a(u)+lambda_b(u))du\\big)&s'=s\\\\int_t^{t+\\deltat}lambda_a(u)\\exp\\big(-int_t^{u}(lambda_a(v)+lambda_b(v))dv\\big)du&s'=(g_a+1g_b)\\\\int_t^{t+\\deltat}lambda_b(u)\\exp\\big(-int_t^{u}(lambda_a(v)+lambda_b(v))dv\\big)du&s'=(g_ag_b+1)\\\\o(\\deltat)&\\text{otherwise.}\\end{cases}",
      "deepseek/deepseek-r1-0528": "p_{ij}(t)=\\exp(int_0^tq(s)ds)\\quad\\text{where}\\quadq(t)=\\begin{pmatrix}q_{00}(t)&q_{01}(t)&\\cdots\\\\q_{10}(t)&q_{11}(t)&\\cdots\\\\\\vdots&\\vdots&\\ddots\\end{pmatrix}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathbf{p}(t)",
        "\\mathbf{q}",
        "lambda_a(t)",
        "lambda_b(t)",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\beta^a\\beta^b\\gamma^{ab}",
        "\\deltat",
        "\\nu^{ab}(t)",
        "i_{lead}(t)",
        "k(\\cdot\\cdot\\theta)",
        "lambda_a(t|\\mathcal{h}_t)lambda_b(t|\\mathcal{h}_t)",
        "s_t=(g^a_tg^b_t)",
        "t",
        "x_a(t)x_b(t)"
      ],
      "deepseek/deepseek-r1-0528": [
        "lambda_a(t)",
        "lambda_h(t)",
        "p_{ij}(t)",
        "q(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10988-010-9073-4",
        "10.7551/mitpress/3253.001.0001",
        "authors",
        "bakunb.",
        "doi",
        "https://doi.org/10.7551/mitpress/3253.001.0001",
        "https://link.springer.com/article/10.1007/s10988-010-9073-4",
        "karolm.",
        "modellingassociationfootballmatchesusingabivariatepoissondistribution",
        "oksendalb.",
        "stochasticprocessesandapplicationstodiffusionprocesses",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-540-74686-7_11",
        "10.1007/s10985-015-9290-8",
        "10.1111/1467-9868.00178"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1080/02664769723828",
        "authors",
        "dixoncoles",
        "doi",
        "https://doi.org/10.1080/02664769723828",
        "modellingassociationfootballscores",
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
      "qwen/qwen3.7-flash": "Approximate $P(1,0) \\approx 0.28$, $P(0,0) \\approx 0.12$, $P(1,1) \\approx 0.22$.",
      "openai/gpt-5-mini": "Over 10-min window with A leading, P(no goal)=0.313, P(A scores exactly once)≈0.310, P(B exactly once)≈0.377.",
      "deepseek/deepseek-r1-0528": "Probability of 1-0 at 31min: 0.0296"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

