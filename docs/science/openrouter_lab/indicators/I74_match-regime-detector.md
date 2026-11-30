# I74 — Match Regime Detector

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{Regime}(t) = \underset{k \in \{1, \dots, M\}}{\arg\max} \left( P(R_k | \mathbf{X}(t)) \right)
$$

## Derivation

The Match Regime Detector aims to classify the current tactical or dynamic state of a football match into one of $M$ predefined 'regimes' (e.g., 'attacking dominance', 'defensive stalemate', 'high-tempo transition'). This is fundamentally a classification problem, where the current match state, represented by a vector of features $\mathbf{X}(t)$, is mapped to the most probable regime $R_k$. \newline\newline 1.  **Define Match Regimes:** First, a set of distinct match regimes $R_1, \dots, R_M$ must be defined. These are typically qualitative descriptions of match dynamics. \newline 2.  **Feature Extraction:** From live event and tracking data, a vector of relevant features $\mathbf{X}(t)$ is extracted at time $t$. These features should capture aspects of play that differentiate the regimes (e.g., ball possession, shot frequency, average player speed, defensive line height). \newline 3.  **Probabilistic Model:** A probabilistic model is trained to estimate the conditional probability $P(R_k | \mathbf{X}(t))$ for each regime $R_k$ given the observed feature vector $\mathbf{X}(t)$. This can be achieved using various supervised learning techniques. \newline 4.  **Regime Assignment:** At any given time $t$, the detector calculates $P(R_k | \mathbf{X}(t))$ for all $k$ and assigns the match to the regime $R_k$ that maximizes this probability. \newline\newline The core idea is that different patterns of observable match statistics correspond to different underlying tactical or dynamic states. By learning these patterns from historical data, the model can infer the current regime in real-time.

## Variables

```json
[
  {
    "name": "Regime(t)",
    "meaning": "The most probable match regime at time t",
    "unit": "categorical (e.g., 'Attacking Dominance', 'Defensive Stalemate')"
  },
  {
    "name": "$M$",
    "meaning": "Total number of predefined match regimes",
    "unit": "count"
  },
  {
    "name": "$R_k$",
    "meaning": "The k-th match regime",
    "unit": "categorical"
  },
  {
    "name": "$P(R_k | \\mathbf{X}(t))$",
    "meaning": "Conditional probability of being in regime $R_k$ given the feature vector $\\mathbf{X}(t)$ at time t",
    "unit": "dimensionless (probability)"
  },
  {
    "name": "$\\mathbf{X}(t)$",
    "meaning": "Feature vector representing the current match state at time t",
    "unit": "vector of mixed units (e.g., % possession, shots/min, m/s)"
  }
]
```

## Theoretical algorithm

- 1. **Regime Definition:** Collaboratively define $M$ distinct match regimes with domain experts (e.g., 'High Press', 'Low Block', 'Counter-Attacking', 'Possession Dominance', 'End-to-End').
- 2. **Data Collection and Annotation:** Gather historical match data (event data, tracking data). Manually or semi-automatically annotate segments of these matches with the corresponding regime labels. This forms the ground truth for training.
- 3. **Feature Engineering:** For each annotated segment, extract a vector of relevant features $\mathbf{X}(t)$ (e.g., rolling averages of possession, shots, passes, average player speeds, defensive line positions, pressing intensity metrics). Normalize or scale features as necessary.
- 4. **Model Training:** Train a probabilistic classification model (e.g., Logistic Regression, Support Vector Machine with probability output, Random Forest, Hidden Markov Model, Recurrent Neural Network) on the annotated historical data to learn the mapping from $\mathbf{X}(t)$ to $P(R_k | \mathbf{X}(t))$.
- 5. **Live Feature Extraction:** During a live match, continuously extract the same set of features $\mathbf{X}(t)$ from real-time event and tracking data, typically over a rolling time window.
- 6. **Probability Estimation:** Feed the live feature vector $\mathbf{X}(t)$ into the trained model to obtain the conditional probabilities $P(R_k | \mathbf{X}(t))$ for all $k=1, \dots, M$.
- 7. **Regime Assignment:** Identify the regime $R_k$ with the highest probability: $\text{Regime}(t) = \underset{k}{\arg\max} \left( P(R_k | \mathbf{X}(t)) \right)$.
- 8. **Output and Visualization:** Output the detected regime and its associated probability. This can be used for real-time commentary, tactical adjustments, or betting market insights.

