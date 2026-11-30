# 69 — Bayesian Live Updating

- Family: `MATH_CALCULATION`
- Category: Modelli bayesiani e previsione temporale
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\begin{aligned} P(H|E) &= \frac{P(E|H) P(H)}{P(E)} \\ P(E) &= \sum_{H'} P(E|H') P(H') \end{aligned}
$$

## Derivation

Bayesian Live Updating is a direct application of Bayes' Theorem, which describes the probability of an event, based on prior knowledge of conditions that might be related to the event. The theorem is fundamental to statistical inference and is particularly powerful for updating beliefs as new evidence becomes available.

Let $H$ be a hypothesis (e.g., a specific outcome in a sports match, or the true skill level of a team). Let $E$ be the new evidence or observation (e.g., a goal scored, a red card, a change in possession statistics).

1.  **Definition of Conditional Probability:** The probability of $H$ given $E$ is $P(H|E)$. The probability of $E$ given $H$ is $P(E|H)$.
2.  **Joint Probability:** The joint probability of $H$ and $E$ can be expressed in two ways:
    $P(H \cap E) = P(H|E) P(E)$ (Probability of $H$ and $E$ occurring is the probability of $H$ given $E$ times the probability of $E$)
    $P(H \cap E) = P(E|H) P(H)$ (Probability of $H$ and $E$ occurring is the probability of $E$ given $H$ times the probability of $H$)
3.  **Equating Joint Probabilities:** Since both expressions represent the same joint probability, we can equate them:
    $P(H|E) P(E) = P(E|H) P(H)$
4.  **Rearranging for Posterior Probability:** To find the probability of the hypothesis given the evidence, $P(H|E)$, we divide by $P(E)$:
    $P(H|E) = \frac{P(E|H) P(H)}{P(E)}$
5.  **Total Probability Rule for $P(E)$:** The term $P(E)$ in the denominator is the marginal probability of the evidence. It acts as a normalizing constant, ensuring that the posterior probabilities sum to 1. It can be calculated by summing over all possible mutually exclusive and exhaustive hypotheses $H'$:
    $P(E) = \sum_{H'} P(E|H') P(H')$ 
    This ensures that the posterior distribution is a valid probability distribution. In a live updating context, $P(H)$ represents the prior belief about the hypothesis before the new evidence $E$ is observed. $P(E|H)$ is the likelihood of observing the evidence $E$ if the hypothesis $H$ is true. $P(H|E)$ is the posterior belief about the hypothesis after observing $E$. The process is iterative: the posterior from one update becomes the prior for the next update.

## Variables

```json
[
  {
    "name": "$P(H|E)$",
    "meaning": "Posterior probability of hypothesis $H$ given evidence $E$",
    "unit": "dimensionless"
  },
  {
    "name": "$P(E|H)$",
    "meaning": "Likelihood of observing evidence $E$ given hypothesis $H$",
    "unit": "dimensionless"
  },
  {
    "name": "$P(H)$",
    "meaning": "Prior probability of hypothesis $H$ before observing evidence $E$",
    "unit": "dimensionless"
  },
  {
    "name": "$P(E)$",
    "meaning": "Marginal probability of evidence $E$",
    "unit": "dimensionless"
  },
  {
    "name": "$H$",
    "meaning": "A specific hypothesis (e.g., Team A wins, Score is 1-0)",
    "unit": "N/A"
  },
  {
    "name": "$E$",
    "meaning": "New evidence or observation (e.g., a goal, a red card, a shot on target)",
    "unit": "N/A"
  },
  {
    "name": "$H'$",
    "meaning": "An alternative hypothesis in the set of all possible hypotheses",
    "unit": "N/A"
  }
]
```

## Theoretical algorithm

- 1. **Define the Hypothesis Space:** Identify all possible hypotheses $H_1, H_2, \dots, H_N$ that are mutually exclusive and exhaustive (e.g., all possible final scores, or all possible outcomes like Home Win, Draw, Away Win).
- 2. **Establish Initial Prior Probabilities:** Assign a prior probability $P(H_i)$ to each hypothesis $H_i$. This can come from pre-match models, historical data, or expert opinion. Ensure $\sum_{i=1}^N P(H_i) = 1$.
- 3. **Define Likelihood Functions:** For each possible piece of evidence $E$ that might be observed (e.g., a goal, a red card), define the likelihood $P(E|H_i)$ for each hypothesis $H_i$. This requires a model of how evidence manifests under different hypotheses.
- 4. **Observe New Evidence:** Wait for a new piece of evidence $E_{new}$ to occur during the event.
- 5. **Calculate Marginal Probability of Evidence:** Compute $P(E_{new}) = \sum_{i=1}^N P(E_{new}|H_i) P(H_i)$. This normalizes the posterior probabilities.
- 6. **Update Posterior Probabilities:** For each hypothesis $H_i$, calculate the new posterior probability using Bayes' Theorem: $P(H_i|E_{new}) = \frac{P(E_{new}|H_i) P(H_i)}{P(E_{new})}$.
- 7. **Set New Priors:** The newly calculated posterior probabilities $P(H_i|E_{new})$ become the new prior probabilities for the next iteration: $P_{new}(H_i) = P(H_i|E_{new})$.
- 8. **Repeat:** Go back to step 4 and continue observing new evidence and updating probabilities until the event concludes or no further updates are desired.

## Numeric examples

```json
[
  {
    "setup": "Consider a simplified scenario for a football match outcome (Home Win, Draw, Away Win). Pre-match probabilities (priors) are: $P(H_{HW}) = 0.5$, $P(H_{D}) = 0.3$, $P(H_{AW}) = 0.2$. A goal is scored by the Home team. We need to update the probabilities. Assume the following likelihoods for a Home team goal (E_G_H) given each outcome:\n$P(E_{G_H}|H_{HW}) = 0.6$ (More likely for Home to win if they score)\n$P(E_{G_H}|H_{D}) = 0.3$ (Less likely for a draw if Home scores, but still possible)\n$P(E_{G_H}|H_{AW}) = 0.1$ (Least likely for Away to win if Home scores)",
    "steps": "1. **Calculate $P(E_{G_H})$:**\n   $P(E_{G_H}) = P(E_{G_H}|H_{HW})P(H_{HW}) + P(E_{G_H}|H_{D})P(H_{D}) + P(E_{G_H}|H_{AW})P(H_{AW})$\n   $P(E_{G_H}) = (0.6 \\times 0.5) + (0.3 \\times 0.3) + (0.1 \\times 0.2)$\n   $P(E_{G_H}) = 0.30 + 0.09 + 0.02 = 0.41$\n\n2. **Update Posterior Probabilities:**\n   $P(H_{HW}|E_{G_H}) = \\frac{P(E_{G_H}|H_{HW})P(H_{HW})}{P(E_{G_H})} = \\frac{0.6 \\times 0.5}{0.41} = \\frac{0.30}{0.41} \\approx 0.7317$\n   $P(H_{D}|E_{G_H}) = \\frac{P(E_{G_H}|H_{D})P(H_{D})}{P(E_{G_H})} = \\frac{0.3 \\times 0.3}{0.41} = \\frac{0.09}{0.41} \\approx 0.2195$\n   $P(H_{AW}|E_{G_H}) = \\frac{P(E_{G_H}|H_{AW})P(H_{AW})}{P(E_{G_H})} = \\frac{0.1 \\times 0.2}{0.41} = \\frac{0.02}{0.41} \\approx 0.0488$",
    "expected": "The updated probabilities (posteriors) are approximately:\n$P(H_{HW}|E_{G_H}) \\approx 0.7317$\n$P(H_{D}|E_{G_H}) \\approx 0.2195$\n$P(H_{AW}|E_{G_H}) \\approx 0.0488$\n(Summing to $0.7317 + 0.2195 + 0.0488 = 1.0000$)\nAs expected, the probability of a Home Win significantly increased after the Home team scored a goal, while the probabilities of a Draw and Away Win decreased."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Sequential Monte Carlo Methods in Practice", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Doucet, A., De Freitas, N., & Gordon, N.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-0149-9", "doi": "10.1007/978-1-4612-0149-9", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Dynamic Bayesian Networks", "doi": "", "status": "pending_verification"}
- {"title": "Koller, D., & Friedman, N.", "doi": "", "status": "pending_verification"}
- {"title": "10.1515/9783110219656", "doi": "10.1515/9783110219656", "status": "pending_verification"}
- {"title": "https://dbbn.org/", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/b16018", "doi": "10.1201/b16018", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781439840955", "doi": "", "status": "pending_verification"}
- {"title": "Probability Theory: The Logic of Science", "doi": "", "status": "pending_verification"}
- {"title": "Jaynes, E. T.", "doi": "", "status": "pending_verification"}
- {"title": "https://bayes.wustl.edu/etj/prob/book.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Inference for Sports Betting", "doi": "", "status": "pending_verification"}
- {"title": "Rue, H., & Held, L.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/0-387-28322-6_1", "doi": "10.1007/0-387-28322-6_1", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned} P(H|E) &= \\frac{P(E|H) P(H)}{P(E)} \\\\ P(E) &= \\sum_{H'} P(E|H') P(H') \\end{aligned}",
    "formula_name": "Bayesian Live Updating"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}\\theta_0&\\simp(\\theta)\\quad\\text{(prior)}\\\\p(\\theta|d_t)&=frac{p(d_t|\\theta)p(\\theta|d_{t-1})}{p(d_t)}\\\\p(\\theta|d_t)&\\propto[\\prod_{i=1}^tp(x_i|\\theta)]p(\\theta)\\\\\\text{liveadjustment:}&\\theta_t=\\text{mode}(p(\\theta|d_t))\\quad\\text{or}\\quade[\\theta_t|d_t]\\\\\\text{covarianceupdate:}&sigma_t\\approx(-\\nabla^2\\logp(\\theta|d_t))^{-1}\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}p(h|e)&=frac{p(e|h)p(h)}{p(e)}\\\\p(e)&=sum_{h'}p(e|h')p(h')\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d_t",
        "sigma_t",
        "x_t",
        "θ"
      ],
      "google/gemini-2.5-flash": [
        "$e$",
        "$h$",
        "$h'$",
        "$p(e)$",
        "$p(e|h)$",
        "$p(h)$",
        "$p(h|e)$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4612-0149-9",
        "10.1515/9783110219656",
        "authors",
        "doi",
        "douceta.defreitasn.&gordonn.",
        "dynamicbayesiannetworks",
        "https://dbbn.org/",
        "https://link.springer.com/book/10.1007/978-1-4612-0149-9",
        "kollerd.&friedmann.",
        "sequentialmontecarlomethodsinpractice",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/0-387-28322-6_1",
        "10.1201/b16018",
        "authors",
        "bayesiandataanalysis",
        "bayesianinferenceforsportsbetting",
        "doi",
        "gelmana.carlinj.b.sternh.s.dunsond.b.vehtaria.&rubind.b.",
        "https://bayes.wustl.edu/etj/prob/book.pdf",
        "https://link.springer.com/chapter/10.1007/0-387-28322-6_1",
        "https://www.taylorfrancis.com/books/9781439840955",
        "jaynese.t.",
        "probabilitytheory:thelogicofscience",
        "rueh.&heldl.",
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
      "qwen/qwen3.7-flash": "Posterior mean shifts towards 1. Variance decreases. In live soccer, a goal increases the expected total goals for the remainder of the match.",
      "google/gemini-2.5-flash": "The updated probabilities (posteriors) are approximately:\n$P(H_{HW}|E_{G_H}) \\approx 0.7317$\n$P(H_{D}|E_{G_H}) \\approx 0.2195$\n$P(H_{AW}|E_{G_H}) \\approx 0.0488$\n(Summing to $0.7317 + 0.2195 + 0.0488 = 1.0000$)\nAs expected, the probability of a Home Win significantly increased after the Home team scored a goal, while the probabilities of a Draw and Away Win decreased."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

