# 270 — Calibration by Time-to-Kickoff (TTK) — conditional logistic calibration curve with time-decay weighting

- Family: `MATH_CALCULATION`
- Category: Calibrazione delle probabilità
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }p_i\in(0,1)\text{ be a model probability for event }Y_i\in\{0,1\},\ t_i\ge0\text{ be time-to-kickoff (seconds). Define a time-decay weight }w(t)=e^{-\lambda t}. \\\\ \text{The weighted calibration loss (Brier variant) is }L(\lambda)=\frac{\sum_{i=1}^n w(t_i)\, (p_i - Y_i)^2}{\sum_{i=1}^n w(t_i)}. \\\\ \text{To obtain a recalibrated probability via isotonic regression with weights }w(t_i)\text{, solve }\\ \hat{g}=\underset{g\in\mathcal{G}_{\text{isotonic}}}{\arg\min}\; \sum_{i=1}^n w(t_i)\, (g(p_i)-Y_i)^2. \\\\ \text{A parametric logistic recalibration with time interaction is } \\\\ \text{logit}(\Pr(Y=1\mid p,t)) = \alpha + \beta\,\text{logit}(p) + \gamma\,t + \delta\,t\cdot\text{logit}(p), \\ \text{leading to }\hat{p}_{\text{cal}}(p,t)=\sigma\big(\alpha+\beta\,\text{logit}(p)+\gamma\,t+\delta\,t\,\text{logit}(p)\big), \\\\ \text{where }\sigma(x)=1/(1+e^{-x}).
$$

## Derivation

1. Weighted Brier loss justification: \n The unweighted Brier score is mean squared error between predicted probability and outcome: \n L_0=\frac{1}{n}\sum_{i}(p_i-Y_i)^2. To emphasize predictions made closer to kickoff (or further, depending on application), introduce nonnegative weights w(t_i). Normalizing by sum w ensures scale invariance: \n L(\lambda)=\frac{\sum_i w(t_i)(p_i-Y_i)^2}{\sum_i w(t_i)}. \\\\ 2. Isotonic weighted recalibration: \n Isotonic regression seeks a nondecreasing function g(\cdot) minimizing weighted squared error: \n \hat{g}=\arg\min_{g\in\mathcal{G}_{\uparrow}}\sum_i w(t_i)(g(p_i)-Y_i)^2. \n Existence and uniqueness follow from projection of vector Y (ordered by p) onto the convex cone of nondecreasing vectors in weighted Euclidean norm; solved by Pool-Adjacent-Violators Algorithm (PAVA) adapted for weights. \\\\ 3. Parametric logistic with time interaction: \n Start from assumption that logit of conditional event probability is linear in logit(p) and t and their interaction: \n logit(Pr(Y=1|p,t))=\alpha+\beta\,logit(p)+\gamma\,t+\delta\,t\,logit(p). \n This is a generalized linear model with binomial likelihood. Maximum likelihood estimation minimizes negative log-likelihood: \n -\ell(\theta)= -\sum_i\left[Y_i\log\pi_i+(1-Y_i)\log(1-\pi_i)\right],\quad \pi_i=\sigma(\alpha+\beta\,x_i+\gamma\,t_i+\delta\,t_i x_i),\ x_i=\text{logit}(p_i). \\\\ 4. Relationship of weighted and parametric approaches: \n Weighted isotonic is nonparametric consistent under monotonicity (Calibrated if model ranks are informative). Parametric logistic provides smooth interpolation, can include additional covariates and interactions. Both can be obtained by minimizing respective convex objectives (weighted least squares for isotonic; convex negative log-likelihood for logistic).

## Variables

```json
[
  {
    "name": "p_i",
    "meaning": "Original predicted probability for instance i",
    "unit": "dimensionless (0..1)"
  },
  {
    "name": "Y_i",
    "meaning": "Observed binary outcome for instance i (1=event occurred)",
    "unit": "binary"
  },
  {
    "name": "t_i",
    "meaning": "Time-to-kickoff at which p_i was issued (time remaining until match start)",
    "unit": "seconds"
  },
  {
    "name": "w(t)",
    "meaning": "Weighting function as function of time; here exponential decay",
    "unit": "dimensionless (>=0)"
  },
  {
    "name": "\\lambda",
    "meaning": "Time-decay rate parameter controlling how weight decreases with t",
    "unit": "1/seconds"
  },
  {
    "name": "g(\\cdot)",
    "meaning": "Monotone recalibration function mapping raw p to calibrated probability",
    "unit": "dimensionless (0..1)"
  },
  {
    "name": "\\alpha,\\beta,\\gamma,\\delta",
    "meaning": "Parametric logistic calibration coefficients",
    "unit": "unitless (log-odds coefficients)"
  }
]
```

## Theoretical algorithm

