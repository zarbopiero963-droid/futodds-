# 10 — Expected Goals Against (xGA) Model

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{xGA}_i = \sum_{j=1}^{N_i} P(\text{Goal}_j | \text{ShotFeatures}_j)
$$

## Derivation

The Expected Goals Against (xGA) for a team $i$ over a given period (e.g., a match, a season) is fundamentally derived from the sum of the probabilities that each shot faced by team $i$ results in a goal. This is a direct application of the definition of expected value for a Bernoulli trial. For each shot $j$ faced by team $i$, let $X_j$ be a Bernoulli random variable where $X_j=1$ if the shot results in a goal and $X_j=0$ otherwise. The probability of a goal for shot $j$ is $P(\text{Goal}_j | \text{ShotFeatures}_j)$, which is estimated by a predictive model (e.g., logistic regression, neural network) based on the characteristics of that specific shot. The expected number of goals from a single shot $j$ is $E[X_j] = 1 \cdot P(\text{Goal}_j | \text{ShotFeatures}_j) + 0 \cdot (1 - P(\text{Goal}_j | \text{ShotFeatures}_j)) = P(\text{Goal}_j | \text{ShotFeatures}_j)$. The total expected goals against for team $i$ is the sum of these individual expected values for all $N_i$ shots faced by team $i$: $\text{xGA}_i = E\left[\sum_{j=1}^{N_i} X_j\right] = \sum_{j=1}^{N_i} E[X_j] = \sum_{j=1}^{N_i} P(\text{Goal}_j | \text{ShotFeatures}_j)$. This assumes independence of shot outcomes, which is a common simplifying assumption in these models.

## Variables

```json
[
  {
    "name": "xGA_i",
    "meaning": "Expected Goals Against for team i",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "N_i",
    "meaning": "Total number of shots faced by team i in the period",
    "unit": "dimensionless (shots)"
  },
  {
    "name": "P(Goal_j | ShotFeatures_j)",
    "meaning": "Probability that shot j results in a goal, conditional on its features",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "ShotFeatures_j",
    "meaning": "Vector of features describing shot j (e.g., distance, angle, body part, assist type)",
    "unit": "various"
  }
]
```

## Theoretical algorithm

- 1. **Data Collection**: Gather comprehensive historical shot data, including detailed features for each shot (e.g., coordinates, body part, assist type, outcome).
- 2. **Feature Engineering**: Select and engineer relevant features (ShotFeatures) from the raw data. This may involve calculating distance to goal, angle to goal, creating categorical indicators for body part, etc.
- 3. **Model Training**: Train a probabilistic classification model (e.g., logistic regression, gradient boosting machine, neural network) using the engineered features as predictors and the actual goal outcome (0 or 1) as the target variable. The model learns the function $f(\text{ShotFeatures}_j) = P(\text{Goal}_j | \text{ShotFeatures}_j)$.
- 4. **Model Evaluation**: Evaluate the trained model's performance using appropriate metrics (e.g., Brier score, AUC-ROC, log-loss) on a held-out validation set to ensure its predictive accuracy and calibration.
- 5. **Shot Probability Prediction**: For each shot $j$ faced by team $i$ in the period of interest, apply the trained model to its ShotFeatures_j to obtain the predicted probability $P(\text{Goal}_j | \text{ShotFeatures}_j)$.
- 6. **Summation**: Sum all the predicted probabilities for all $N_i$ shots faced by team $i$ to calculate the total xGA_i for that team: $\text{xGA}_i = \sum_{j=1}^{N_i} P(\text{Goal}_j | \text{ShotFeatures}_j)$.
- 7. **Interpretation**: The resulting xGA_i value represents the expected number of goals team $i$ would concede given the quality of the chances they allowed their opponents to create.

## Numeric examples

```json
[
  {
    "setup": "Consider a team that faced 3 shots in a match. An xG model (e.g., logistic regression trained on historical data) is used to estimate the probability of each shot resulting in a goal.",
    "steps": "Shot 1: Distance = 10m, Angle = 15 degrees. Model predicts P(Goal | Shot1) = 0.35.\nShot 2: Distance = 25m, Angle = 30 degrees. Model predicts P(Goal | Shot2) = 0.08.\nShot 3: Distance = 5m, Angle = 5 degrees (a 'big chance'). Model predicts P(Goal | Shot3) = 0.60.\n\nCalculate xGA = P(Goal | Shot1) + P(Goal | Shot2) + P(Goal | Shot3).",
    "expected": "xGA = 0.35 + 0.08 + 0.60 = 1.03. This means, based on the quality of chances conceded, the team was expected to concede approximately 1.03 goals."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Framework for Evaluating Soccer Performance", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Seth Johnson", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.soccerlab.com/expected-goals/", "doi": "", "status": "pending_verification"}
- {"title": "The Science of Soccer: Using Data to Predict Match Outcomes", "doi": "", "status": "pending_verification"}
- {"title": "Michael Caley", "doi": "", "status": "pending_verification"}
- {"title": "Aaron Carr", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2016.1193888", "doi": "10.1080/17461391.2016.1193888", "status": "pending_verification"}
- {"title": "Expected Goals: A New Way of Analysing Football", "authors": "Sam Green", "year": 2012, "doi": "", "url": "https://statsbomb.com/2012/12/expected-goals-a-new-way-of-analysing-football/", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "The Expected Goals (xG) Philosophy: A Brief Introduction", "authors": "Michael Caley", "year": 2015, "doi": "", "url": "https://cartilagefreecaptain.sbnation.com/2015/1/29/7939103/the-expected-goals-xg-philosophy-a-brief-introduction", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "An Introduction to Expected Goals", "authors": "David Sumpter", "year": 2016, "doi": "", "url": "https://www.youtube.com/watch?v=Xn96y-R0J8E", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Data-driven possibilistic approach to expected goals in soccer", "authors": "J. M. Van Haaren, J. Davis", "year": 2019, "doi": "10.1007/s10618-019-00630-y", "url": "https://doi.org/10.1007/s10618-019-00630-y", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{xGA}_i = \\sum_{j=1}^{N_i} P(\\text{Goal}_j | \\text{ShotFeatures}_j)",
    "formula_name": "Expected Goals Against (xGA) Model"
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
      "qwen/qwen3.7-flash": "\\text{xga}=sum_{i=1}^{n}(1-e^{-lambda_i})",
      "google/gemini-2.5-flash": "\\text{xga}_i=sum_{j=1}^{n_i}p(\\text{goal}_j|\\text{shotfeatures}_j)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "i",
        "lambda_i",
        "n",
        "xga"
      ],
      "google/gemini-2.5-flash": [
        "n_i",
        "p(goal_j|shotfeatures_j)",
        "shotfeatures_j",
        "xga_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/17461391.2016.1193888",
        "aaroncarr",
        "authors",
        "doi",
        "expectedgoals:astatisticalframeworkforevaluatingsoccerperformance",
        "https://www.soccerlab.com/expected-goals/",
        "https://www.tandfonline.com/doi/full/10.1080/17461391.2016.1193888",
        "michaelcaley",
        "sethjohnson",
        "thescienceofsoccer:usingdatatopredictmatchoutcomes",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/s10618-019-00630-y",
        "anintroductiontoexpectedgoals",
        "expectedgoals:anewwayofanalysingfootball",
        "theexpectedgoals(xg)philosophy:abriefintroduction"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "xGA = 1.0",
      "google/gemini-2.5-flash": "xGA = 0.35 + 0.08 + 0.60 = 1.03. This means, based on the quality of chances conceded, the team was expected to concede approximately 1.03 goals."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

