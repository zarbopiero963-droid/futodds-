# 175 — League-Specific Ensemble

- Family: `MATH_CALCULATION`
- Category: Ensemble, Monte Carlo e copule
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P_{\text{ensemble}, k}(y|x) &= \sum_{i=1}^{N_k} w_{i,k} \cdot P_{i,k}(y|x) \\ \text{where } \sum_{i=1}^{N_k} w_{i,k} &= 1 \text{ for each league } k \end{aligned}
$$

## Derivation

The concept of a League-Specific Ensemble arises from the observation that predictive models often exhibit varying performance across different domains or sub-populations within a larger dataset. In sports analytics, different football leagues (e.g., Premier League, La Liga, Serie A) can have distinct characteristics: varying levels of competitiveness, typical goal counts, home advantage effects, refereeing styles, and tactical approaches. A model that performs well in one league might not generalize optimally to another.

A League-Specific Ensemble addresses this by creating or tuning an ensemble specifically for each league. Instead of a single set of global weights or a single ensemble structure applied universally, each league $k$ has its own dedicated ensemble. This means that for a given league $k$, we select a subset of available models (or all models) and assign weights $w_{i,k}$ to each model $i$ within that league's ensemble. The weights $w_{i,k}$ are optimized to maximize predictive performance specifically for league $k$.

Let $N_k$ be the number of individual models considered for ensemble in league $k$. For a given input $x$ (e.g., match features) and a target outcome $y$ (e.g., match result), the ensemble prediction for league $k$ is a weighted average of the individual model predictions for that league:
$$ P_{\text{ensemble}, k}(y|x) = \sum_{i=1}^{N_k} w_{i,k} \cdot P_{i,k}(y|x) $$
where $P_{i,k}(y|x)$ is the prediction of model $i$ for outcome $y$ given features $x$, specifically when applied to data from league $k$. The weights $w_{i,k}$ must satisfy the conditions of being non-negative and summing to one for each league $k$: $\sum_{i=1}^{N_k} w_{i,k} = 1$ and $w_{i,k} \ge 0$.

The derivation of the specific weights $w_{i,k}$ typically involves an optimization process. This could be a simple historical performance-based weighting (e.g., inverse of past loss on league $k$ data), or more sophisticated methods like stacking/super-learning where a meta-learner is trained on the predictions of base models, using only data from league $k$ to determine the optimal combination weights. The core idea is that the 'best' combination of models (and their respective influences) is not universal but context-dependent, specifically on the league in this case.

## Variables

