# AN10 — Platt Scaling

- Family: `PROBABILISTIC_ENGINE`
- Category: 12 advanced analytical systems
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`, `deepseek/deepseek-r1-0528`

## Equation

$$
P(y=1 | s) = \frac{1}{1 + \exp(A s + B)}
$$

## Derivation

Derived from logistic regression on classifier scores. Given uncalibrated scores $s_i$ and binary labels $y_i \in \{0,1\}$, maximize the log-likelihood: $\mathcal{L}(A,B) = \sum_{i=1}^N \left[ y_i \log \sigma(As_i + B) + (1 - y_i) \log (1 - \sigma(As_i + B)) \right]$, where $\sigma(z) = (1 + e^{-z})^{-1}$. Solved via gradient descent or Newton-Raphson to find optimal $A$, $B$ that minimize negative log-likelihood.

## Variables

```json
[
  {
    "name": "s",
    "meaning": "Uncalibrated score from base model (e.g., SVM margin, logit)",
    "unit": "dimensionless"
  },
  {
    "name": "A",
    "meaning": "Scaling parameter",
    "unit": "dimensionless"
  },
  {
    "name": "B",
    "meaning": "Bias parameter",
    "unit": "dimensionless"
  },
  {
    "name": "y",
    "meaning": "True binary outcome",
    "unit": "dimensionless (0 or 1)"
  }
]
```

## Theoretical algorithm

- 1. Train base model (e.g., SVM, neural net) on training data
- 2. Obtain scores $s_i$ for each instance in validation set
- 3. Fit logistic regression: $\max_{A,B} \sum_{i} \left[ y_i \ln(\sigma(As_i + B)) + (1-y_i)\ln(1-\sigma(As_i + B)) \right]$
- 4. Apply calibrated probability: $\hat{p} = \sigma(A s_{\text{new}} + B)$ for new instances

## Numeric examples

```json
[
  {
    "setup": "Validation set: Scores = [1.2, 0.5, -0.3, 2.1], Labels = [1, 0, 0, 1]. Optimized parameters: $A = 0.8$, $B = -0.2$",
    "steps": "For new score $s_{\\text{new}} = 1.0$: $\\sigma(0.8 \\times 1.0 - 0.2) = \\sigma(0.6) = 1/(1+e^{-0.6})$",
    "expected": "$\\approx 0.645$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "On Calibration of Modern Neural Networks", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Chuan Guo, Geoff Pleiss, Yu Sun, Kilian Q. Weinberger", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/3134581.3134622", "doi": "10.1145/3134581.3134622", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/1706.04579", "doi": "", "status": "pending_verification"}
- {"title": "Probabilistic Forecasts, Calibration and Sharpness", "authors": "Gneiting, T., Balabdaoui, F., Raftery, A.E.", "year": 2007, "doi": "10.1111/j.1467-9868.2007.00587.x", "url": "https://doi.org/10.1111/j.1467-9868.2007.00587.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Obtaining Calibrated Probability Estimates from Decision Trees and Naive Bayesian Classifiers", "authors": "Zadrozny, B., Elkan, C.", "year": 2001, "doi": "", "url": "ICML 2001 proceedings", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Transforming Classifier Scores into Accurate Multiclass Probability Estimates", "authors": "Zadrozny, B., Elkan, C.", "year": 2002, "doi": "10.1145/775047.775151", "url": "https://doi.org/10.1145/775047.775151", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Vector Partition for the Sum of Squares and the Brier Score", "authors": "Murphy, A.H.", "year": 1973, "doi": "10.1175/1520-0450(1973)012", "url": "https://doi.org/10.1175/1520-0450(1973)012<0595:AVDOTS>2.0.CO;2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods", "doi": "", "status": "pending_verification"}
- {"title": "Platt, J.C.", "doi": "", "status": "pending_verification"}
- {"title": "https://citeseerx.ist.psu.edu/document?repid=rep1&type=pdf&doi=42a9e2b7260e8a7d3d9436a9c8f2b2a1d0d0b3e2", "doi": "", "status": "pending_verification"}
- {"title": "Predicting Good Probabilities with Supervised Learning", "doi": "", "status": "pending_verification"}
- {"title": "Niculescu-Mizil, A., Caruana, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/1102351.1102430", "doi": "10.1145/1102351.1102430", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\text{Calibration condition: } P(Y=1 \\mid \\hat{p}=p) = p \\quad \\forall p \\in [0,1]. \\\\ \\text{Brier score: } BS = \\frac{1}{N}\\sum_{i=1}^{N}(\\hat{p}_i - y_i)^2. \\\\ \\text{Expected calibration error: } ECE = \\sum_{m=1}^{M}\\frac{|B_m|}{N}\\left|\\text{acc}(B_m)-\\text{conf}(B_m)\\right|. \\\\ \\text{Platt scaling: } \\sigma(a\\,s_i + b) = \\frac{1}{1+e^{-(a s_i + b)}}. \\\\ \\text{Isotonic map: } g^{\\*} = \\arg\\min_{g \\text{ nondecreasing}} \\sum_{i=1}^{N}(y_i - g(\\hat{p}_i))^2.",
    "formula_name": "Probability Calibration Engine (theoretical formulation: reliability mapping via isotonic regression and Platt scaling, evaluated with Brier score and expected calibration error)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "P(y=1 | s) = \\frac{1}{1 + \\exp(A s + B)}",
    "formula_name": "Platt Scaling"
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
      "qwen/qwen3.7-flash": "p_{\\text{cal}}(z)=sigma(tz)=frac{1}{1+\\exp(-tz)}",
      "anthropic/claude-haiku-5.5": "\\text{calibrationcondition:}p(y=1\\mid\\hat{p}=p)=p\\quad\\forallp\\in[01].\\\\\\text{brierscore:}bs=frac{1}{n}sum_{i=1}^{n}(\\hat{p}_i-y_i)^2.\\\\\\text{expectedcalibrationerror:}ece=sum_{m=1}^{m}frac{|b_m|}{n}|\\text{acc}(b_m)-\\text{conf}(b_m)|.\\\\\\text{plattscaling:}sigma(a\\s_i+b)=frac{1}{1+e^{-(as_i+b)}}.\\\\\\text{isotonicmap:}g^{\\*}=\\arg\\min_{g\\text{nondecreasing}}sum_{i=1}^{n}(y_i-g(\\hat{p}_i))^2.",
      "deepseek/deepseek-r1-0528": "p(y=1|s)=frac{1}{1+\\exp(as+b)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "p_cal",
        "t",
        "y",
        "z"
      ],
      "anthropic/claude-haiku-5.5": [
        "ab",
        "b_m",
        "g",
        "m",
        "n",
        "p_hat_i",
        "s_i",
        "y_i"
      ],
      "deepseek/deepseek-r1-0528": [
        "a",
        "b",
        "s",
        "y"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1145/3134581.3134622",
        "authors",
        "chuanguogeoffpleissyusunkilianq.weinberger",
        "doi",
        "https://arxiv.org/abs/1706.04579",
        "oncalibrationofmodernneuralnetworks",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/j.1467-9868.2007.00587.x",
        "10.1145/775047.775151",
        "10.1175/1520-0450(1973)012<0595:avdots>2.0.co2",
        "obtainingcalibratedprobabilityestimatesfromdecisiontreesandnaivebayesianclassifiers",
        "oncalibrationofmodernneuralnetworks"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1145/1102351.1102430",
        "authors",
        "doi",
        "https://citeseerx.ist.psu.edu/document?repid=rep1&type=pdf&doi=42a9e2b7260e8a7d3d9436a9c8f2b2a1d0d0b3e2",
        "niculescu-mizila.caruanar.",
        "plattj.c.",
        "predictinggoodprobabilitieswithsupervisedlearning",
        "probabilisticoutputsforsupportvectormachinesandcomparisonstoregularizedlikelihoodmethods",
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
      "qwen/qwen3.7-flash": "p_cal \\approx 0.896; probability aligns with empirical frequency in validation bin.",
      "anthropic/claude-haiku-5.5": "ECE ≈ 0.041 indicates moderate overconfidence in the upper bins; isotonic recalibration is expected to reduce REL toward 0.01 while preserving resolution, lowering BS to roughly 0.160.",
      "deepseek/deepseek-r1-0528": "$\\approx 0.645$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

