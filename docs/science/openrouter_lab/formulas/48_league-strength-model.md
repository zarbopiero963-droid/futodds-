# 48 — League Strength Model (Average Elo Adjustment)

- Family: `MATH_CALCULATION`
- Category: Forza delle squadre, Elo e forma
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mu_L = \frac{1}{N} \sum_{k=1}^{N} E_k, \quad \sigma_L^2 = \frac{1}{N} \sum_{k=1}^{N} (E_k - \mu_L)^2
$$

## Derivation

League strength is defined as the aggregate quality of its constituent teams. Using Elo ratings $E_k$ as the proxy for team strength, the mean Elo $\mu_L$ represents the average competitive level. The variance $\sigma_L^2$ captures the internal competitiveness (parity). To compare leagues, one often normalizes against a baseline league (e.g., La Liga or Premier League) or converts Elo differences to win probabilities using the logistic curve: $P(win) = \frac{1}{1 + 10^{-(E_{team} - E_{league})/400}}$. The expected performance of a team from League L against an external opponent is derived by integrating over the distribution of $E_k$.

## Variables

```json
[
  {
    "name": "\\mu_L",
    "meaning": "Mean Elo rating of teams in league L",
    "unit": "Elo points"
  },
  {
    "name": "\\sigma_L^2",
    "meaning": "Variance of Elo ratings in league L",
    "unit": "Elo points squared"
  },
  {
    "name": "E_k",
    "meaning": "Current Elo rating of team k in league L",
    "unit": "Elo points"
  },
  {
    "name": "N",
    "meaning": "Number of teams in league L",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Collect current Elo ratings $E_k$ for all $N$ teams in the target league.
- 2. Calculate the arithmetic mean $\mu_L = \frac{1}{N} \sum E_k$.
- 3. Calculate the standard deviation $\sigma_L = \sqrt{\frac{1}{N} \sum (E_k - \mu_L)^2}$.
- 4. Normalize $\mu_L$ against a reference league if cross-league comparison is needed.
- 5. Use $\mu_L$ as the effective strength of 'League L' in predictive models.

## Numeric examples

```json
[
  {
    "setup": "League X has 3 teams with Elo: 2000, 1800, 1600.",
    "steps": "$\\mu_X = (2000+1800+1600)/3 = 1800$. $\\sigma_X^2 = ((200)^2 + 0 + (-200)^2)/3 = 80000/3 \\approx 26666$. $\\sigma_X \\approx 163$.",
    "expected": "League Mean Strength: 1800 Elo. High variance indicates low parity."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Rating of Chessplayers: Past and Present", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Arpad E Elo", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://en.wikipedia.org/wiki/Elo_rating_system", "doi": "", "status": "pending_verification"}
- {"title": "Measuring Soccer Team Performance Using Elo Ratings", "doi": "", "status": "pending_verification"}
- {"title": "Pollard R", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/17461390701435216", "doi": "10.1080/17461390701435216", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

