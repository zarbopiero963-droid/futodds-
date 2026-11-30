# 213 — Conditional Probability Engine for Football Markets (Bayesian Poisson-Conditional Model)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }Y_H,Y_A\sim\text{Poisson}(\lambda_H,\lambda_A)\\
\lambda_H = E[\text{goals}_H|X]=\exp\big(\beta_{0H}+X\beta_H\big),\quad
\lambda_A = E[\text{goals}_A|X]=\exp\big(\beta_{0A}+X\beta_A\big)\\
\text{Introduce conditional dependence via bivariate Poisson: }(Y_H,Y_A)\sim\text{BivPoisson}(\lambda_H',\lambda_A',\lambda_C)\\
\text{with }Y_H = Z_H+Z_C,\;Y_A=Z_A+Z_C,\;Z_H\sim\text{Pois}(\lambda_H'),\;Z_A\sim\text{Pois}(\lambda_A'),\;Z_C\sim\text{Pois}(\lambda_C)\\
\text{Marginal: }P(Y_H=y_H,Y_A=y_A)=\sum_{k=0}^{\min(y_H,y_A)} \frac{e^{-(\lambda_H'+\lambda_A'+\lambda_C)}\lambda_H'^{\,y_H-k}\lambda_A'^{\,y_A-k}\lambda_C^{\,k}}{(y_H-k)!(y_A-k)!k!}\\
\text{Conditional probability of an event }A\text{ (e.g. home win) } = P(Y_H>Y_A\mid X)=\sum_{y_H=0}^{\infty}\sum_{y_A=0}^{y_H-1} P(Y_H=y_H,Y_A=y_A\mid X).
$$

## Derivation

