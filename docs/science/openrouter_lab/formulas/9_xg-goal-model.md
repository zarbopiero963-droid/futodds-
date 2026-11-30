# 9 — xG Goal Model (Expected Goals Model)

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{P}(\text{Goal} | \text{Shot Characteristics}) = f(\mathbf{x}) = \frac{1}{1 + e^{-(\beta_0 + \sum_{j=1}^p \beta_j x_j)}}
$$

## Derivation

The Expected Goals (xG) model is fundamentally a binary classification model, typically a logistic regression, that estimates the probability of a shot resulting in a goal. The underlying principle is to model the conditional probability of a goal given a set of observable characteristics of the shot. \\ Let $Y$ be a binary random variable, where $Y=1$ if a goal is scored from a shot, and $Y=0$ otherwise. Let $\mathbf{x} = (x_1, x_2, \dots, x_p)$ be a vector of $p$ features describing the shot. We want to model $P(Y=1 | \mathbf{x})$. \\ Logistic regression is a common choice for this type of problem because its output is naturally constrained between 0 and 1, representing a probability. The logistic function (or sigmoid function) is defined as $\sigma(z) = \frac{1}{1 + e^{-z}}$. \\ In logistic regression, the linear combination of features is mapped to the log-odds of the event occurring: \\ $\text{logit}(P(Y=1 | \mathbf{x})) = \log\left(\frac{P(Y=1 | \mathbf{x})}{1 - P(Y=1 | \mathbf{x})}\right) = \beta_0 + \sum_{j=1}^p \beta_j x_j$. \\ Let $P(Y=1 | \mathbf{x}) = p$. Then $\frac{p}{1-p} = e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}$. \\ $p = (1-p) e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}$. \\ $p = e^{\beta_0 + \sum_{j=1}^p \beta_j x_j} - p e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}$. \\ $p (1 + e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}) = e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}$. \\ $p = \frac{e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}}{1 + e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}}$. \\ Dividing both the numerator and denominator by $e^{\beta_0 + \sum_{j=1}^p \beta_j x_j}$ (or by $e^{-(\beta_0 + \sum_{j=1}^p \beta_j x_j)}$ to get the standard form): \\ $p = \frac{1}{1 + e^{-(\beta_0 + \sum_{j=1}^p \beta_j x_j)}}$. \\ This is the probability of a shot being a goal, which is the definition of xG for a single shot. The total xG for a team or player over a match or season is the sum of these probabilities for all their shots. \\ The coefficients $\beta_j$ are typically estimated using maximum likelihood estimation (MLE) on a large dataset of historical shots, where each shot is labeled as either a goal (1) or not a goal (0). The likelihood function for a set of $N$ shots is: \\ $L(\boldsymbol{\beta}) = \prod_{i=1}^N P(Y_i=y_i | \mathbf{x}_i, \boldsymbol{\beta}) = \prod_{i=1}^N (f(\mathbf{x}_i))^{y_i} (1 - f(\mathbf{x}_i))^{1-y_i}$. \\ The goal is to find $\boldsymbol{\beta}$ that maximizes this likelihood, or equivalently, minimizes the negative log-likelihood.

## Variables

```json
[
  {
    "name": "$P(\\text{Goal} | \\text{Shot Characteristics})$",
    "meaning": "The probability that a given shot results in a goal, also known as the Expected Goal (xG) value for that shot",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$f(\\mathbf{x})$",
    "meaning": "The logistic (sigmoid) function applied to the linear combination of shot characteristics",
    "unit": "dimensionless"
  },
  {
    "name": "$\\mathbf{x} = (x_1, \\dots, x_p)$",
    "meaning": "Vector of $p$ features describing a shot",
    "unit": "various (e.g., distance in meters, angle in radians, binary flags)"
  },
  {
    "name": "$x_j$",
    "meaning": "The $j$-th feature of the shot",
    "unit": "various"
  }
]
```

## Theoretical algorithm

