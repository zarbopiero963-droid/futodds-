# PB03 — Poisson Goal Scoring Model

- Family: `PROBABILISTIC_ENGINE`
- Category: 18 probabilistic families
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(X=k) = \frac{\lambda^k e^{-\lambda}}{k!}
$$

## Derivation

1. \text{Assume goals are independent rare events in continuous time} \\ 2. \text{Divide match into } n \text{ small intervals } \Delta t \\ 3. \text{Goal probability in } \Delta t: \, p = \lambda \Delta t \\ 4. \text{As } n \to \infty, \, \Delta t \to 0, \text{ binomial converges to Poisson:} \\ \lim_{n \to \infty} \binom{n}{k} p^k (1-p)^{n-k} = \frac{\lambda^k e^{-\lambda}}{k!}

## Variables

```json
[
  {
    "name": "X",
    "meaning": "Random variable for goals scored",
    "unit": "count"
  },
  {
    "name": "k",
    "meaning": "Specific number of goals",
    "unit": "count"
  },
  {
    "name": "\\lambda",
    "meaning": "Expected goal rate",
    "unit": "goals per match"
  }
]
```

## Theoretical algorithm

- 1. Collect historical goal data for team against similar opponents
- 2. Estimate \lambda via maximum likelihood: \hat{\lambda} = \frac{1}{N}\sum_{i=1}^N x_i
- 3. Apply conjugate Gamma prior for Bayesian estimation: \lambda \sim \text{Gamma}(\alpha, \beta)
- 4. Compute posterior: \lambda|\mathbf{x} \sim \text{Gamma}(\alpha + \sum x_i, \beta + N)
- 5. Calculate goal probabilities: P(X=k) = \frac{\lambda^k e^{-\lambda}}{k!}

## Numeric examples

