# 122 — Player Elo Contribution

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
E_{t}^{(T)} = \sum_{p \in \mathcal{S}_{t}^{(T)}} w_{p,t}\,\bigl(R_{p,t} - \bar{R}_{\mathcal{L}}\bigr), \qquad \Delta R^{\mathrm{team}}_{t} = \alpha\,\bigl(E_{t}^{(H)} - E_{t}^{(A)}\bigr)
$$

## Derivation

Start from the Elo rating system: for players (or teams) i,j with ratings R_i,R_j, the expected score is P(i\succ j)=\frac{1}{1+10^{-(R_i-R_j)/400}} (Elo, 1978; logistic link). The player-level contribution is obtained by decomposing a team rating into an additive aggregate over the players actually fielded, S_t^{(T)} being the set of players active for team T at match t, weighted by w_{p,t} (expected minutes share, or a role-based share summing to 1). Centering by the league mean \bar{R}_{\mathcal{L}} makes E_t^{(T)} a zero-sum deviation. The rating-difference transfer \Delta R^{\mathrm{team}} then maps the difference of aggregated contributions into a logistic scale via the constant \alpha (conventionally 400/\ln 10 under base-10 logistic scaling, or fitted). Under the independence assumption of player ratings given lineup, the variance of E_t^{(T)} is \sum_p w_{p,t}^2 \sigma_p^2 when individual rating errors are uncorrelated.

## Variables

```json
[
  {
    "name": "E_t^{(T)}",
    "meaning": "aggregated Elo-based player contribution of team T in match t",
    "unit": "Elo points"
  },
  {
    "name": "w_{p,t}",
    "meaning": "weight (expected playing-time share) of player p in match t, sum over fielded players = 1",
    "unit": "dimensionless"
  },
  {
    "name": "R_{p,t}",
    "meaning": "pre-match Elo-type rating of player p",
    "unit": "Elo points"
  },
  {
    "name": "\\bar{R}_{\\mathcal{L}}",
    "meaning": "league mean player rating used for centering",
    "unit": "Elo points"
  },
  {
    "name": "\\alpha",
    "meaning": "scale mapping rating differences to team-strength differences",
    "unit": "dimensionless or Elo/Elo"
  }
]
```

## Theoretical algorithm

- 1. Identify, for match t, the set S_t^{(T)} of players expected to be fielded by team T from pre-match information only.
- 2. Retrieve each player's pre-match rating R_{p,t} from the Elo-type state at time t-.
- 3. Assign expected-minutes weights w_{p,t}, normalised so that sum_p w_{p,t}=1 over S_t^{(T)}, applying shrinkage λ toward role priors.
- 4. Compute the centred aggregate E_t^{(T)} = sum_p w_{p,t}(R_{p,t}-\bar{R}_L).
- 5. Form the difference E_t^{(H)} - E_t^{(A)} and map to a rating-scale shift via α.
- 6. Use the shift inside the logistic expected-score function to obtain a pre-match probability.
- 7. After the result, update each player's rating by K·(actual - expected) weighted by w_{p,t}.

## Numeric examples

```json
[
  {
    "setup": "Team T fields three players with ratings 1650, 1600, 1550; league mean 1500; weights 0.5, 0.3, 0.2.",
    "steps": "Centred deviations: 150, 100, 50. Weighted sum: 0.5·150 + 0.3·100 + 0.2·50 = 75 + 30 + 10 = 115 Elo points.",
    "expected": "E_t^{(T)} = 115 Elo points; if opponent gives 80, difference 35 Elo points, which with α=1 shifts the logistic argument by 35/400 in base-10 scale."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Rating of Chess Players Past and Present", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Elo, Arpad E.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "978-0970495463", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.uschess.org/page/EloRatingSystem", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Methods for Sports Prediction: The Elo System", "doi": "", "status": "pending_verification"}
- {"title": "Holtz, G., & Sacks, J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00031305.2019.1634642", "doi": "10.1080/00031305.2019.1634642", "status": "pending_verification"}
- {"title": "The Rating of Chessplayers, Past and Present", "doi": "", "status": "pending_verification"}
- {"title": "Arpad E. Elo", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Glicko: A Rating System for Chess (Glicko system)", "doi": "", "status": "pending_verification"}
- {"title": "Mark E. Glickman", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00180", "doi": "10.1111/1467-9876.00180", "status": "pending_verification"}
- {"title": "Bayesian Ranking of Players and Teams in Team Sports", "doi": "", "status": "pending_verification"}
- {"title": "Dennis Haslam and collaborators", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "E_{t}^{(T)} = \\sum_{p \\in \\mathcal{S}_{t}^{(T)}} w_{p,t}\\,\\bigl(R_{p,t} - \\bar{R}_{\\mathcal{L}}\\bigr), \\qquad \\Delta R^{\\mathrm{team}}_{t} = \\alpha\\,\\bigl(E_{t}^{(H)} - E_{t}^{(A)}\\bigr)",
    "formula_name": "Player Elo Contribution"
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
      "qwen/qwen3.7-flash": "p(w)=frac{1}{1+10^{-frac{1}{k}(sum_{i\\in\\mathcal{t}_a}w_ir_i-sum_{j\\in\\mathcal{t}_b}w_jr_j)}}",
      "anthropic/claude-haiku-5.5": "e_{t}^{(t)}=sum_{p\\in\\mathcal{s}_{t}^{(t)}}w_{pt}\\\\bigl(r_{pt}-\\bar{r}_{\\mathcal{l}}\\bigr)\\qquad\\deltar^{\\mathrm{team}}_{t}=\\alpha\\\\bigl(e_{t}^{(h)}-e_{t}^{(a)}\\bigr)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "p(w)",
        "r_k",
        "w_k"
      ],
      "anthropic/claude-haiku-5.5": [
        "\\alpha",
        "\\bar{r}_{\\mathcal{l}}",
        "e_t^{(t)}",
        "r_{pt}",
        "w_{pt}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00031305.2019.1634642",
        "978-0970495463",
        "authors",
        "doi",
        "eloarpade.",
        "holtzg.&sacksj.",
        "https://amstat.tandfonline.com/doi/full/10.1080/00031305.2019.1634642",
        "https://www.uschess.org/page/eloratingsystem",
        "statisticalmethodsforsportsprediction:theelosystem",
        "theratingofchessplayerspastandpresent",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00180",
        "arpade.elo",
        "authors",
        "bayesianrankingofplayersandteamsinteamsports",
        "dennishaslamandcollaborators",
        "doi",
        "glicko:aratingsystemforchess(glickosystem)",
        "https://doi.org/10.1111/1467-9876.00180",
        "marke.glickman",
        "theratingofchessplayerspastandpresent",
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
      "qwen/qwen3.7-flash": "Expected win probability for Team A ≈ 0.760",
      "anthropic/claude-haiku-5.5": "E_t^{(T)} = 115 Elo points; if opponent gives 80, difference 35 Elo points, which with α=1 shifts the logistic argument by 35/400 in base-10 scale."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