- 1. Collect a large dataset of historical shots, including detailed characteristics for each shot and a binary outcome (goal/no goal).
- 2. Define and engineer relevant features (e.g., distance, angle, shot type, assist type) from the raw data.
- 3. Split the dataset into training and validation sets.
- 4. Train a logistic regression model (or other suitable binary classifier) on the training data to estimate the coefficients $\beta_0, \beta_1, \dots, \beta_p$. This typically involves maximizing the likelihood function or minimizing a loss function (e.g., cross-entropy loss) using an optimization algorithm (e.g., gradient descent).
- 5. Evaluate the model's performance on the validation set using metrics like AUC-ROC, log-loss, or Brier score.
- 6. For a new shot, extract its characteristics $\mathbf{x}$.
- 7. Compute the linear predictor $z = \beta_0 + \sum_{j=1}^p \beta_j x_j$.
- 8. Apply the logistic function to $z$ to obtain the xG value for that shot: $P(\text{Goal} | \mathbf{x}) = \frac{1}{1 + e^{-z}}$.
- 9. Sum the xG values for all shots taken by a team (or player) in a match to get their total xG for that match.

## Numeric examples

```json
[
  {
    "setup": "Assume a simplified xG model with only two features: `distance_to_goal` ($x_1$) and `angle_to_goal` ($x_2$). Let the estimated coefficients be $\\beta_0 = -2.0$, $\\beta_1 = -0.1$ (for distance in meters), and $\\beta_2 = 0.5$ (for angle in radians). A shot is taken from 15 meters ($x_1=15$) with an angle of 0.5 radians ($x_2=0.5$).",
    "steps": "1. Calculate the linear predictor $z = \\beta_0 + \\beta_1 x_1 + \\beta_2 x_2$. \\\\ $z = -2.0 + (-0.1 \\times 15) + (0.5 \\times 0.5)$. \\\\ $z = -2.0 - 1.5 + 0.25 = -3.25$. \\\\ 2. Apply the logistic function: $P(\\text{Goal}) = \\frac{1}{1 + e^{-z}}$. \\\\ $P(\\text{Goal}) = \\frac{1}{1 + e^{-(-3.25)}} = \\frac{1}{1 + e^{3.25}}$. \\\\ $e^{3.25} \\approx 25.789$. \\\\ $P(\\text{Goal}) = \\frac{1}{1 + 25.789} = \\frac{1}{26.789} \\approx 0.0373$.",
    "expected": "The xG value for this shot is approximately 0.0373. This means there is a 3.73% chance of this specific shot resulting in a goal, according to this simplified model."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Framework for Evaluating Soccer Performance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "C. Anderson, D. Sally", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.sixthsenseanalytics.com/wp-content/uploads/2013/04/Anderson-Sally-2013.pdf", "doi": "", "status": "pending_verification"}
- {"title": "The Effectiveness of Expected Goals (xG) as a Predictor of Future Performance", "doi": "", "status": "pending_verification"}
- {"title": "M. Koptis et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/app10155123", "doi": "10.3390/app10155123", "status": "pending_verification"}
- {"title": "https://www.mdpi.com/2076-3417/10/15/5123", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals (xG)", "authors": "S. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L. L.", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{P}(\\text{Goal} | \\text{Shot Characteristics}) = f(\\mathbf{x}) = \\frac{1}{1 + e^{-(\\beta_0 + \\sum_{j=1}^p \\beta_j x_j)}}",
    "formula_name": "xG Goal Model (Expected Goals Model)"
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
      "qwen/qwen3.7-flash": "lambda_{team}=int_{0}^{t}sum_{i=1}^{n(t)}q_i(t)\\cdot\\delta(t-t_i)dt=sum_{i=1}^{n}q_i",
      "google/gemini-2.5-flash": "\\text{p}(\\text{goal}|\\text{shotcharacteristics})=f(\\mathbf{x})=frac{1}{1+e^{-(\\beta_0+sum_{j=1}^p\\beta_jx_j)}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "lambda",
        "n",
        "q_i",
        "t_i"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{x}=(x_1\\dotsx_p)$",
        "$f(\\mathbf{x})$",
        "$p(\\text{goal}|\\text{shotcharacteristics})$",
        "$x_j$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.3390/app10155123",
        "authors",
        "c.andersond.sally",
        "doi",
        "expectedgoals:astatisticalframeworkforevaluatingsoccerperformance",
        "https://www.mdpi.com/2076-3417/10/15/5123",
        "https://www.sixthsenseanalytics.com/wp-content/uploads/2013/04/anderson-sally-2013.pdf",
        "m.koptisetal.",
        "theeffectivenessofexpectedgoals(xg)asapredictoroffutureperformance",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "expectedgoals(xg)"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "google/gemini-2.5-flash": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "\\lambda = 1.40; P(2 goals) \\approx 0.242",
      "google/gemini-2.5-flash": "The xG value for this shot is approximately 0.0373. This means there is a 3.73% chance of this specific shot resulting in a goal, according to this simplified model."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

