# 8 — Skellam Distribution

- Family: `MATH_CALCULATION`
- Category: Modelli matematici dei gol
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{P}(X=k) = e^{-(\lambda_1 + \lambda_2)} \left( \frac{\lambda_1}{\lambda_2} \right)^{k/2} I_{|k|}(2\sqrt{\lambda_1 \lambda_2})
$$

## Derivation

The Skellam distribution models the difference between two independent Poisson-distributed random variables. Let $N_1 \sim \text{Poisson}(\lambda_1)$ and $N_2 \sim \text{Poisson}(\lambda_2)$ be two independent random variables representing, for instance, the number of goals scored by Team 1 and Team 2, respectively. We are interested in the distribution of their difference, $X = N_1 - N_2$. The probability mass function (PMF) of $X$ can be derived using the convolution of the PMFs of $N_1$ and $-N_2$. However, a more direct approach involves using the probability generating functions (PGFs). \\ The PGF for a Poisson distribution with parameter $\lambda$ is $G(z) = e^{\lambda(z-1)}$. \\ For $N_1$, $G_{N_1}(z) = e^{\lambda_1(z-1)}$. \\ For $N_2$, $G_{N_2}(z) = e^{\lambda_2(z-1)}$. \\ For $-N_2$, the PGF is $G_{-N_2}(z) = E[z^{-N_2}] = \sum_{n=0}^{\infty} z^{-n} \frac{e^{-\lambda_2} \lambda_2^n}{n!} = e^{-\lambda_2} \sum_{n=0}^{\infty} \frac{(\lambda_2/z)^n}{n!} = e^{-\lambda_2} e^{\lambda_2/z} = e^{\lambda_2(1/z - 1)}$. \\ Since $N_1$ and $N_2$ are independent, the PGF of their difference $X = N_1 - N_2$ is the product of their individual PGFs: \\ $G_X(z) = G_{N_1}(z) G_{-N_2}(z) = e^{\lambda_1(z-1)} e^{\lambda_2(1/z - 1)} = e^{-(\lambda_1 + \lambda_2)} e^{\lambda_1 z + \lambda_2/z}$. \\ The PMF $P(X=k)$ is the coefficient of $z^k$ in the expansion of $G_X(z)$. We can use the series expansion for $e^u$ and $e^v$: \\ $e^{\lambda_1 z} = \sum_{i=0}^{\infty} \frac{(\lambda_1 z)^i}{i!}$ and $e^{\lambda_2/z} = \sum_{j=0}^{\infty} \frac{(\lambda_2/z)^j}{j!}$. \\ So, $G_X(z) = e^{-(\lambda_1 + \lambda_2)} \left( \sum_{i=0}^{\infty} \frac{\lambda_1^i z^i}{i!} \right) \left( \sum_{j=0}^{\infty} \frac{\lambda_2^j z^{-j}}{j!} \right)$. \\ We are looking for the coefficient of $z^k$. This occurs when $i - j = k$, or $i = j + k$. \\ $P(X=k) = e^{-(\lambda_1 + \lambda_2)} \sum_{j=0}^{\infty} \frac{\lambda_1^{j+k}}{(j+k)!} \frac{\lambda_2^j}{j!}$. \\ This sum can be expressed in terms of the modified Bessel function of the first kind, $I_{\nu}(x)$, which has the series representation: \\ $I_{\nu}(x) = \sum_{m=0}^{\infty} \frac{1}{m! \Gamma(m+\nu+1)} \left( \frac{x}{2} \right)^{2m+\nu}$. \\ For $k \ge 0$, let $\nu = k$, $m = j$, and $x = 2\sqrt{\lambda_1 \lambda_2}$. Then $2m+\nu = 2j+k$. \\ $I_k(2\sqrt{\lambda_1 \lambda_2}) = \sum_{j=0}^{\infty} \frac{1}{j! \Gamma(j+k+1)} (\sqrt{\lambda_1 \lambda_2})^{2j+k} = \sum_{j=0}^{\infty} \frac{1}{j! (j+k)!} (\lambda_1 \lambda_2)^j \lambda_1^{k/2} \lambda_2^{k/2}$. \\ Rearranging the sum for $P(X=k)$: \\ $P(X=k) = e^{-(\lambda_1 + \lambda_2)} \left( \frac{\lambda_1}{\lambda_2} \right)^{k/2} \sum_{j=0}^{\infty} \frac{1}{j! (j+k)!} (\lambda_1 \lambda_2)^j \lambda_1^{k/2} \lambda_2^{k/2} \left( \frac{\lambda_2}{\lambda_1} \right)^{k/2} \frac{\lambda_1^{j+k}}{\lambda_1^{k/2}} \frac{\lambda_2^j}{\lambda_2^{k/2}}$ \\ This is not quite right. Let's re-evaluate the connection to Bessel functions. \\ The sum $P(X=k) = e^{-(\lambda_1 + \lambda_2)} \sum_{j=0}^{\infty} \frac{\lambda_1^{j+k}}{(j+k)!} \frac{\lambda_2^j}{j!}$ can be rewritten as: \\ $P(X=k) = e^{-(\lambda_1 + \lambda_2)} \left( \frac{\lambda_1}{\lambda_2} \right)^{k/2} \sum_{j=0}^{\infty} \frac{(\sqrt{\lambda_1 \lambda_2})^{2j+k}}{j! (j+k)!}$. \\ This sum is precisely the definition of $I_k(2\sqrt{\lambda_1 \lambda_2})$ for $k \ge 0$. \\ For $k < 0$, let $k' = -k > 0$. Then $P(X=k) = P(N_2 - N_1 = k')$. By symmetry, this is $e^{-(\lambda_1 + \lambda_2)} \left( \frac{\lambda_2}{\lambda_1} \right)^{k'/2} I_{k'}(2\sqrt{\lambda_1 \lambda_2})$. \\ Since $I_{-k}(x) = I_k(x)$, we can write this as $e^{-(\lambda_1 + \lambda_2)} \left( \frac{\lambda_1}{\lambda_2} \right)^{k/2} I_{|k|}(2\sqrt{\lambda_1 \lambda_2})$ for all integer $k$. \\ This derivation assumes $N_1$ and $N_2$ are independent Poisson variables.

## Variables

```json
[
  {
    "name": "$X$",
    "meaning": "Difference in goals scored (e.g., Home Goals - Away Goals)",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$k$",
    "meaning": "Specific integer value for the goal difference",
    "unit": "dimensionless (goals)"
  },
  {
    "name": "$\\lambda_1$",
    "meaning": "Expected number of goals for Team 1 (e.g., Home Team)",
    "unit": "goals"
  },
  {
    "name": "$\\lambda_2$",
    "meaning": "Expected number of goals for Team 2 (e.g., Away Team)",
    "unit": "goals"
  },
  {
    "name": "$I_{|k|}(x)$",
    "meaning": "Modified Bessel function of the first kind of order $|k|$",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Estimate the expected goal rate for Team 1 ($\lambda_1$) based on historical performance, attacking strength, defensive weakness, and other relevant factors.
- 2. Estimate the expected goal rate for Team 2 ($\lambda_2$) using a similar methodology.
- 3. For each desired goal difference $k$ (e.g., $k=0$ for a draw, $k=1$ for Team 1 winning by 1 goal, $k=-1$ for Team 2 winning by 1 goal), calculate the value of the modified Bessel function of the first kind, $I_{|k|}(2\sqrt{\lambda_1 \lambda_2})$.
- 4. Substitute $\lambda_1$, $\lambda_2$, $k$, and $I_{|k|}(2\sqrt{\lambda_1 \lambda_2})$ into the Skellam PMF equation to obtain $P(X=k)$.
- 5. Repeat for all relevant $k$ values to obtain the full probability distribution of goal differences.

## Numeric examples

```json
[
  {
    "setup": "Consider a match where Team 1 (Home) is expected to score $\\lambda_1 = 1.5$ goals and Team 2 (Away) is expected to score $\\lambda_2 = 1.0$ goals. We want to calculate the probability of a draw ($k=0$).",
    "steps": "1. Calculate $2\\sqrt{\\lambda_1 \\lambda_2} = 2\\sqrt{1.5 \\times 1.0} = 2\\sqrt{1.5} \\approx 2.44949$. \\\\ 2. Find $I_0(2.44949)$. Using a Bessel function calculator or library, $I_0(2.44949) \\approx 3.0103$. \\\\ 3. Calculate $e^{-(\\lambda_1 + \\lambda_2)} = e^{-(1.5 + 1.0)} = e^{-2.5} \\approx 0.082085$. \\\\ 4. Calculate $(\\lambda_1/\\lambda_2)^{k/2} = (1.5/1.0)^{0/2} = 1.5^0 = 1$. \\\\ 5. Substitute into the formula: $P(X=0) = e^{-2.5} \\times 1 \\times I_0(2.44949) \\approx 0.082085 \\times 1 \\times 3.0103 \\approx 0.2471$.",
    "expected": "The probability of a draw is approximately 0.2471 or 24.71%."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Skellam Distribution", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "I.G. Gumbel", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://en.wikipedia.org/wiki/Skellam_distribution", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Football Match Results", "doi": "", "status": "pending_verification"}
- {"title": "R. Karlis, I. Ntzoufras", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s00180-005-0001-1", "doi": "10.1007/s00180-005-0001-1", "status": "pending_verification"}
- {"title": "J. G. Skellam", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2332129", "doi": "10.2307/2332129", "status": "pending_verification"}
- {"title": "https://www.jstor.org/stable/2332129", "doi": "", "status": "pending_verification"}
- {"title": "Probability distributions for football scores", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M. J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/0377-2217(82)90173-1", "doi": "10.1016/0377-2217(82)90173-1", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{P}(X=k) = e^{-(\\lambda_1 + \\lambda_2)} \\left( \\frac{\\lambda_1}{\\lambda_2} \\right)^{k/2} I_{|k|}(2\\sqrt{\\lambda_1 \\lambda_2})",
    "formula_name": "Skellam Distribution"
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
      "qwen/qwen3.7-flash": "p(x=k)=e^{-(lambda_1+lambda_2)}(frac{lambda_1}{lambda_2})^{k/2}i_{|k|}(2\\sqrt{lambda_1lambda_2})",
      "google/gemini-2.5-flash": "\\text{p}(x=k)=e^{-(lambda_1+lambda_2)}(frac{lambda_1}{lambda_2})^{k/2}i_{|k|}(2\\sqrt{lambda_1lambda_2})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "i_{|k|}",
        "k",
        "lambda_1",
        "lambda_2"
      ],
      "google/gemini-2.5-flash": [
        "$i_{|k|}(x)$",
        "$k$",
        "$lambda_1$",
        "$lambda_2$",
        "$x$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s00180-005-0001-1",
        "authors",
        "doi",
        "https://en.wikipedia.org/wiki/skellam_distribution",
        "https://link.springer.com/article/10.1007/s00180-005-0001-1",
        "i.g.gumbel",
        "r.karlisi.ntzoufras",
        "statisticalmodelsforfootballmatchresults",
        "theskellamdistribution",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1016/0377-2217(82)90173-1",
        "10.2307/2332129",
        "authors",
        "doi",
        "https://doi.org/10.1016/0377-2217(82)90173-1",
        "https://www.jstor.org/stable/2332129",
        "j.g.skellam",
        "maherm.j.",
        "probabilitydistributionsforfootballscores",
        "theskellamdistribution",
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
      "qwen/qwen3.7-flash": "P(K=1) \\approx 0.157",
      "google/gemini-2.5-flash": "The probability of a draw is approximately 0.2471 or 24.71%."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

