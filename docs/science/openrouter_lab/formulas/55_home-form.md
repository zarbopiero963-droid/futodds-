# 55 — Home Form Elo (HFE)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\text{HFE}_t = \alpha \cdot \hat{p}_{\text{home}}(t) + (1 - \alpha) \cdot \text{Elo}_{\text{base}}
$$

## Derivation

The Home Form Elo is a hybrid estimator combining the static strength of a team's Elo rating with the dynamic probability of winning at home derived from recent form. Let $\text{Elo}_A$ and $\text{Elo}_B$ be the ratings of the home and away teams respectively. The expected score for the home team in a single match is given by the Elo expectation function: $$ E_A = \frac{1}{1 + 10^{(\text{Elo}_B - \text{Elo}_A)/400}} $$ Recent form is aggregated over the last $N$ matches. Let $r_i \in \{0, 1, 0.5\}$ be the result of the $i$-th most recent match (Win=1, Draw=0.5, Loss=0). The empirical win probability is $\hat{p} = \frac{1}{N} \sum_{i=1}^N r_i$. However, to align with Elo scaling, we often map this to an 'effective Elo' or use it as a direct weight in a convex combination with the base Elo-derived advantage. A more rigorous approach defines the Home Advantage ($HA$) as an additive term to Elo difference. The HFE adjusts the effective Elo difference $D$ by incorporating form into the home advantage component: $$ D_t = (\text{Elo}_A - \text{Elo}_B) + HA_0 + \beta (\hat{p}_{\text{home}} - 0.5) $$ where $HA_0$ is the baseline home advantage (~28-36 Elo points). The final metric is often normalized back to a probability or used directly in Poisson lambda calculation.

## Variables

```json
[
  {
    "name": "HFE_t",
    "meaning": "Home Form Elo Score at time t",
    "unit": "dimensionless (Elo points)"
  },
  {
    "name": "Elo_A",
    "meaning": "Current Elo rating of Home Team",
    "unit": "Elo points"
  },
  {
    "name": "Elo_B",
    "meaning": "Current Elo rating of Away Team",
    "unit": "Elo points"
  },
  {
    "name": "p_hat_home",
    "meaning": "Empirical win rate of Home Team in last N games",
    "unit": "probability [0,1]"
  },
  {
    "name": "alpha",
    "meaning": "Smoothing factor for form vs static Elo",
    "unit": "dimensionless"
  },
  {
    "name": "N",
    "meaning": "Window size for form calculation",
    "unit": "matches"
  }
]
```

## Theoretical algorithm

- 1. Retrieve current Elo ratings for both teams from the global pool.
- 2. Identify the last N completed matches for the home team.
- 3. Calculate the average result vector (W/D/L) to obtain p_hat_home.
- 4. Compute the baseline expected score using standard Elo formula.
- 5. Apply the convex combination or adjustment factor alpha to blend p_hat_home with the baseline expectation.
- 6. Output the adjusted Home Form Elo value.

## Numeric examples

```json
[
  {
    "setup": "Home Team Elo: 1500, Away Team Elo: 1500. Last 5 results: W, W, D, L, W.",
    "steps": "1. p_hat = (1+1+0.5+0+1)/5 = 0.7. 2. Base Elo diff = 0. 3. Assume alpha=0.5. 4. Adjusted prob contribution = 0.5 * 0.7 + 0.5 * 0.5 (baseline 0.5 for equal elo) = 0.6. 5. Convert back to Elo equivalent if needed.",
    "expected": "Adjusted Home Win Probability ~ 0.60"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Rating Chessplayers: A Rapid but Reliable Method", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Arpad Elo", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://en.wikipedia.org/wiki/Elo_rating_system", "doi": "", "status": "pending_verification"}
- {"title": "Expected Goals: A Statistical Measure of Shot Quality", "doi": "", "status": "pending_verification"}
- {"title": "Ben McGarry et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461391.2015.1018935", "doi": "10.1080/17461391.2015.1018935", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

