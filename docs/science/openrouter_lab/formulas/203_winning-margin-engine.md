# 203 — Winning Margin Engine

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(M_H = m) &= \sum_{s_H=0}^{\infty} P(S_H = s_H, S_A = s_H - m) \\ &= \sum_{s_H=\max(0, m)}^{\infty} P(S_H = s_H) P(S_A = s_H - m) \\ P(M_A = m) &= \sum_{s_A=0}^{\infty} P(S_A = s_A, S_H = s_A - m) \\ &= \sum_{s_A=\max(0, m)}^{\infty} P(S_A = s_A) P(S_H = s_A - m) \\ P(M_D = 0) &= \sum_{s=0}^{\infty} P(S_H = s, S_A = s) \\ &= \sum_{s=0}^{\infty} P(S_H = s) P(S_A = s) \end{aligned}
$$

## Derivation

The 'Winning Margin Engine' is not a single, universally defined formula but rather a conceptual framework for calculating the probabilities of various winning margins in a sports match, typically football (soccer). The core idea is to derive these probabilities from the underlying probabilities of individual team scores. \\ \\ Let $S_H$ be the random variable representing the number of goals scored by the home team, and $S_A$ be the random variable representing the number of goals scored by the away team. We assume that $S_H$ and $S_A$ are independent random variables. This independence assumption is a common simplification in many score prediction models, though its validity can be debated (e.g., one team scoring might influence the other's strategy). \\ \\ The winning margin for the home team, $M_H$, is defined as $S_H - S_A$, given that $S_H > S_A$. The probability of the home team winning by a margin $m > 0$ is the sum of probabilities of all scorelines $(s_H, s_A)$ such that $s_H - s_A = m$. \\ \\ $P(M_H = m) = P(S_H - S_A = m \text{ and } S_H > S_A)$ \\ Since $S_H > S_A$ is implied by $S_H - S_A = m$ for $m > 0$, we can simplify this to: \\ $P(M_H = m) = P(S_H - S_A = m)$ for $m > 0$. \\ This can be expressed as a summation over all possible scores $s_H$ for the home team: \\ $P(M_H = m) = \sum_{s_H=0}^{\infty} P(S_H = s_H \text{ and } S_A = s_H - m)$ \\ Given the independence assumption, $P(S_H = s_H \text{ and } S_A = s_H - m) = P(S_H = s_H) P(S_A = s_H - m)$. \\ The score $s_A = s_H - m$ must be non-negative, so $s_H - m \ge 0 \implies s_H \ge m$. Also, $s_H$ must be non-negative. Thus, the summation starts from $s_H = \max(0, m)$. For $m > 0$, this simplifies to $s_H = m$. \\ $P(M_H = m) = \sum_{s_H=m}^{\infty} P(S_H = s_H) P(S_A = s_H - m)$ \\ \\ Similarly, for the away team winning by a margin $m > 0$, $M_A = S_A - S_H$, given $S_A > S_H$. \\ $P(M_A = m) = P(S_A - S_H = m)$ for $m > 0$. \\ $P(M_A = m) = \sum_{s_A=0}^{\infty} P(S_A = s_A \text{ and } S_H = s_A - m)$ \\ Again, assuming independence: \\ $P(M_A = m) = \sum_{s_A=m}^{\infty} P(S_A = s_A) P(S_H = s_A - m)$ \\ \\ For a draw, the margin is $0$, $M_D = 0$, which occurs when $S_H = S_A$. \\ $P(M_D = 0) = P(S_H = S_A)$ \\ $P(M_D = 0) = \sum_{s=0}^{\infty} P(S_H = s \text{ and } S_A = s)$ \\ Assuming independence: \\ $P(M_D = 0) = \sum_{s=0}^{\infty} P(S_H = s) P(S_A = s)$ \\ \\ The crucial component of this engine is the choice of probability distributions for $S_H$ and $S_A$. The Poisson distribution is a common and well-justified choice for modeling goal counts in football due to its properties: it models the number of events occurring in a fixed interval of time or space if these events occur with a known constant mean rate and independently of the time since the last event. Goals in football can be approximated as rare, independent events. \\ \\ If $S_H \sim \text{Poisson}(\lambda_H)$ and $S_A \sim \text{Poisson}(\lambda_A)$, then: \\ $P(S_H = s_H) = \frac{e^{-\lambda_H} \lambda_H^{s_H}}{s_H!}$ \\ $P(S_A = s_A) = \frac{e^{-\lambda_A} \lambda_A^{s_A}}{s_A!}$ \\ \\ Substituting these into the margin equations yields the specific Poisson-based Winning Margin Engine. Other distributions, such as the Negative Binomial (to account for overdispersion) or Zero-Inflated Poisson, can also be used. The general framework remains the same; only the specific form of $P(S_H = s_H)$ and $P(S_A = s_A)$ changes. \\ \\ The sums theoretically extend to infinity, but in practice, they are truncated at a reasonable maximum score (e.g., 10-15 goals), as probabilities for higher scores become negligible. The probabilities for $S_H$ and $S_A$ must sum to 1 over all possible scores. The resulting margin probabilities must also sum to 1 across all possible margins (home win by $m$, away win by $m$, draw).

## Variables

```json
[
  {
    "name": "$P(M_H = m)$",
    "meaning": "Probability that the home team wins by a margin of $m$ goals ($m > 0$).",
    "unit": "dimensionless"
  },
  {
    "name": "$P(M_A = m)$",
    "meaning": "Probability that the away team wins by a margin of $m$ goals ($m > 0$).",
    "unit": "dimensionless"
  },
  {
    "name": "$P(M_D = 0)$",
    "meaning": "Probability of a draw (margin of 0 goals).",
    "unit": "dimensionless"
  },
  {
    "name": "$S_H$",
    "meaning": "Random variable for the number of goals scored by the home team.",
    "unit": "goals"
  },
  {
    "name": "$S_A$",
    "meaning": "Random variable for the number of goals scored by the away team.",
    "unit": "goals"
  },
  {
    "name": "$s_H$",
    "meaning": "Specific number of goals scored by the home team.",
    "unit": "goals"
  },
  {
    "name": "$s_A$",
    "meaning": "Specific number of goals scored by the away team.",
    "unit": "goals"
  },
  {
    "name": "$m$",
    "meaning": "Specific goal margin (positive integer for wins, 0 for draw).",
    "unit": "goals"
  },
  {
    "name": "$\\lambda_H$",
    "meaning": "Average number of goals expected for the home team (Poisson rate parameter).",
    "unit": "goals/match"
  },
  {
    "name": "$\\lambda_A$",
    "meaning": "Average number of goals expected for the away team (Poisson rate parameter).",
    "unit": "goals/match"
  }
]
```

## Theoretical algorithm

- 1. **Estimate Goal Expectancies:** Determine the average goal expectancies for the home team ($\lambda_H$) and the away team ($\lambda_A$). This typically involves analyzing historical match data, considering team strengths, recent form, home advantage, and opponent's defensive capabilities. Methods like Dixon and Coles (1997) or simple averages can be used.
- 2. **Choose Score Distribution:** Select a probability distribution for individual team goal counts. The Poisson distribution is the most common choice, but Negative Binomial or Zero-Inflated Poisson are alternatives.
- 3. **Calculate Individual Score Probabilities:** For each team, calculate the probability of scoring $s$ goals, $P(S_H = s)$ and $P(S_A = s)$, for all relevant scores $s$ up to a practical maximum (e.g., 10-15 goals). For Poisson, use $P(S=s) = \frac{e^{-\lambda} \lambda^s}{s!}$.
- 4. **Calculate Joint Score Probabilities:** Assuming independence, calculate the probability of each specific scoreline $(s_H, s_A)$ as $P(S_H = s_H, S_A = s_A) = P(S_H = s_H) \times P(S_A = s_A)$.
- 5. **Aggregate for Draw Probability:** Sum the joint probabilities for all scorelines where $s_H = s_A$ to get $P(M_D = 0) = \sum_{s=0}^{\text{max_score}} P(S_H = s) P(S_A = s)$.
- 6. **Aggregate for Home Win Margin Probabilities:** For each positive margin $m$ (e.g., $m=1, 2, \dots, \text{max_margin}$), sum the joint probabilities for all scorelines $(s_H, s_A)$ where $s_H - s_A = m$. That is, $P(M_H = m) = \sum_{s_H=m}^{	ext{max_score}} P(S_H = s_H) P(S_A = s_H - m)$.
- 7. **Aggregate for Away Win Margin Probabilities:** Similarly, for each positive margin $m$, sum the joint probabilities for all scorelines $(s_H, s_A)$ where $s_A - s_H = m$. That is, $P(M_A = m) = \sum_{s_A=m}^{	ext{max_score}} P(S_A = s_A) P(S_H = s_A - m)$.
- 8. **Normalize (Optional but Recommended):** If the sum of all calculated margin probabilities (for home wins, away wins, and draws) does not exactly equal 1 due to truncation or floating-point arithmetic, normalize them by dividing each by the total sum.
- 9. **Output Margin Probabilities:** The result is a set of probabilities for each possible winning margin (e.g., Home win by 1, Home win by 2, Draw, Away win by 1, etc.).

## Numeric examples

```json
[
  {
    "setup": "Consider a match where the home team's expected goals $\\lambda_H = 1.5$ and the away team's expected goals $\\lambda_A = 1.0$. We will calculate the probability of a 1-0 home win, a 0-0 draw, and a 0-1 away win, and then the probability of a home win by 1 goal.",
    "steps": "1. **Calculate individual score probabilities (Poisson):**\n   $P(S_H=0) = e^{-1.5} \\frac{1.5^0}{0!} \\approx 0.2231$\n   $P(S_H=1) = e^{-1.5} \\frac{1.5^1}{1!} \\approx 0.3347$\n   $P(S_H=2) = e^{-1.5} \\frac{1.5^2}{2!} \\approx 0.2510$\n   $P(S_A=0) = e^{-1.0} \\frac{1.0^0}{0!} \\approx 0.3679$\n   $P(S_A=1) = e^{-1.0} \\frac{1.0^1}{1!} \\approx 0.3679$\n   $P(S_A=2) = e^{-1.0} \\frac{1.0^2}{2!} \\approx 0.1839$\n\n2. **Calculate specific scoreline probabilities:**\n   $P(S_H=1, S_A=0) = P(S_H=1) \\times P(S_A=0) \\approx 0.3347 \\times 0.3679 \\approx 0.1231$\n   $P(S_H=0, S_A=0) = P(S_H=0) \\times P(S_A=0) \\approx 0.2231 \\times 0.3679 \\approx 0.0821$\n   $P(S_H=0, S_A=1) = P(S_H=0) \\times P(S_A=1) \\approx 0.2231 \\times 0.3679 \\approx 0.0821$\n\n3. **Calculate probability of a home win by 1 goal ($M_H=1$):**\n   $P(M_H=1) = \\sum_{s_H=1}^{\\infty} P(S_H=s_H) P(S_A=s_H-1)$\n   We'll truncate the sum at $s_H=3$ for brevity:\n   $P(M_H=1) \\approx P(S_H=1)P(S_A=0) + P(S_H=2)P(S_A=1) + P(S_H=3)P(S_A=2)$\n   $P(S_H=3) = e^{-1.5} \\frac{1.5^3}{3!} \\approx 0.1255$\n   $P(M_H=1) \\approx (0.3347 \\times 0.3679) + (0.2510 \\times 0.3679) + (0.1255 \\times 0.1839)$\n   $P(M_H=1) \\approx 0.1231 + 0.0924 + 0.0231$",
    "expected": "Probability of 1-0 home win: $P(S_H=1, S_A=0) \\approx 0.1231$\nProbability of 0-0 draw: $P(S_H=0, S_A=0) \\approx 0.0821$\nProbability of 0-1 away win: $P(S_H=0, S_A=1) \\approx 0.0821$\nProbability of home win by 1 goal ($M_H=1$): $P(M_H=1) \\approx 0.2386$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Skellam Distribution and its Applications in Sports Analytics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lambert, D.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.1992.10485973", "doi": "10.1080/00401706.1992.10485973", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "M. J. Dixon, S. G. Coles", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2988821", "doi": "10.2307/2988821", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2988821", "doi": "", "status": "pending_verification"}
- {"title": "Modelling football results using the Skellam distribution", "doi": "", "status": "pending_verification"}
- {"title": "J. Karlis, I. Ntzoufras", "doi": "", "status": "pending_verification"}
- {"title": "10.1002/sim.1458", "doi": "10.1002/sim.1458", "status": "pending_verification"}
- {"title": "A hierarchical Bayesian model for predicting football match outcomes", "doi": "", "status": "pending_verification"}
- {"title": "L. G. McHale, A. J. Scarf", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/02664763.2010.519961", "doi": "10.1080/02664763.2010.519961", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(M_H = m) &= \\sum_{s_H=0}^{\\infty} P(S_H = s_H, S_A = s_H - m) \\\\ &= \\sum_{s_H=\\max(0, m)}^{\\infty} P(S_H = s_H) P(S_A = s_H - m) \\\\ P(M_A = m) &= \\sum_{s_A=0}^{\\infty} P(S_A = s_A, S_H = s_A - m) \\\\ &= \\sum_{s_A=\\max(0, m)}^{\\infty} P(S_A = s_A) P(S_H = s_A - m) \\\\ P(M_D = 0) &= \\sum_{s=0}^{\\infty} P(S_H = s, S_A = s) \\\\ &= \\sum_{s=0}^{\\infty} P(S_H = s) P(S_A = s) \\end{aligned}",
    "formula_name": "Winning Margin Engine"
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
      "qwen/qwen3.7-flash": "p(m=m)=sum_{i-j=m}p(x_h=ix_a=j)p(m\\ge3)=sum_{m=3}^{\\infty}p(m=m)\\text{skellamapproximation:}p(m=m)=e^{-(lambda_h+lambda_a)}(frac{lambda_h}{lambda_a})^{m/2}i_m(2\\sqrt{lambda_hlambda_a})",
      "google/gemini-2.5-flash": "\\begin{aligned}p(m_h=m)&=sum_{s_h=0}^{\\infty}p(s_h=s_hs_a=s_h-m)\\\\&=sum_{s_h=\\max(0m)}^{\\infty}p(s_h=s_h)p(s_a=s_h-m)\\\\p(m_a=m)&=sum_{s_a=0}^{\\infty}p(s_a=s_as_h=s_a-m)\\\\&=sum_{s_a=\\max(0m)}^{\\infty}p(s_a=s_a)p(s_h=s_a-m)\\\\p(m_d=0)&=sum_{s=0}^{\\infty}p(s_h=ss_a=s)\\\\&=sum_{s=0}^{\\infty}p(s_h=s)p(s_a=s)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "i_m",
        "m"
      ],
      "google/gemini-2.5-flash": [
        "$lambda_a$",
        "$lambda_h$",
        "$m$",
        "$p(m_a=m)$",
        "$p(m_d=0)$",
        "$p(m_h=m)$",
        "$s_a$",
        "$s_h$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00401706.1992.10485973",
        "authors",
        "doi",
        "https://doi.org/10.1080/00401706.1992.10485973",
        "lambertd.",
        "theskellamdistributionanditsapplicationsinsportsanalytics",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1002/sim.1458",
        "10.1080/02664763.2010.519961",
        "10.2307/2988821",
        "ahierarchicalbayesianmodelforpredictingfootballmatchoutcomes",
        "authors",
        "doi",
        "https://onlinelibrary.wiley.com/doi/abs/10.1002/sim.1458",
        "https://www.jstor.org/stable/2988821",
        "https://www.tandfonline.com/doi/abs/10.1080/02664763.2010.519961",
        "j.karlisi.ntzoufras",
        "l.g.mchalea.j.scarf",
        "m.j.dixons.g.coles",
        "modellingassociationfootballscoresandinefficienciesinthefootballbettingmarket",
        "modellingfootballresultsusingtheskellamdistribution",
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
      "qwen/qwen3.7-flash": "Probability ~0.11.",
      "google/gemini-2.5-flash": "Probability of 1-0 home win: $P(S_H=1, S_A=0) \\approx 0.1231$\nProbability of 0-0 draw: $P(S_H=0, S_A=0) \\approx 0.0821$\nProbability of 0-1 away win: $P(S_H=0, S_A=1) \\approx 0.0821$\nProbability of home win by 1 goal ($M_H=1$): $P(M_H=1) \\approx 0.2386$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