```json
[
  {
    "name": "$P_{\\text{ensemble}, k}(y|x)$",
    "meaning": "Ensemble's predicted probability (or value) for outcome $y$ given features $x$, specific to league $k$",
    "unit": "Dimensionless (probability) or unit of predicted value"
  },
  {
    "name": "$w_{i,k}$",
    "meaning": "Weight of individual model $i$ within the ensemble for league $k$",
    "unit": "Dimensionless"
  },
  {
    "name": "$P_{i,k}(y|x)$",
    "meaning": "Individual model $i$'s predicted probability (or value) for outcome $y$ given features $x$, when applied to league $k$",
    "unit": "Dimensionless (probability) or unit of predicted value"
  },
  {
    "name": "$N_k$",
    "meaning": "Number of individual models in the ensemble for league $k$",
    "unit": "Dimensionless"
  },
  {
    "name": "$x$",
    "meaning": "Input features for a given match (e.g., team strengths, home advantage)",
    "unit": "Varies by feature"
  },
  {
    "name": "$y$",
    "meaning": "Target outcome (e.g., Home Win, Draw, Away Win)",
    "unit": "Categorical or continuous"
  },
  {
    "name": "$k$",
    "meaning": "Index representing a specific football league",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Identify the distinct leagues ($k=1, \dots, M$) for which predictions are required.
- 2. For each league $k$ independently:
- 3. Select a set of $N_k$ individual base models that will form the ensemble for that league. This set can be universal across leagues or customized.
- 4. Collect historical match data specifically for league $k$.
- 5. Train or evaluate each of the $N_k$ individual models on the historical data of league $k$. This step might involve re-training models on league-specific data or simply evaluating pre-trained global models on league-specific test sets.
- 6. Determine the optimal weights $w_{i,k}$ for each model $i$ in league $k$'s ensemble. This can be done by:
-    a. **Performance-based weighting:** Assigning weights inversely proportional to past prediction error (e.g., Brier score, log loss) on league $k$ data.
-    b. **Stacking/Super-learning:** Training a meta-learner (e.g., logistic regression, neural network) on the predictions of the $N_k$ base models, using only league $k$ data, to learn the optimal combination weights.
-    c. **Simple averaging:** If no specific performance differences are observed or desired, set $w_{i,k} = 1/N_k$.
- 7. Store the determined weights $w_{i,k}$ for each league $k$.
- 8. When making a new prediction for a match in league $k'$:
- 9. Obtain predictions $P_{i,k'}(y|x)$ from each individual model $i$ for the given match.
- 10. Combine these predictions using the pre-determined league-specific weights: $P_{\text{ensemble}, k'}(y|x) = \sum_{i=1}^{N_{k'}} w_{i,k'} \cdot P_{i,k'}(y|x)$.
- 11. Output the league-specific ensemble prediction.

## Numeric examples

```json
[
  {
    "setup": "Consider two leagues, League A and League B. We have two individual models, Model 1 and Model 2. We want to predict the probability of a Home Win (HW).",
    "steps": "For League A:\n   - Historical evaluation on League A data shows Model 1 has a Brier score of 0.15, and Model 2 has a Brier score of 0.10.\n   - Using inverse Brier score for weighting (normalized): $w_{1,A} \\propto 1/0.15 \\approx 6.67$, $w_{2,A} \\propto 1/0.10 = 10$.\n   - Normalized weights: $w_{1,A} = 6.67 / (6.67+10) \\approx 0.40$, $w_{2,A} = 10 / (6.67+10) \\approx 0.60$.\n   - For a new match in League A, Model 1 predicts HW probability $P_{1,A}(HW|x) = 0.55$, Model 2 predicts $P_{2,A}(HW|x) = 0.60$.\n   - Ensemble prediction for League A: $P_{\\text{ensemble}, A}(HW|x) = 0.40 \\cdot 0.55 + 0.60 \\cdot 0.60 = 0.22 + 0.36 = 0.58$.\n\nFor League B:\n   - Historical evaluation on League B data shows Model 1 has a Brier score of 0.12, and Model 2 has a Brier score of 0.18.\n   - Using inverse Brier score for weighting (normalized): $w_{1,B} \\propto 1/0.12 \\approx 8.33$, $w_{2,B} \\propto 1/0.18 \\approx 5.56$.\n   - Normalized weights: $w_{1,B} = 8.33 / (8.33+5.56) \\approx 0.60$, $w_{2,B} = 5.56 / (8.33+5.56) \\approx 0.40$.\n   - For a new match in League B, Model 1 predicts HW probability $P_{1,B}(HW|x) = 0.65$, Model 2 predicts $P_{2,B}(HW|x) = 0.70$.\n   - Ensemble prediction for League B: $P_{\\text{ensemble}, B}(HW|x) = 0.60 \\cdot 0.65 + 0.40 \\cdot 0.70 = 0.39 + 0.28 = 0.67$.",
    "expected": "For League A, the ensemble prediction for Home Win is 0.58, with Model 2 having a higher weight (0.60). For League B, the ensemble prediction for Home Win is 0.67, with Model 1 having a higher weight (0.60). This demonstrates how weights are specific to each league based on historical performance."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "Data Analysis Using Regression and Multilevel/Hierarchical Models", "authors": "Andrew Gelman, Jennifer Hill", "year": 2007, "doi": "10.1017/CBO9780511803545", "url": "https://github.com/stan-dev/example-conversions/wiki/Gelman-Hill", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Ensemble Methods: Foundations and Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Zhi-Hua Zhou", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b12207", "doi": "10.1201/b12207", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Super Learner", "doi": "", "status": "pending_verification"}
- {"title": "Mark J. van der Laan, Eric C. Polley, Alan E. Hubbard", "doi": "", "status": "pending_verification"}
- {"title": "10.2202/1544-6115.1203", "doi": "10.2202/1544-6115.1203", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P_{\\text{ensemble}, k}(y|x) &= \\sum_{i=1}^{N_k} w_{i,k} \\cdot P_{i,k}(y|x) \\\\ \\text{where } \\sum_{i=1}^{N_k} w_{i,k} &= 1 \\text{ for each league } k \\end{aligned}",
    "formula_name": "League-Specific Ensemble"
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
      "qwen/qwen3.7-flash": "\\hat{y}_{ij}=f_{\\text{meta}}\\big(h_1(\\mathbf{x}_{ij})\\dotsh_k(\\mathbf{x}_{ij})\\boldsymbol{\\gamma}_j\\big)\\quad\\boldsymbol{\\gamma}_j\\sim\\mathcal{n}(\\boldsymbol{mu}_{\\boldsymbol{\\gamma}}\\boldsymbol{sigma}_{\\boldsymbol{\\gamma}})",
      "google/gemini-2.5-flash": "\\begin{aligned}p_{\\text{ensemble}k}(y|x)&=sum_{i=1}^{n_k}w_{ik}\\cdotp_{ik}(y|x)\\\\\\text{where}sum_{i=1}^{n_k}w_{ik}&=1\\text{foreachleague}k\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\boldsymbol{\\gamma}_j$",
        "$\\boldsymbol{mu}_{\\boldsymbol{\\gamma}}$",
        "$\\boldsymbol{sigma}_{\\boldsymbol{\\gamma}}$",
        "$j$"
      ],
      "google/gemini-2.5-flash": [
        "$k$",
        "$n_k$",
        "$p_{\\text{ensemble}k}(y|x)$",
        "$p_{ik}(y|x)$",
        "$w_{ik}$",
        "$x$",
        "$y$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9780511803545"
      ],
      "google/gemini-2.5-flash": [
        "10.1201/b12207",
        "10.2202/1544-6115.1203",
        "authors",
        "doi",
        "ensemblemethods:foundationsandalgorithms",
        "https://doi.org/10.1201/b12207",
        "https://doi.org/10.2202/1544-6115.1203",
        "markj.vanderlaanericc.polleyalane.hubbard",
        "superlearner",
        "title",
        "url",
        "year",
        "zhi-huazhou"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "League B reverts toward global average; League A retains stronger local adjustment.",
      "google/gemini-2.5-flash": "For League A, the ensemble prediction for Home Win is 0.58, with Model 2 having a higher weight (0.60). For League B, the ensemble prediction for Home Win is 0.67, with Model 1 having a higher weight (0.60). This demonstrates how weights are specific to each league based on historical performance."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