- 1. Data assembly: collect tuples (p_i,Y_i,t_i) for i=1..n.
- 2. Choose weighting kernel w(t). Common choice: w(t)=exp(-\lambda t) or w(t)=\exp(-\lambda t^\kappa) for shape.
- 3. Compute weighted Brier L(\lambda) to study sensitivity across \lambda; optionally optimize \lambda by cross-validated calibration loss.
- 4a. Nonparametric recalibration: sort observations by p_i; apply weighted PAVA to pairs (p_i,Y_i) with weight w(t_i) to estimate monotone g(p).
- 4b. Parametric recalibration: form regressors x_i=logit(p_i), z_i=(1,x_i,t_i,t_i x_i); fit logistic regression (weighted by w(t_i) or unweighted) via maximum likelihood (or penalized MLE) to get coefficients \alpha,\beta,\gamma,\delta.
- 5. Validate: compute time-conditional calibration plots (e.g., calibration-in-the-small) and time-weighted Brier on held-out folds. Assess discrimination (AUC) change.
- 6. If calibration unstable near rare t regions, restrict model (set \delta=0 or omit t) or pool across time bins; re-evaluate.
- 7. Deploy recalibration: for a new (p,t), output g(p) (isotonic) or \hat{p}_{cal}(p,t) via logistic formula.

## Numeric examples