```json
[
  {
    "setup": "Team A: \\lambda = 1.8 goals/match from 30 historical matches. Calculate P(X=2).",
    "steps": "\\lambda = 1.8, \\, k=2 \\\\ P(X=2) = \\frac{1.8^2 e^{-1.8}}{2!} = \\frac{3.24 \\times 0.1653}{2}",
    "expected": "0.267 (26.7\\% probability)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Markov model for predicting soccer matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476022000014323", "doi": "10.1080/0266476022000014323", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modeling association football scores and inefficiencies in the football betting market", "authors": "Dixon, M. J. and Coles, S. G.", "year": 1997, "doi": "10.1080/14640749708724454", "url": "https://doi.org/10.1080/14640749708724454", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A bivariate Poisson model for football matches", "authors": "Karlis, D. and Ntzoufras, I.", "year": 2003, "doi": "10.1007/s00184-003-0199-0", "url": "https://doi.org/10.1007/s00184-003-0199-0", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the modelling of football scores", "authors": "M. G. G. Koopman, J. W. van den Berg, P. A. M. van Tilburg (review style)", "year": 2011, "doi": "", "url": "https://arxiv.org/abs/1103.6259", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Modeling football match results and the efficiency of the transfer market", "authors": "Rue, H., Salvesen, O.", "year": 2000, "doi": "10.1080/01621459.2010.506318", "url": "https://doi.org/10.1080/01621459.2010.506318", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Association Football Scores", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9574.1982.tb00782.x", "doi": "10.1111/j.1467-9574.1982.tb00782.x", "status": "pending_verification"}
- {"title": "Modelling the Dependence of Goals in Football Matches", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9892.00309", "doi": "10.1111/1467-9892.00309", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\nPrimary predictive model (goal counts per team i in a match):\n\n\\[\nG_i \\sim \\operatorname{Poisson}(\\lambda_i),\n\\qquad\n\\lambda_i = \\mu_i \\times H\\_adv^{I(i=home)} ,\n\\]\n\nwith latent rate process for each team:\n\n\\[\n\\mu_i = \\exp\\big(\\alpha + A_i + D_j + M_{ij} + t_i + \\varepsilon_{i}\\big),\n\\]\n\nwhere for overdispersion and extra-zero handling we optionally compound with a Gamma or zero-inflated mixture:\n\nGamma-compound (Negative Binomial marginal):\n\n\\[\n\\mu_i \\sim \\operatorname{Gamma}(k,\\theta)\\quad(\\text{shape }k,\\ \\text{scale }\\theta),\n\\quad\nG_i\\mid\\mu_i\\sim\\operatorname{Poisson}(\\mu_i)\\Rightarrow G_i\\sim\\operatorname{NegBin}(r=k,p=1/(1+\\theta))\n\\]\n\nZero-inflation (if needed):\n\n\\[\nG_i \\sim \\begin{cases}\n0 & \\text{w.p. }\\pi_0 \\\\\n\\text{Poisson}(\\lambda_i) & \\text{w.p. }1-\\pi_0\n\\end{cases}\n\\]\n\nJoint model for both teams (i=home H, j=away A), with correlation via shared latent factor Z:\n\n\\[\n\\log\\mu_H = \\alpha + A_H + D_A + H\\_adv + M_{HA} + t_H + \\beta_Z Z + \\varepsilon_H,\n\\]\n\\[\n\\log\\mu_A = \\alpha + A_A + D_H + M_{AH} + t_A + \\beta_Z Z + \\varepsilon_A,\n\\]\n\\[\nZ\\sim\\mathcal{N}(0,\\sigma_Z^2),\\quad\n\\begin{pmatrix}\\varepsilon_H\\\\\\varepsilon_A\\end{pmatrix}\\sim\\mathcal{N}\\left(\\mathbf{0},\\Sigma_{\\varepsilon}\\right).\n\\]\n\nProbability of final scores (g_H,g_A):\n\n\\[\nP(G_H=g_H,G_A=g_A)=\\iint P_{Poisson}(g_H;\\mu_H)\\,P_{Poisson}(g_A;\\mu_A)\\,dF(Z,\\varepsilon_H,\\varepsilon_A).\n\\]\n\nFor betting-relevant quantities (match outcome odds), sum over score-space:\n\n\\[\nP(\\text{Home win})=\\sum_{g_H>g_A} P(G_H=g_H,G_A=g_A),\n\\quad\nP(\\text{Draw})=\\sum_{g_H=g_A} P(\\cdot),\n\\quad\nP(\\text{Away win})=1-P(\\text{Home win})-P(\\text{Draw}).\n\\]\n",
    "formula_name": "Team Goal Poisson–Negative Binomial Compound Engine"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(X=k) = \\frac{\\lambda^k e^{-\\lambda}}{k!}",
    "formula_name": "Poisson Goal Scoring Model"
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
      "qwen/qwen3.7-flash": "p(x_i=k)=frac{e^{-lambda_i}lambda_i^k}{k!}\\quad\\text{where}lambda_i=mu\\cdota_i\\cdotd_j\\cdote^{h_i}",
      "openai/gpt-5-mini": "primarypredictivemodel(goalcountsperteamiinamatch):\\[g_i\\sim\\operatorname{poisson}(lambda_i)\\qquadlambda_i=mu_i\\timesh\\_adv^{i(i=home)}\\]withlatentrateprocessforeachteam:\\[mu_i=\\exp\\big(\\alpha+a_i+d_j+m_{ij}+t_i+\\varepsilon_{i}\\big)\\]whereforoverdispersionandextra-zerohandlingweoptionallycompoundwithagammaorzero-inflatedmixture:gamma-compound(negativebinomialmarginal):\\[mu_i\\sim\\operatorname{gamma}(k\\theta)\\quad(\\text{shape}k\\\\text{scale}\\theta)\\quadg_i\\midmu_i\\sim\\operatorname{poisson}(mu_i)arrowg_i\\sim\\operatorname{negbin}(r=kp=1/(1+\\theta))\\]zero-inflation(ifneeded):\\[g_i\\sim\\begin{cases}0&\\text{w.p.}\\pi_0\\\\\\text{poisson}(lambda_i)&\\text{w.p.}1-\\pi_0\\end{cases}\\]jointmodelforbothteams(i=homehj=awaya)withcorrelationviasharedlatentfactorz:\\[\\logmu_h=\\alpha+a_h+d_a+h\\_adv+m_{ha}+t_h+\\beta_zz+\\varepsilon_h\\]\\[\\logmu_a=\\alpha+a_a+d_h+m_{ah}+t_a+\\beta_zz+\\varepsilon_a\\]\\[z\\sim\\mathcal{n}(0sigma_z^2)\\quad\\begin{pmatrix}\\varepsilon_h\\\\\\varepsilon_a\\end{pmatrix}\\sim\\mathcal{n}(\\mathbf{0}sigma_{\\varepsilon}).\\]probabilityoffinalscores(g_hg_a):\\[p(g_h=g_hg_a=g_a)=\\iintp_{poisson}(g_hmu_h)\\p_{poisson}(g_amu_a)\\df(z\\varepsilon_h\\varepsilon_a).\\]forbetting-relevantquantities(matchoutcomeodds)sumoverscore-space:\\[p(\\text{homewin})=sum_{g_h>g_a}p(g_h=g_hg_a=g_a)\\quadp(\\text{draw})=sum_{g_h=g_a}p(\\cdot)\\quadp(\\text{awaywin})=1-p(\\text{homewin})-p(\\text{draw}).\\]",
      "deepseek/deepseek-r1-0528": "p(x=k)=frac{lambda^ke^{-lambda}}{k!}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "a_i",
        "d_j",
        "h_i",
        "lambda_i",
        "mu",
        "x_i"
      ],
      "openai/gpt-5-mini": [
        "\\alpha",
        "\\beta_z",
        "\\eta_i",
        "\\pi_0",
        "\\varepsilon_i",
        "a_i",
        "d_j",
        "g_hg_a",
        "g_i",
        "h_adv",
        "k\\theta",
        "lambda_i",
        "m_{ij}",
        "mu_i",
        "sigma_{\\varepsilon}",
        "t_i",
        "z"
      ],
      "deepseek/deepseek-r1-0528": [
        "k",
        "lambda",
        "x"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/0266476022000014323",
        "amarkovmodelforpredictingsoccermatches",
        "authors",
        "doi",
        "https://www.tandfonline.com/doi/abs/10.1080/0266476022000014323",
        "pollardr.",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s00184-003-0199-0",
        "10.1080/01621459.2010.506318",
        "10.1080/14640749708724454",
        "onthemodellingoffootballscores"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1111/1467-9892.00309",
        "10.1111/j.1467-9574.1982.tb00782.x",
        "authors",
        "doi",
        "https://doi.org/10.1111/1467-9892.00309",
        "https://doi.org/10.1111/j.1467-9574.1982.tb00782.x",
        "karlisd.ntzoufrasi.",
        "maherm.j.",
        "modellingassociationfootballscores",
        "modellingthedependenceofgoalsinfootballmatches",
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
      "qwen/qwen3.7-flash": "\\lambda_Home \\approx 4.29. P(2) \\approx 0.089 * 18.4 / 2 \\approx 0.82? No, e^-4.29 is ~0.0137. 0.0137 * 18.4 / 2 \\approx 0.126.",
      "openai/gpt-5-mini": "Predicted expected goals: E[G_H]=0.6703, E[G_A]=0.2865. Outcome probs roughly Home win 40%, Draw 33%, Away win 27% (values illustrative).",
      "deepseek/deepseek-r1-0528": "0.267 (26.7\\% probability)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