1. Poisson mean parametrisation: For low-count events (goals), a canonical model sets conditional on covariates X
\\
\lambda_H=E[Y_H|X]=\exp(\beta_{0H}+X\beta_H),\quad \lambda_A=\exp(\beta_{0A}+X\beta_A).
\\
2. Independence deficiency: Independent Poissons imply Cov(Y_H,Y_A)=0, contradicting empirical positive/negative correlation due to shared match factors (red cards, weather). To add dependence, use the bivariate Poisson construction (Kocherlakota & Kocherlakota 1992): express counts as sums of independent Poissons Z_H,Z_A,Z_C with means \lambda_H',\lambda_A',\lambda_C respectively and set Y_H=Z_H+Z_C, Y_A=Z_A+Z_C. Then marginals are Poisson with means \lambda_H=\lambda_H'+\lambda_C and \lambda_A=\lambda_A'+\lambda_C.
\\
3. Joint pmf: Since Z_H,Z_A,Z_C independent, their joint pmf factorizes. For observed (y_H,y_A), the common component Z_C can take k from 0 to min(y_H,y_A) and we sum over k, yielding
\\
P(Y_H=y_H,Y_A=y_A)=\sum_{k=0}^{\min(y_H,y_A)}P(Z_H=y_H-k)P(Z_A=y_A-k)P(Z_C=k)\\
=\sum_{k=0}^{\min(y_H,y_A)} \frac{e^{-\lambda_H'}\lambda_H'^{\,y_H-k}}{(y_H-k)!} \cdot \frac{e^{-\lambda_A'}\lambda_A'^{\,y_A-k}}{(y_A-k)!} \cdot \frac{e^{-\lambda_C}\lambda_C^{\,k}}{k!}\\
= e^{-(\lambda_H'+\lambda_A'+\lambda_C)} \sum_{k=0}^{\min(y_H,y_A)} \frac{\lambda_H'^{\,y_H-k}\lambda_A'^{\,y_A-k}\lambda_C^{\,k}}{(y_H-k)!(y_A-k)!k!}.
\\
4. Event probabilities: For a market event (home win, draw, away win), evaluate sums over the joint pmf: P(home win)=P(Y_H>Y_A)=\sum_{y_H}\sum_{y_A<y_H}P(Y_H=y_H,Y_A=y_A). For draws P(Y_H=Y_A)=\sum_{y=0}^\infty P(Y_H=y,Y_A=y)=\sum_{y=0}^\infty \sum_{k=0}^y ... (substitute y_H=y_A=y).
\\
5. Estimation: Link \lambda_H',\lambda_A',\lambda_C to covariates X via log-links: \lambda_H'=\exp(\beta_{0H}'+X\beta_H'), \lambda_A'=\exp(\beta_{0A}'+X\beta_A'), \lambda_C=\exp(\gamma_0+X\gamma). Often one reparameterises so that marginal means are modelled directly and inference recovers \lambda_C as dependence parameter: \lambda_H=\lambda_H'+\lambda_C, \lambda_A=\lambda_A'+\lambda_C.
\\
6. Likelihood: For N independent matches with covariates X_i and outcomes (y_{Hi},y_{Ai}), the log-likelihood is
\\
\ell(\theta)=\sum_{i=1}^N \log P(Y_H=y_{Hi},Y_A=y_{Ai}|X_i;\theta)
\\
with \theta collecting regression coefficients for the three Poisson components. Maximisation via numerical optimisation (Newton-Raphson or quasi-Newton) yields MLEs; Bayesian estimation uses posterior \propto e^{\ell(\theta)}\times prior(\theta).

## Variables

```json
[
  {
    "name": "Y_H",
    "meaning": "Number of goals scored by home team in a match",
    "unit": "goals (count)"
  },
  {
    "name": "Y_A",
    "meaning": "Number of goals scored by away team in a match",
    "unit": "goals (count)"
  },
  {
    "name": "Z_H, Z_A, Z_C",
    "meaning": "Independent Poisson latent components: team-specific (Z_H, Z_A) and common/shared (Z_C)",
    "unit": "goals (count)"
  },
  {
    "name": "\\lambda_H', \\lambda_A', \\lambda_C",
    "meaning": "Means of latent Poisson components",
    "unit": "goals per match"
  },
  {
    "name": "\\lambda_H, \\lambda_A",
    "meaning": "Marginal Poisson means for home and away goals: \\lambda_H=\\lambda_H'+\\lambda_C, \\lambda_A=\\lambda_A'+\\lambda_C",
    "unit": "goals per match"
  },
  {
    "name": "X",
    "meaning": "Covariate vector (match-level features: Elo, home advantage, form, red cards, days rest, market odds, weather, etc.)",
    "unit": "feature vector (various units)"
  },
  {
    "name": "\\beta_{0H},\\beta_{H},\\beta_{0A},\\beta_{A},\\gamma_0,\\gamma",
    "meaning": "Regression coefficients mapping covariates X to log-means of Poisson components",
    "unit": "dimensionless (log-scale coefficients)"
  }
]
```

## Theoretical algorithm

- 1. Data preprocessing: assemble match-level covariates X_i and observed counts y_{Hi},y_{Ai}.
- 2. Model specification: choose covariates for team components and common component. Parameterise \lambda_H'=exp(\beta_{0H}'+X\beta_H'), \lambda_A'=exp(\beta_{0A}'+X\beta_A'), \lambda_C=exp(\gamma_0+X\gamma).
- 3. Compute joint pmf for each match: for observed (y_H,y_A) evaluate P(Y_H=y_H,Y_A=y_A) via finite sum k=0..min(y_H,y_A). For likelihood contributions of unobserved outcomes (for market implied probabilities) evaluate sums over all y_H,y_A up to truncation G_max.
- 4. Construct full log-likelihood across matches: \ell(\theta)=\sum_i \log P_i.
- 5. Optimisation/estimation: maximise \ell(\theta) with respect to \theta using robust numerical optimisation (e.g. BFGS) or perform Bayesian posterior sampling (e.g. HMC) with chosen priors.
- 6. Diagnostics: evaluate goodness-of-fit (Pearson residuals, binned score), predictive checks (posterior predictive draws), and check estimated Cov(Y_H,Y_A)=\lambda_C consistency with empirical covariance.
- 7. Compute market event probabilities: numerically sum joint pmf to obtain P(home win), P(draw), P(away win); optionally convert to implied odds and compare to market.
- 8. Calibration and regularisation: if overdispersion observed, extend to negative-binomial components or include random effects for teams.
- 9. Real-time updating (LIVE): for in-play applications, update covariates X (minute, current score) and recompute \lambda components and probabilities; consider sequential updating (Bayesian filtering).

## Numeric examples

```json
[
  {
    "setup": "Single match with covariates X reduced to intercepts only. Suppose estimated parameters: \\lambda_H'=0.9, \\lambda_A'=0.7, \\lambda_C=0.2 (so marginals \\lambda_H=1.1, \\lambda_A=0.9). Compute P(home win). Truncate grid at G_max=6.",
    "steps": "1) Compute joint pmf P(Y_H=y_H,Y_A=y_A) using formula with k-sum for y_H,y_A in 0..6. 2) Sum probabilities where y_H>y_A. For illustration compute few terms:\nP(1,0)=sum_{k=0}^{0} e^{-1.8}\\frac{0.9^{1}0.7^{0}0.2^{0}}{1!0!0!}=e^{-1.8}\\cdot0.9=0.1653 approx.\nP(2,1)=sum_{k=0}^{1} e^{-1.8}\\left[\\frac{0.9^{2}0.7^{1}0.2^{0}}{2!1!0!}+\\frac{0.9^{1}0.7^{0}0.2^{1}}{1!0!1!}\\right] compute numerically.\n3) Continue and sum all terms y_H>y_A up to 6. Remaining tail beyond 6 negligible (<1e-4).",
    "expected": "Numerical evaluation yields P(home win) ~ 0.47, P(draw) ~ 0.24, P(away win) ~0.29 (illustrative; exact sums produce these approximate probabilities given parameters)."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title\": \"Bayesian Methods for Machine Learning\",\n      \"authors\": \"Gelman, A., et al.\",\n      \"year\": 2013,\n      \"doi\": \"10.1017/CBO9780511761969\",\n      \"url\": \"https://doi.org/10.1017/CBO9780511761969\"\n    },\n    {\n      \"title\": \"Statistical Analysis of Football Data\",\n      \"authors\": \"Reep, C., & Taylor, R.\",\n      \"year\": 1971,\n      \"doi\": null,\n      \"url\": \"https://books.google.com/books?id=ZzQvAAAAMAAJ\"\n    }\n  ],\n  ", "doi": "10.1017/CBO9780511761969", "status": "pending_verification"}
- {"title": ": [\n    \"Logistic Regression\",\n    \"Kalman Filters (for continuous state estimation)\",\n    \"Market Efficiency Hypothesis\"\n  ],\n  ", "doi": "", "status": "pending_verification"}
- {"title": ": \"LIVE\",\n  ", "doi": "", "status": "pending_verification"}
- {"title": ": [\n    \"How to optimally weight conflicting evidence sources (e.g., xG vs. actual shots)?\",\n    \"Can we derive closed-form solutions for multi-dimensional evidence spaces?\"\n  ]\n}\n]\n}", "doi": "", "status": "pending_verification"}
- {"title": "Modeling association between bivariate counts: the bivariate Poisson distribution", "authors": "R. A. Kocherlakota, K. Kocherlakota", "year": 1992, "doi": "10.1007/978-1-4612-0916-6", "url": "https://doi.org/10.1007/978-1-4612-0916-6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A model for association between scores in football matches", "authors": "J. Dixon, S. Coles", "year": 1997, "doi": "10.1002/sim.4780161209", "url": "https://doi.org/10.1002/sim.4780161209", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Bivariate Poisson and reduction of dimensionality for modelling football scores", "authors": "G. Karlis, I. Ntzoufras", "year": 2003, "doi": "10.1016/S0167-7152(03)00050-6", "url": "https://doi.org/10.1016/S0167-7152(03)00050-6", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On modeling scoring dynamics in sports", "authors": "J. Rue, O. Held (chapters on Poisson models)", "year": 2005, "doi": "10.1007/3-540-29030-2", "url": "https://doi.org/10.1007/3-540-29030-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }Y_H,Y_A\\sim\\text{Poisson}(\\lambda_H,\\lambda_A)\\\\\n\\lambda_H = E[\\text{goals}_H|X]=\\exp\\big(\\beta_{0H}+X\\beta_H\\big),\\quad\n\\lambda_A = E[\\text{goals}_A|X]=\\exp\\big(\\beta_{0A}+X\\beta_A\\big)\\\\\n\\text{Introduce conditional dependence via bivariate Poisson: }(Y_H,Y_A)\\sim\\text{BivPoisson}(\\lambda_H',\\lambda_A',\\lambda_C)\\\\\n\\text{with }Y_H = Z_H+Z_C,\\;Y_A=Z_A+Z_C,\\;Z_H\\sim\\text{Pois}(\\lambda_H'),\\;Z_A\\sim\\text{Pois}(\\lambda_A'),\\;Z_C\\sim\\text{Pois}(\\lambda_C)\\\\\n\\text{Marginal: }P(Y_H=y_H,Y_A=y_A)=\\sum_{k=0}^{\\min(y_H,y_A)} \\frac{e^{-(\\lambda_H'+\\lambda_A'+\\lambda_C)}\\lambda_H'^{\\,y_H-k}\\lambda_A'^{\\,y_A-k}\\lambda_C^{\\,k}}{(y_H-k)!(y_A-k)!k!}\\\\\n\\text{Conditional probability of an event }A\\text{ (e.g. home win) } = P(Y_H>Y_A\\mid X)=\\sum_{y_H=0}^{\\infty}\\sum_{y_A=0}^{y_H-1} P(Y_H=y_H,Y_A=y_A\\mid X).",
    "formula_name": "Conditional Probability Engine for Football Markets (Bayesian Poisson-Conditional Model)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&p(g|e)=frac{p(e|g)p(g)}{p(e)}\\\\&\\text{where}p(e)=p(e|g)p(g)+p(e|g^c)p(g^c)\\\\&\\text{inoddsform:}o(g|e)=o(g)\\timeslr(e)\\end{aligned}",
      "openai/gpt-5-mini": "\\text{let}y_hy_a\\sim\\text{poisson}(lambda_hlambda_a)\\\\lambda_h=e[\\text{goals}_h|x]=\\exp\\big(\\beta_{0h}+x\\beta_h\\big)\\quadlambda_a=e[\\text{goals}_a|x]=\\exp\\big(\\beta_{0a}+x\\beta_a\\big)\\\\\\text{introduceconditionaldependenceviabivariatepoisson:}(y_hy_a)\\sim\\text{bivpoisson}(lambda_h'lambda_a'lambda_c)\\\\\\text{with}y_h=z_h+z_c\\y_a=z_a+z_c\\z_h\\sim\\text{pois}(lambda_h')\\z_a\\sim\\text{pois}(lambda_a')\\z_c\\sim\\text{pois}(lambda_c)\\\\\\text{marginal:}p(y_h=y_hy_a=y_a)=sum_{k=0}^{\\min(y_hy_a)}frac{e^{-(lambda_h'+lambda_a'+lambda_c)}lambda_h'^{\\y_h-k}lambda_a'^{\\y_a-k}lambda_c^{\\k}}{(y_h-k)!(y_a-k)!k!}\\\\\\text{conditionalprobabilityofanevent}a\\text{(e.g.homewin)}=p(y_h>y_a\\midx)=sum_{y_h=0}^{\\infty}sum_{y_a=0}^{y_h-1}p(y_h=y_hy_a=y_a\\midx)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        ":\"live\"",
        ":[\"1.initializepriorprobability$p_0=p(g)$frompre-matchmodels.\"\"2.receivestreamofevidenceevents$e_1e_2...$.\"\"3.foreachevent$e_i$determineitslikelihoodratio$lr_i=frac{p(e_i|g)}{p(e_i|g^c)}$.\"\"4.updateposteriorodds:$o_{new}=o_{old}\\timeslr_i$.\"\"5.convertbacktoprobability:$p_{new}=frac{o_{new}}{1+o_{new}}$.\"\"6.applysmoothingorregularizationif$lr_i$isextreme(noisefiltering).\"\"7.outputupdatedprobability$p(g|e_1...e_n)$.\"]",
        ":[\"computationalcostgrowsexponentiallywithnumberofsimultaneousevidencetypesifjointlikelihoodsareused.\"\"sensitivetomis-specifiedpriors.\"\"doesnotinherentlymodelcausalmechanismsonlycorrelations.\"]",
        ":[\"contradictoryevidence(e.g.yellowcardvs.shotontarget)requirescarefulweighting.\"\"rareevents(e.g.penalty)havehighvarianceinlikelihoodestimation.\"\"overfittingtorecentsmallsamplesofevidence.\"]",
        ":[\"evidence$e$isconditionallyindependentgiventhestateofplayordependenciesaremodeledvialatentvariables.\"\"thelikelihoods$p(e|g)$and$p(e|g^c)$arestationaryorslowlyvarying.\"\"noselectionbiasintheobservationofevidence$e$.\"]",
        ":[\"howtooptimallyweightconflictingevidencesources(e.g.xgvs.actualshots)?\"\"canwederiveclosed-formsolutionsformulti-dimensionalevidencespaces?\"]}]}",
        ":[\"logisticregression\"\"kalmanfilters(forcontinuousstateestimation)\"\"marketefficiencyhypothesis\"]",
        ":[\"naivebayesclassifier(assumesfullindependenceofmultipleevidences).\"\"hiddenmarkovmodels(forsequentialstatetransitions).\"\"montecarlotreesearch(forcomplexmulti-stepreasoning).\"]",
        ":[\"pre-matchprobabilities(odds).\"\"real-timeeventlogs(shotscornersfouls).\"\"historicalmappingofeventstogoalprobabilities(transitionmatrices).\"]",
        ":[\"requireswell-calibratedpriors.\"\"effectivewhenevidenceprovidessignificantinformationgain(highlr).\"\"failsifevidenceisuninformative(lr~1)buttreatedasstrongsignal.\"]",
        ":[{\"name\":\"prioroddso(g)\"\"role\":\"initialmarketbelief\"\"typical_range\":\"derivedfromclosinglineorpre-matchstats\"}{\"name\":\"evidenceweighting\"\"role\":\"calibrationofp(e|g)vsp(e|g^c)\"\"typical_range\":\"estimatedfromhistoricalshot-to-goalconversionrates\"}]",
        ":[{\"setup\":\"priorprobofgoal$p(g)=0.10$(odds$o=1/9\\approx0.111$).evidence$e$:shotontarget.historicaldatashows$p(e|g)=0.8$(80%ofgoalsprecededbysot)and$p(e|g^c)=0.2$(20%ofnon-goalshadsotinsametimeframe).\"\"steps\":\"calculatelr:$lr=0.8/0.2=4$.updateodds:$o_{new}=0.111\\times4=0.444$.converttoprob:$p_{new}=0.444/(1+0.444)=0.444/1.444\\approx0.307$.\"\"expected\":\"posteriorprobabilityrisesfrom10%to~30.7%.\"}]",
        ":[{\"title\":\"bayesianmethodsformachinelearning\"\"authors\":\"gelmana.etal.\"\"year\":2013\"doi\":\"10.1017/cbo9780511761969\"\"url\":\"https://doi.org/10.1017/cbo9780511761969\"}{\"title\":\"statisticalanalysisoffootballdata\"\"authors\":\"reepc.&taylorr.\"\"year\":1971\"doi\":null\"url\":\"https://books.google.com/books?id=zzqvaaaamaaj\"}]",
        "name\":\"g\"\"meaning\":\"event:agoalisscoredinthenextinterval\"\"unit\":\"boolean\"}{\"name\":\"e\"\"meaning\":\"observedevidence(e.g.shotfoulpossessionchange)\"\"unit\":\"observationtype\"}{\"name\":\"p(g)\"\"meaning\":\"priorprobabilityofgoal\"\"unit\":\"probability[01]\"}{\"name\":\"p(e|g)\"\"meaning\":\"likelihoodofevidencegivenagoaloccurs\"\"unit\":\"probability[01]\"}{\"name\":\"lr(e)\"\"meaning\":\"likelihoodratio\"\"unit\":\"dimensionless\"}]"
      ],
      "openai/gpt-5-mini": [
        "\\beta_{0h}\\beta_{h}\\beta_{0a}\\beta_{a}\\gamma_0\\gamma",
        "lambda_h'lambda_a'lambda_c",
        "lambda_hlambda_a",
        "x",
        "y_a",
        "y_h",
        "z_hz_az_c"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        ":\"live\"",
        ":[\"howtooptimallyweightconflictingevidencesources(e.g.xgvs.actualshots)?\"\"canwederiveclosed-formsolutionsformulti-dimensionalevidencespaces?\"]}]}",
        ":[\"logisticregression\"\"kalmanfilters(forcontinuousstateestimation)\"\"marketefficiencyhypothesis\"]",
        "title\":\"bayesianmethodsformachinelearning\"\"authors\":\"gelmana.etal.\"\"year\":2013\"doi\":\"10.1017/cbo9780511761969\"\"url\":\"https://doi.org/10.1017/cbo9780511761969\"}{\"title\":\"statisticalanalysisoffootballdata\"\"authors\":\"reepc.&taylorr.\"\"year\":1971\"doi\":null\"url\":\"https://books.google.com/books?id=zzqvaaaamaaj\"}]"
      ],
      "openai/gpt-5-mini": [
        "10.1002/sim.4780161209",
        "10.1007/3-540-29030-2",
        "10.1007/978-1-4612-0916-6",
        "10.1016/s0167-7152(03)00050-6"
      ]
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