## Numeric examples

```json
[
  {
    "setup": "Assume 3 regimes: $R_1$ (Attacking Dominance), $R_2$ (Defensive Stalemate), $R_3$ (High-Tempo Transition). A trained Logistic Regression model outputs probabilities for these regimes. Features $\\mathbf{X}(t)$ include: Possession (%), Shots/min, Average Player Speed (m/s).",
    "steps": "At $t=70:00$, the live feature vector $\\mathbf{X}(70:00)$ is observed as: \n- Possession = 65% \n- Shots/min = 0.8 \n- Average Player Speed = 6.5 m/s \n\nThe trained model processes $\\mathbf{X}(70:00)$ and outputs the following probabilities: \n- $P(R_1 | \\mathbf{X}(70:00)) = 0.72$ \n- $P(R_2 | \\mathbf{X}(70:00)) = 0.18$ \n- $P(R_3 | \\mathbf{X}(70:00)) = 0.10$ \n\nComparing the probabilities, $0.72$ is the highest.",
    "expected": "Regime(70:00) = Attacking Dominance ($R_1$)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Hidden Markov Models in Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Barredo Arrieta, I., et al.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/math8091488", "doi": "10.3390/math8091488", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A tutorial on hidden Markov models and selected applications in speech recognition", "doi": "", "status": "pending_verification"}
- {"title": "Rabiner, L. R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/5.13607", "doi": "10.1109/5.13607", "status": "pending_verification"}
- {"title": "Tactical Analysis of Football Matches Using Spatio-Temporal Data", "authors": "Perin, C., Klemmer, S. R., Fekete, J. D.", "year": 2013, "doi": "10.1109/TVCG.2013.213", "url": "https://doi.org/10.1109/TVCG.2013.213", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Automated Tactical Analysis of Football Matches", "authors": "Bialkowski, A., Lucey, S., Van Haaren, J., Sridharan, S.", "year": 2014, "doi": "10.1109/CVPRW.2014.13", "url": "https://doi.org/10.1109/CVPRW.2014.13", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Discovering and Characterizing Game States in Soccer", "authors": "Fernández, J., Bornn, L., Cervone, D.", "year": 2018, "doi": "10.1109/BigData.2018.8622170", "url": "https://doi.org/10.1109/BigData.2018.8622170", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{Regime}(t) = \\underset{k \\in \\{1, \\dots, M\\}}{\\arg\\max} \\left( P(R_k | \\mathbf{X}(t)) \\right)",
    "formula_name": "Match Regime Detector"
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
      "qwen/qwen3.7-flash": "p(z_t\\mid\\mathbf{x}_{1:t})=frac{p(x_t\\midz_t)sum_{z_{t-1}}p(z_t\\midz_{t-1})p(z_{t-1}\\mid\\mathbf{x}_{1:t-1})}{sum_{k}p(x_t\\midk)sum_{j}p(k\\midj)p(j\\mid\\mathbf{x}_{1:t-1})}",
      "google/gemini-2.5-flash": "\\text{regime}(t)=\\underset{k\\in\\{1\\dotsm\\}}{\\arg\\max}(p(r_k|\\mathbf{x}(t)))"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathbf{x}_t$",
        "$p(x_t\\midz_t)$",
        "$p(z_t\\midz_{t-1})$",
        "$z_t$"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{x}(t)$",
        "$m$",
        "$p(r_k|\\mathbf{x}(t))$",
        "$r_k$",
        "regime(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/5.13607",
        "10.3390/math8091488",
        "atutorialonhiddenmarkovmodelsandselectedapplicationsinspeechrecognition",
        "authors",
        "barredoarrietai.etal.",
        "doi",
        "hiddenmarkovmodelsinsportsanalytics",
        "https://doi.org/10.1109/5.13607",
        "https://doi.org/10.3390/math8091488",
        "rabinerl.r.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1109/bigdata.2018.8622170",
        "10.1109/cvprw.2014.13",
        "10.1109/tvcg.2013.213"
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
      "qwen/qwen3.7-flash": "Detected regime: Counter Attack with confidence 0.63.",
      "google/gemini-2.5-flash": "Regime(70:00) = Attacking Dominance ($R_1$)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

