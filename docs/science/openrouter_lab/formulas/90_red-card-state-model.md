# 90 — Red-Card State Model

- Family: `MATH_CALCULATION`
- Category: Markov e pressione live
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\mathbf{Q}' = \mathbf{Q} \circ \mathbf{R}
$$

## Derivation

The Red-Card State Model extends the basic Score-State Transition Model by explicitly accounting for the impact of a red card on the goal scoring rates. A red card fundamentally alters the dynamics of a football match, typically by reducing the strength of the affected team and potentially increasing the strength of the opposing team. This change is reflected in the instantaneous goal scoring rates.

Let $\mathbf{Q}$ be the original infinitesimal generator matrix for the continuous-time Markov chain, as defined in the Score-State Transition Model, representing the goal scoring rates under normal conditions. When a red card occurs, the underlying goal scoring rates for the home team ($\lambda_H$) and away team ($\lambda_A$) are modified. These modified rates, denoted as $\lambda'_H$ and $\lambda'_A$, are used to construct a new infinitesimal generator matrix, $\mathbf{Q}'$.

The modification of rates can be modeled multiplicatively. If the home team receives a red card, their attacking strength is typically reduced, and their defensive vulnerability increases. Conversely, the away team might find it easier to score and harder to concede. Let $c_H^{att}$ be a multiplicative factor for the home team's attack rate, $c_H^{def}$ for their defense rate (which affects the opponent's attack rate), and similarly for the away team $c_A^{att}, c_A^{def}$.

If the home team receives a red card:
$\lambda'_H = \lambda_H \cdot c_{RC,H}^{att}$ (home team's scoring rate decreases)
$\lambda'_A = \lambda_A \cdot c_{RC,H}^{def}$ (away team's scoring rate against home increases)

If the away team receives a red card:
$\lambda'_H = \lambda_H \cdot c_{RC,A}^{def}$ (home team's scoring rate against away increases)
$\lambda'_A = \lambda_A \cdot c_{RC,A}^{att}$ (away team's scoring rate decreases)

These modified rates $\lambda'_H$ and $\lambda'_A$ are then used to construct the new rate matrix $\mathbf{Q}'$. The structure of $\mathbf{Q}'$ is identical to $\mathbf{Q}$, but with the updated rates. For any transition from state $(s_H, s_A)$ to $(s_H+1, s_A)$, the rate becomes $\lambda'_H$. For any transition from $(s_H, s_A)$ to $(s_H, s_A+1)$, the rate becomes $\lambda'_A$. The diagonal elements are adjusted accordingly: $q'_{(s_H, s_A) \to (s_H, s_A)} = -(\lambda'_H + \lambda'_A)$.

The equation $\mathbf{Q}' = \mathbf{Q} \circ \mathbf{R}$ is a conceptual representation where $\mathbf{R}$ is a matrix of multiplicative adjustment factors. Each element $r_{ij}$ in $\mathbf{R}$ would be 1 if no red card, or $c_{RC,X}^{att/def}$ if a red card affects that specific transition rate. The Hadamard product (element-wise product) $\circ$ is used to indicate that the original rates in $\mathbf{Q}$ are scaled by these factors to produce $\mathbf{Q}'$. This is a simplification; in practice, one reconstructs $\mathbf{Q}'$ from the modified $\lambda'_H, \lambda'_A$ values.

## Variables

```json
[
  {
    "name": "$\\mathbf{Q}$",
    "meaning": "Infinitesimal generator matrix (rate matrix) under normal conditions (no red card).",
    "unit": "time$^{-1}$"
  },
  {
    "name": "$\\mathbf{Q}'$",
    "meaning": "Modified infinitesimal generator matrix after a red card event.",
    "unit": "time$^{-1}$"
  },
  {
    "name": "$\\mathbf{R}$",
    "meaning": "Conceptual matrix of multiplicative adjustment factors for transition rates due to a red card. This is a conceptual representation for the Hadamard product; in practice, $\\mathbf{Q}'$ is reconstructed.",
    "unit": "dimensionless"
  },
  {
    "name": "$\\lambda_H$",
    "meaning": "Home team's goal scoring rate under normal conditions.",
    "unit": "time$^{-1}$"
  },
  {
    "name": "$\\lambda_A$",
    "meaning": "Away team's goal scoring rate under normal conditions.",
    "unit": "time$^{-1}$"
  },
  {
    "name": "$\\lambda'_H$",
    "meaning": "Home team's goal scoring rate after a red card.",
    "unit": "time$^{-1}$"
  },
  {
    "name": "$\\lambda'_A$",
    "meaning": "Away team's goal scoring rate after a red card.",
    "unit": "time$^{-1}$"
  }
]
```

## Theoretical algorithm

