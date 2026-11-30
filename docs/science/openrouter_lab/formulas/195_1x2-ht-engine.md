# 195 — Poisson-Goal 1X2 Half-Time Model with Two-Period (HT/FT) Dependent Structure via Bivariate Poisson and Conditional Updating

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Model periodized into first half (0-45) and second half (46-90). Let }\lambda_H^{(1)},\lambda_A^{(1)}\text{ and }\lambda_H^{(2)},\lambda_A^{(2)} \\
\lambda_H^{(p)} = T_p\exp(\mu_p + h_p + a_H^{(p)} - d_A^{(p)}),\quad \lambda_A^{(p)} = T_p\exp(\mu_p + a_A^{(p)} - d_H^{(p)}),\quad p\in\{1,2\} \\
P_{HT}(i,j)=\sum_{k=0}^{\infty}\sum_{\ell=0}^{\infty} P^{(1)}(i,j) ,\quad P^{(1)}(i,j)=e^{-\lambda_H^{(1)}}\frac{(\lambda_H^{(1)})^{i}}{i!} e^{-\lambda_A^{(1)}}\frac{(\lambda_A^{(1)})^{j}}{j!} \\
\text{(For HT market probabilities use }P^{(1)}\text{ directly: }P_{HT}(Home)=\sum_{i>j}P^{(1)}(i,j),\; P_{HT}(Draw)=\sum_{i=j}P^{(1)}(i,i))\\
\text{To link HT to FT and model dependence, use bivariate Poisson with covariance }\theta^{(p)}:\;P(i,j)=e^{-(\lambda_1+\lambda_2+\theta)}\sum_{k=0}^{\min(i,j)}\frac{\lambda_1^{i-k}\lambda_2^{j-k}\theta^{k}}{(i-k)!(j-k)!k!}.
$$

## Derivation

1) Half-time (HT) market concerns goals observed in first 45 minutes. Under Poisson assumption restricted to p=1 period with duration T_1 (e.g., 45 minutes), goals are Poisson with means \lambda^{(1)} computed as in FT model but using period-specific baseline \mu_1 and possibly different home advantage h_1.\\
2) If independence between halves is assumed, the first half distribution suffices for HT market predictions. But empirical evidence shows correlation between halves (lead, momentum), so model dependence is introduced via bivariate Poisson or through hierarchical linking of parameters between periods: a^{(2)} = a^{(1)} + \delta_a where \delta captures tactical adjustments.\\
3) For direct HT probabilities, use P^{(1)}(i,j) = Poisson(\lambda_H^{(1)};i)Poisson(\lambda_A^{(1)};j). Summing as in FT gives HT 1X2 probabilities.\\
4) For calibrating HT in relation to FT or for markets that pay HT/FT, incorporate dependence by treating second-half rates conditional on first-half score: adjust \lambda^{(2)} by state-dependent covariates (e.g., leading team reduces attack rate) or use full-match bivariate Poisson with covariance components across periods.\\
5) Estimation: maximize joint likelihood across matches of product of period likelihoods with coupling terms or estimate period parameters separately with shrinkage.

## Variables

```json
[
  {
    "name": "\\lambda_H^{(1)}",
    "meaning": "expected home goals in first half",
    "unit": "goals (count)"
  },
  {
    "name": "\\lambda_A^{(1)}",
    "meaning": "expected away goals in first half",
    "unit": "goals (count)"
  },
  {
    "name": "\\lambda_H^{(2)},\\lambda_A^{(2)}",
    "meaning": "expected goals in second half (46-90) possibly conditional",
    "unit": "goals (count)"
  },
  {
    "name": "T_p",
    "meaning": "duration of period p (minutes) or unit-normalized",
    "unit": "minutes or dimensionless"
  },
  {
    "name": "\\theta^{(p)}",
    "meaning": "bivariate Poisson covariance parameter in period p representing shared shocks",
    "unit": "goals (counts) covariance term"
  },
  {
    "name": "i,j",
    "meaning": "goals by home and away in first half",
    "unit": "goals (counts)"
  }
]
```

## Theoretical algorithm

