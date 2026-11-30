# 118 — Lineup Strength Model

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{LSM}_k = \sum_{i=1}^{N_k} w_i \cdot S_i
$$

## Derivation

The Lineup Strength Model (LSM) is fundamentally a weighted average or sum of individual player strengths within a given lineup. The core idea is that the overall strength of a team's starting eleven (or squad for a specific match) is a composite function of the strengths of its constituent players. \newline\newline Let $S_i$ represent the individual strength rating of player $i$. This rating could be derived from various sources, such as historical performance metrics (goals, assists, tackles, passes completed, etc.), advanced statistical models (e.g., xG chain contributions, defensive actions per 90 minutes), or expert subjective evaluations. \newline\newline Let $w_i$ be a weighting factor assigned to player $i$. This weighting factor accounts for the player's importance, position, or role within the team's tactical setup. For instance, a central striker or a key playmaker might receive a higher weight than a utility defender, reflecting their greater impact on the team's offensive or defensive output. Alternatively, weights could be uniform if all players are considered equally impactful, or they could be normalized to sum to 1 for a true weighted average. \newline\newline The summation $\sum_{i=1}^{N_k}$ indicates that the individual strengths of all $N_k$ players in the lineup $k$ are aggregated. The model assumes a linear additive relationship, meaning that the contributions of individual players combine directly to form the team's overall lineup strength. This linearity is a simplifying assumption, as player interactions and synergies are complex and non-linear in reality. However, for a first-order approximation, a weighted sum provides a robust and interpretable measure.

## Variables

```json
[
  {
    "name": "LSM_k",
    "meaning": "Lineup Strength Model score for lineup k",
    "unit": "dimensionless (or arbitrary strength units)"
  },
  {
    "name": "N_k",
    "meaning": "Number of players in lineup k (typically 11 for a starting lineup)",
    "unit": "dimensionless"
  },
  {
    "name": "w_i",
    "meaning": "Weighting factor for player i",
    "unit": "dimensionless"
  },
  {
    "name": "S_i",
    "meaning": "Individual strength rating for player i",
    "unit": "dimensionless (or arbitrary strength units)"
  }
]
```

## Theoretical algorithm

- 1. For each player $i$ in the potential pool, determine or retrieve their individual strength rating $S_i$. This rating should ideally be normalized or scaled to a consistent range.
- 2. For each player $i$, assign a weighting factor $w_i$. This factor can be uniform (e.g., $w_i = 1$ for all players), position-dependent (e.g., strikers get higher weights), or derived from more complex analyses of player impact.
- 3. For a given lineup $k$, identify all $N_k$ players selected for that lineup.
- 4. For each player $i$ in lineup $k$, multiply their individual strength rating $S_i$ by their assigned weighting factor $w_i$.
- 5. Sum these weighted individual strengths for all players in lineup $k$ to obtain the total Lineup Strength Model score, $\text{LSM}_k$.

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified lineup of 3 players for a specific match. Player A (Striker), Player B (Midfielder), Player C (Defender). We use a strength scale of 0-100.",
    "steps": "1. Player Strength Ratings: $S_A = 90$, $S_B = 80$, $S_C = 70$. \n2. Weighting Factors (position-based): Strikers $w=1.2$, Midfielders $w=1.0$, Defenders $w=0.8$. \n3. Calculate weighted strengths: \n   - Player A: $1.2 \\times 90 = 108$ \n   - Player B: $1.0 \\times 80 = 80$ \n   - Player C: $0.8 \\times 70 = 56$ \n4. Sum for LSM: $108 + 80 + 56 = 244$",
    "expected": "The Lineup Strength Model score for this lineup is 244."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Value of Winning: An Econometric Analysis of Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Carlin, P., & Thomson, A.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.2517-6161.1996.tb02089.x", "doi": "10.1111/j.2517-6161.1996.tb02089.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Handbook of Sports Economics, Volume 1", "doi": "", "status": "pending_verification"}
- {"title": "Szymanski, S., & Kuennel, R. (Eds.)", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9781139014965", "doi": "10.1017/CBO9781139014965", "status": "pending_verification"}
- {"title": "The Economics of Professional Football", "authors": "Stefan Szymanski, Andrew S. Zimbalist", "year": 2005, "doi": "10.1017/CBO9780511493973", "url": "https://doi.org/10.1017/CBO9780511493973", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Soccermatics: Mathematical Adventures in the Beautiful Game", "authors": "David Sumpter", "year": 2016, "doi": "10.1142/9781786340058", "url": "https://doi.org/10.1142/9781786340058", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{LSM}_k = \\sum_{i=1}^{N_k} w_i \\cdot S_i",
    "formula_name": "Lineup Strength Model"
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
      "qwen/qwen3.7-flash": "s_{\\text{lineup}}=sum_{i=1}^{11}w_ip_i+lambdasum_{i<j}\\mathbb{i}(\\text{compat}_{ij})\\cdots_{ij}+\\epsilon",
      "google/gemini-2.5-flash": "\\text{lsm}_k=sum_{i=1}^{n_k}w_i\\cdots_i"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "compat_ij",
        "epsilon",
        "lambda",
        "p_i",
        "s_ij",
        "s_lineup",
        "w_i"
      ],
      "google/gemini-2.5-flash": [
        "lsm_k",
        "n_k",
        "s_i",
        "w_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1017/cbo9781139014965",
        "10.1111/j.2517-6161.1996.tb02089.x",
        "authors",
        "carlinp.&thomsona.",
        "doi",
        "handbookofsportseconomicsvolume1",
        "https://doi.org/10.1017/cbo9781139014965",
        "https://doi.org/10.1111/j.2517-6161.1996.tb02089.x",
        "szymanskis.&kuennelr.(eds.)",
        "thevalueofwinning:aneconometricanalysisofsoccer",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1017/cbo9780511493973",
        "10.1142/9781786340058"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "S_lineup ≈ 0.93 (standardized units). Maps to ~62% win probability via calibrated sigmoid.",
      "google/gemini-2.5-flash": "The Lineup Strength Model score for this lineup is 244."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