- 1. Initialize Score-State Transition Model: Before any red card, use the standard Score-State Transition Model (Slot 89) to calculate the probability distribution $\mathbf{P}(t_{RC})$ up to the time of the red card $t_{RC}$. This involves using the initial goal rates $\lambda_H, \lambda_A$ to construct $\mathbf{Q}$ and then computing $\mathbf{P}(t_{RC}) = \mathbf{P}(0) \exp(\mathbf{Q} t_{RC})$.
- 2. Identify Red Card Event: Detect the occurrence of a red card and determine which team received it and at what time $t_{RC}$.
- 3. Adjust Goal Rates: Based on which team received the red card, apply the appropriate multiplicative adjustment factors ($c_{RC,H}^{att}$, $c_{RC,H}^{def}$, etc.) to the original goal rates $\lambda_H, \lambda_A$ to obtain the new rates $\lambda'_H, \lambda'_A$.
-    - If Home team gets red card: $\lambda'_H = \lambda_H \cdot c_{RC,H}^{att}$, $\lambda'_A = \lambda_A \cdot c_{RC,H}^{def}$.
-    - If Away team gets red card: $\lambda'_H = \lambda_H \cdot c_{RC,A}^{def}$, $\lambda'_A = \lambda_A \cdot c_{RC,A}^{att}$.
- 4. Construct New Infinitesimal Generator Matrix ($\mathbf{Q}'$): Create a new rate matrix $\mathbf{Q}'$ using the adjusted rates $\lambda'_H, \lambda'_A$. The structure of $\mathbf{Q}'$ remains the same as $\mathbf{Q}$, but the off-diagonal elements corresponding to goal transitions are replaced by the new rates, and diagonal elements are updated accordingly.
- 5. Continue Simulation with New Rates: From time $t_{RC}$ onwards, use the new rate matrix $\mathbf{Q}'$ to continue the Markov chain simulation. The probability distribution at any subsequent time $t > t_{RC}$ is given by $\mathbf{P}(t) = \mathbf{P}(t_{RC}) \exp(\mathbf{Q}' (t - t_{RC}))$.
- 6. Aggregate Probabilities: Continue this process until the end of the match ($T_{final}$) to obtain $\mathbf{P}(T_{final})$. From this final distribution, derive outcome probabilities (Home Win, Draw, Away Win, Over/Under goals, etc.).

## Numeric examples

```json
[
  {
    "setup": "Consider a match where the initial goal rates are $\\lambda_H = 1.5$ goals/90min and $\\lambda_A = 1.0$ goals/90min. At 60 minutes, the score is 1-0 (Home leading), and the Home team receives a red card. We want to predict the score distribution for the remaining 30 minutes. Assume red card adjustment factors: $c_{RC,H}^{att} = 0.7$ (home attack reduced), $c_{RC,H}^{def} = 1.3$ (away attack against home increased).",
    "steps": "1. Initial rates (per minute): $\\lambda_H = 1.5/90 = 1/60$ goals/min, $\\lambda_A = 1.0/90 = 1/90$ goals/min.\n2. At $t=60$ minutes, the score is (1,0). The probability vector $\\mathbf{P}(60)$ would have 1 at the (1,0) state and 0 elsewhere.\n3. Home team receives red card. Adjust rates:\n   $\\lambda'_H = \\lambda_H \\cdot c_{RC,H}^{att} = (1/60) \\cdot 0.7 = 0.7/60 \\approx 0.01167$ goals/min.\n   $\\lambda'_A = \\lambda_A \\cdot c_{RC,H}^{def} = (1/90) \\cdot 1.3 = 1.3/90 \\approx 0.01444$ goals/min.\n4. Construct the new infinitesimal generator matrix $\\mathbf{Q}'$ using $\\lambda'_H$ and $\\lambda'_A$. For example, if the state space includes (1,0), (2,0), (1,1), (2,1), (1,2), (2,2) as in the previous example, the $\\mathbf{Q}'$ matrix would be:\n   $$ \\mathbf{Q}' = \\begin{pmatrix}\n   -(\\lambda'_H+\\lambda'_A) & \\lambda'_H & \\lambda'_A & 0 & 0 & 0 \\\\ \n   0 & -\\lambda'_A & 0 & \\lambda'_A & 0 & 0 \\\\ \n   0 & 0 & -(\\lambda'_H+\\lambda'_A) & \\lambda'_H & \\lambda'_A & 0 \\\\ \n   0 & 0 & 0 & -\\lambda"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The effect of red cards on the outcome of soccer matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M., & Coates, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-012-0363-6", "doi": "10.1007/s10463-012-0363-6", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\mathbf{Q}' = \\mathbf{Q} \\circ \\mathbf{R}",
    "formula_name": "Red-Card State Model"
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
      "qwen/qwen3.7-flash": "lambda'(t)=lambda(t)\\cdot\\delta_{team}\\cdot\\gamma_{time}(t)",
      "google/gemini-2.5-flash": "\\mathbf{q}'=\\mathbf{q}\\circ\\mathbf{r}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "delta",
        "epsilon",
        "lambda'",
        "t_r"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbf{q}$",
        "$\\mathbf{q}'$",
        "$\\mathbf{r}$",
        "$lambda'_a$",
        "$lambda'_h$",
        "$lambda_a$",
        "$lambda_h$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-012-0363-6",
        "authors",
        "dixonm.&coatesd.",
        "doi",
        "https://link.springer.com/article/10.1007/s10463-012-0363-6",
        "theeffectofredcardsontheoutcomeofsoccermatches",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": []
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