```json
[
  {
    "setup": "n=6 observations with (p_i,Y_i,t_i in minutes): (0.20,0,60),(0.25,0,30),(0.30,1,10),(0.35,0,5),(0.40,1,2),(0.80,1,1). Use w(t)=exp(-\\lambda t) with \\lambda=\\ln2/30 (half-life 30 min).",
    "steps": "Compute weights: w(60)=exp(-\\ln2*60/30)=exp(-2\\ln2)=0.25; w(30)=0.5; w(10)=exp(-\\ln2/3)=~0.7937; w(5)=~0.8909; w(2)=~0.9560; w(1)=~0.9770. \\n Weighted Brier numerator = sum w*(p-Y)^2: compute each: i1:0.25*(0.2^2)=0.25*0.04=0.01; i2:0.5*(0.25^2)=0.5*0.0625=0.03125; i3:0.7937*(0.7^2)=0.7937*0.49=0.3889; i4:0.8909*(0.35^2)=0.8909*0.1225=0.1091; i5:0.9560*(0.4-1)^2=0.9560*0.36=0.3442; i6:0.9770*(0.8-1)^2=0.9770*0.04=0.0391. Sum numerator ~0.9226. Sum weights ~0.25+0.5+0.7937+0.8909+0.9560+0.9770=4.3676. L=0.9226/4.3676=0.2113.",
    "expected": "Weighted Brier ~0.2113. Parametric logistic fit (sketch): with x=logit(p) compute x_i and solve MLE; expected calibrated probabilities for last near-kickoff high p will be reduced slightly due to shrinkage; isotonic weighted PAVA would produce a monotone mapping increasing at high p values."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Probabilities in Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Giacomo Manera and Andrea Petrella", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/j.sprots.2012.09.001", "doi": "10.1016/j.sprots.2012.09.001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.researchgate.net/publication/263388888_Dynamic_Probabilities_in_Sports_Betting", "doi": "", "status": "pending_verification"}
- {"title": "Forecasting Football Match Results in the Light of Bayesian Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Rebecca M. Williams", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2013.872236", "doi": "10.1080/02664763.2013.872236", "status": "pending_verification"}
- {"title": "Predicting probabilities and choosing the right scores", "doi": "", "status": "pending_verification"}
- {"title": "Gneiting, Tilmann & Raftery, Adrian E.", "doi": "", "status": "pending_verification"}
- {"title": "10.1198/016214506000001437", "doi": "10.1198/016214506000001437", "status": "pending_verification"}
- {"title": "Isotonic Regression and Pool-Adjacent Violators Algorithm (PAVA)", "doi": "", "status": "pending_verification"}
- {"title": "Robertson, Wright, Dykstra", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Book: Order Restricted Statistical Inference (1988)", "doi": "", "status": "pending_verification"}
- {"title": "On calibration of probability forecasts", "doi": "", "status": "pending_verification"}
- {"title": "Dawid, A.P.", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/biomet/69.3.575", "doi": "10.1093/biomet/69.3.575", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }p_i\\in(0,1)\\text{ be a model probability for event }Y_i\\in\\{0,1\\},\\ t_i\\ge0\\text{ be time-to-kickoff (seconds). Define a time-decay weight }w(t)=e^{-\\lambda t}. \\\\\\\\ \\text{The weighted calibration loss (Brier variant) is }L(\\lambda)=\\frac{\\sum_{i=1}^n w(t_i)\\, (p_i - Y_i)^2}{\\sum_{i=1}^n w(t_i)}. \\\\\\\\ \\text{To obtain a recalibrated probability via isotonic regression with weights }w(t_i)\\text{, solve }\\\\ \\hat{g}=\\underset{g\\in\\mathcal{G}_{\\text{isotonic}}}{\\arg\\min}\\; \\sum_{i=1}^n w(t_i)\\, (g(p_i)-Y_i)^2. \\\\\\\\ \\text{A parametric logistic recalibration with time interaction is } \\\\\\\\ \\text{logit}(\\Pr(Y=1\\mid p,t)) = \\alpha + \\beta\\,\\text{logit}(p) + \\gamma\\,t + \\delta\\,t\\cdot\\text{logit}(p), \\\\ \\text{leading to }\\hat{p}_{\\text{cal}}(p,t)=\\sigma\\big(\\alpha+\\beta\\,\\text{logit}(p)+\\gamma\\,t+\\delta\\,t\\,\\text{logit}(p)\\big), \\\\\\\\ \\text{where }\\sigma(x)=1/(1+e^{-x}).",
    "formula_name": "Calibration by Time-to-Kickoff (TTK) — conditional logistic calibration curve with time-decay weighting"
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
      "qwen/qwen3.7-flash": "\\hat{p}(t)=sigma(\\alpha\\cdot\\log(s)+\\beta\\cdot\\deltat+\\gamma)",
      "openai/gpt-5-mini": "\\text{let}p_i\\in(01)\\text{beamodelprobabilityforevent}y_i\\in\\{01\\}\\t_i\\ge0\\text{betime-to-kickoff(seconds).defineatime-decayweight}w(t)=e^{-lambdat}.\\\\\\\\\\text{theweightedcalibrationloss(briervariant)is}l(lambda)=frac{sum_{i=1}^nw(t_i)\\(p_i-y_i)^2}{sum_{i=1}^nw(t_i)}.\\\\\\\\\\text{toobtainarecalibratedprobabilityviaisotonicregressionwithweights}w(t_i)\\text{solve}\\\\\\hat{g}=\\underset{g\\in\\mathcal{g}_{\\text{isotonic}}}{\\arg\\min}\\sum_{i=1}^nw(t_i)\\(g(p_i)-y_i)^2.\\\\\\\\\\text{aparametriclogisticrecalibrationwithtimeinteractionis}\\\\\\\\\\text{logit}(\\pr(y=1\\midpt))=\\alpha+\\beta\\\\text{logit}(p)+\\gamma\\t+\\delta\\t\\cdot\\text{logit}(p)\\\\\\text{leadingto}\\hat{p}_{\\text{cal}}(pt)=sigma\\big(\\alpha+\\beta\\\\text{logit}(p)+\\gamma\\t+\\delta\\t\\\\text{logit}(p)\\big)\\\\\\\\\\text{where}sigma(x)=1/(1+e^{-x})."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\deltat",
        "\\hat{p}(t)",
        "lambda",
        "s"
      ],
      "openai/gpt-5-mini": [
        "\\alpha\\beta\\gamma\\delta",
        "g(\\cdot)",
        "lambda",
        "p_i",
        "t_i",
        "w(t)",
        "y_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1016/j.sprots.2012.09.001",
        "10.1080/02664763.2013.872236",
        "authors",
        "doi",
        "dynamicprobabilitiesinsportsbetting",
        "forecastingfootballmatchresultsinthelightofbayesiananalysis",
        "giacomomaneraandandreapetrella",
        "https://www.researchgate.net/publication/263388888_dynamic_probabilities_in_sports_betting",
        "https://www.tandfonline.com/doi/abs/10.1080/02664763.2013.872236",
        "rebeccam.williams",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1093/biomet/69.3.575",
        "10.1198/016214506000001437",
        "authors",
        "book:orderrestrictedstatisticalinference(1988)",
        "dawida.p.",
        "doi",
        "gneitingtilmann&rafteryadriane.",
        "https://doi.org/10.1093/biomet/69.3.575",
        "https://doi.org/10.1198/016214506000001437",
        "isotonicregressionandpool-adjacentviolatorsalgorithm(pava)",
        "oncalibrationofprobabilityforecasts",
        "predictingprobabilitiesandchoosingtherightscores",
        "robertsonwrightdykstra",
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
      "qwen/qwen3.7-flash": "Adjusted probability drops slightly from 0.60 to 0.586, reflecting increased uncertainty or recalibration closer to the event.",
      "openai/gpt-5-mini": "Weighted Brier ~0.2113. Parametric logistic fit (sketch): with x=logit(p) compute x_i and solve MLE; expected calibrated probabilities for last near-kickoff high p will be reduced slightly due to shrinkage; isotonic weighted PAVA would produce a monotone mapping increasing at high p values."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