- 1. Collect half-time goal counts and associated covariates for historical matches (goals per half).
- 2. Decide modeling approach: independent Poisson for HT (simplest) or bivariate/conditional model for dependence with FT.
- 3. Specify parameterization for first-half rates: choose \mu_1, h_1, a^{(1)}, d^{(1)} with priors/hierarchical structure.
- 4. Estimate parameters by maximizing likelihood across first-half observations or via Bayesian inference; if coupling to FT, estimate joint likelihood across halves with linking penalties.
- 5. For a given upcoming match, compute \lambda_H^{(1)}, \lambda_A^{(1)} and derive P(HT home win), P(HT draw), P(HT away win) by summing Poisson probabilities over i,j regions.
- 6. If modeling HT->FT dependence (e.g., HT/FT market), compute conditional second-half rates adjusted by first-half score states and integrate over possible first-half outcomes.
- 7. Optionally calibrate using observed HT frequencies and apply recalibration if miscalibrated.
- 8. For LIVE HT market during match (before half ends), update remaining time fraction and expected goals proportionally; adjust for in-play covariates (cards, injuries).

## Numeric examples

```json
[
  {
    "setup": "Model first half only (T_1=1 unit = first-half). Estimated parameters: \\mu_1=\\log(1.0)=0, h_1=0.12, a_H^{(1)}=0.10, d_A^{(1)}=0.05, a_A^{(1)}=-0.05, d_H^{(1)}=0.08.",
    "steps": "Compute \\lambda_H^{(1)}=exp(0 + 0.12 + 0.10 - 0.05)=exp(0.17)=1.185. \\lambda_A^{(1)}=exp(0 -0.05 -0.08)=exp(-0.13)=0.878. Joint P(1-0)=Poisson(1.185;1)*Poisson(0.878;0)=e^{-1.185}1.185^1/1!*e^{-0.878}=e^{-2.063}*1.185=0.1267. Compute draw probability P(0,0)=e^{-1.185-0.878}=e^{-2.063}=0.1272. Summing P(i>j) for i,j up to 4 yields P(HT Home)≈0.39, P(HT Draw)≈0.33, P(HT Away)≈0.28.",
    "expected": "Predicted HT 1X2 roughly Home 39%, Draw 33%, Away 28%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Half-Time/Full-Time Outcome Prediction in Association Football", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/026404102320683579", "doi": "10.1080/026404102320683579", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Modelling of Football Results", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, F.B., Loukas, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476002000066121", "doi": "10.1080/0266476002000066121", "status": "pending_verification"}
- {"title": "Modeling football scores and inefficiencies in the football betting market", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0167-7152(97)00069-0", "doi": "10.1016/S0167-7152(97)00069-0", "status": "pending_verification"}
- {"title": "Bivariate Poisson and elliptical models for football scores", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/0266476031000117088", "doi": "10.1080/0266476031000117088", "status": "pending_verification"}
- {"title": "Predicting the outcome of football matches: A comparative study of models and their accuracy", "doi": "", "status": "pending_verification"}
- {"title": "Baio, G., Blangiardo, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.4077", "doi": "10.1002/sim.4077", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Model periodized into first half (0-45) and second half (46-90). Let }\\lambda_H^{(1)},\\lambda_A^{(1)}\\text{ and }\\lambda_H^{(2)},\\lambda_A^{(2)} \\\\\n\\lambda_H^{(p)} = T_p\\exp(\\mu_p + h_p + a_H^{(p)} - d_A^{(p)}),\\quad \\lambda_A^{(p)} = T_p\\exp(\\mu_p + a_A^{(p)} - d_H^{(p)}),\\quad p\\in\\{1,2\\} \\\\\nP_{HT}(i,j)=\\sum_{k=0}^{\\infty}\\sum_{\\ell=0}^{\\infty} P^{(1)}(i,j) ,\\quad P^{(1)}(i,j)=e^{-\\lambda_H^{(1)}}\\frac{(\\lambda_H^{(1)})^{i}}{i!} e^{-\\lambda_A^{(1)}}\\frac{(\\lambda_A^{(1)})^{j}}{j!} \\\\\n\\text{(For HT market probabilities use }P^{(1)}\\text{ directly: }P_{HT}(Home)=\\sum_{i>j}P^{(1)}(i,j),\\; P_{HT}(Draw)=\\sum_{i=j}P^{(1)}(i,i))\\\\\n\\text{To link HT to FT and model dependence, use bivariate Poisson with covariance }\\theta^{(p)}:\\;P(i,j)=e^{-(\\lambda_1+\\lambda_2+\\theta)}\\sum_{k=0}^{\\min(i,j)}\\frac{\\lambda_1^{i-k}\\lambda_2^{j-k}\\theta^{k}}{(i-k)!(j-k)!k!}.",
    "formula_name": "Poisson-Goal 1X2 Half-Time Model with Two-Period (HT/FT) Dependent Structure via Bivariate Poisson and Conditional Updating"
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
      "qwen/qwen3.7-flash": "p_{ht}(1)=sum_{i=0}^{\\infty}sum_{j=0}^{i-1}g(ijmu_hmu_amu_{ha})\\quadp_{ht}(x)=sum_{i=0}^{\\infty}g(iimu_hmu_amu_{ha})\\quadp_{ht}(2)=sum_{i=0}^{\\infty}sum_{j=i+1}^{\\infty}g(ijmu_hmu_amu_{ha})",
      "openai/gpt-5-mini": "\\text{modelperiodizedintofirsthalf(0-45)andsecondhalf(46-90).let}lambda_h^{(1)}lambda_a^{(1)}\\text{and}lambda_h^{(2)}lambda_a^{(2)}\\\\lambda_h^{(p)}=t_p\\exp(mu_p+h_p+a_h^{(p)}-d_a^{(p)})\\quadlambda_a^{(p)}=t_p\\exp(mu_p+a_a^{(p)}-d_h^{(p)})\\quadp\\in\\{12\\}\\\\p_{ht}(ij)=sum_{k=0}^{\\infty}sum_{\\ell=0}^{\\infty}p^{(1)}(ij)\\quadp^{(1)}(ij)=e^{-lambda_h^{(1)}}frac{(lambda_h^{(1)})^{i}}{i!}e^{-lambda_a^{(1)}}frac{(lambda_a^{(1)})^{j}}{j!}\\\\\\text{(forhtmarketprobabilitiesuse}p^{(1)}\\text{directly:}p_{ht}(home)=sum_{i>j}p^{(1)}(ij)\\p_{ht}(draw)=sum_{i=j}p^{(1)}(ii))\\\\\\text{tolinkhttoftandmodeldependenceusebivariatepoissonwithcovariance}\\theta^{(p)}:\\p(ij)=e^{-(lambda_1+lambda_2+\\theta)}sum_{k=0}^{\\min(ij)}frac{lambda_1^{i-k}lambda_2^{j-k}\\theta^{k}}{(i-k)!(j-k)!k!}."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "ij",
        "mu_a",
        "mu_h",
        "mu_{ha}"
      ],
      "openai/gpt-5-mini": [
        "\\theta^{(p)}",
        "ij",
        "lambda_a^{(1)}",
        "lambda_h^{(1)}",
        "lambda_h^{(2)}lambda_a^{(2)}",
        "t_p"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/026404102320683579",
        "10.1080/0266476002000066121",
        "authors",
        "carlinf.b.loukasa.",
        "doi",
        "half-time/full-timeoutcomepredictioninassociationfootball",
        "https://doi.org/10.1080/026404102320683579",
        "https://doi.org/10.1080/0266476002000066121",
        "pollardr.",
        "statisticalmodellingoffootballresults",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sim.4077",
        "10.1016/s0167-7152(97)00069-0",
        "10.1080/0266476031000117088",
        "authors",
        "baiog.blangiardom.",
        "bivariatepoissonandellipticalmodelsforfootballscores",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1002/sim.4077",
        "https://doi.org/10.1016/s0167-7152(97)00069-0",
        "https://doi.org/10.1080/0266476031000117088",
        "karlisd.ntzoufrasi.",
        "modelingfootballscoresandinefficienciesinthefootballbettingmarket",
        "predictingtheoutcomeoffootballmatches:acomparativestudyofmodelsandtheiraccuracy",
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
      "qwen/qwen3.7-flash": "P_{HT}(1)=0.415, P_{HT}(X)=0.312, P_{HT}(2)=0.273",
      "openai/gpt-5-mini": "Predicted HT 1X2 roughly Home 39%, Draw 33%, Away 28%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

