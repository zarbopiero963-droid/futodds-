# 196 — Over/Under Poisson–Skellam Goal-Count Model with Market-Implied Calibration

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }G_H\sim\mathrm{Pois}(\lambda_H),\;G_A\sim\mathrm{Pois}(\lambda_A),\;\text{independent}.\\
P(\text{Total goals} = k) = \sum_{i=0}^k \frac{e^{-\lambda_H}\lambda_H^{i}}{i!}\cdot\frac{e^{-\lambda_A}\lambda_A^{k-i}}{(k-i)!}.\\
\text{Equivalently, }T=G_H+G_A\sim \mathrm{Pois}(\lambda_H+\lambda_A).\\
P(\text{Over }s) = 1 - \sum_{k=0}^{\lfloor s\rfloor} e^{-(\lambda_H+\lambda_A)}\frac{(\lambda_H+\lambda_A)^k}{k!}.\\
\text{Odds-adjusted market-calibration: solve }\lambda_H,\lambda_A\text{ s.t. implied }P_{mkt}(\text{Over }s)=\frac{P(\text{Over }s)}{1-\kappa},\\
\text{where }\kappa\text{ is the assumed market vigorish.}

$$

## Derivation

1. Assume independent Poisson processes for each team:\\
\qquad G_H\sim\mathrm{Pois}(\lambda_H),\;G_A\sim\mathrm{Pois}(\lambda_A).\\
2. Independence implies sum is Poisson:\\
\qquad T=G_H+G_A\sim\mathrm{Pois}(\lambda_T),\;\lambda_T=\lambda_H+\lambda_A.\\
3. Therefore marginal distribution for total goals k:\\
\qquad P(T=k)=e^{-\lambda_T}\frac{\lambda_T^k}{k!}.\\
4. Over/Under s (real half-goal allowed):\\
\qquad P(Over\ s)=P(T> s)=1-\sum_{k=0}^{\lfloor s\rfloor}e^{-\lambda_T}\frac{\lambda_T^k}{k!}.\\
5. Market calibration: given bookmaker market odds for Over s, convert to implied probability \hat p_{mkt}. Accounting for vig (overround) assume bookmaker probability sums scaled by (1-\kappa). If \hat p_{mkt} is the raw implied (1/odds), model-corrected target is p^*=\hat p_{mkt}/(1-\kappa). Solve for \lambda_T via inverse CDF:\\
\qquad \lambda_T^* = \arg\min_{\lambda>0} \left| 1-\sum_{k=0}^{\lfloor s\rfloor}e^{-\lambda}\frac{\lambda^k}{k!} - p^*\right|.\\
6. If additional information on attack/defence yields separate rates, decompose \lambda_T into (\lambda_H,\lambda_A) by using another market (e.g., correct score or team-specific goal markets) or pre-match strength priors (see hierarchical priors below).

## Variables

```json
[
  {
    "name": "G_H",
    "meaning": "number of goals scored by the home team",
    "unit": "goals (count)"
  },
  {
    "name": "G_A",
    "meaning": "number of goals scored by the away team",
    "unit": "goals (count)"
  },
  {
    "name": "T",
    "meaning": "total goals in the match",
    "unit": "goals (count)"
  },
  {
    "name": "\\lambda_H",
    "meaning": "expected goals (mean) for home team over 90 min",
    "unit": "goals/match"
  },
  {
    "name": "\\lambda_A",
    "meaning": "expected goals for away team over 90 min",
    "unit": "goals/match"
  },
  {
    "name": "\\lambda_T",
    "meaning": "total expected goals = \\lambda_H+\\lambda_A",
    "unit": "goals/match"
  },
  {
    "name": "s",
    "meaning": "line (threshold) for Over/Under market (e.g., 2.5)",
    "unit": "goals"
  },
  {
    "name": "\\kappa",
    "meaning": "market vigorish/overround fraction assumed allocated to win/loss",
    "unit": "unitless fraction"
  },
  {
    "name": "\\hat p_{mkt}",
    "meaning": "raw market-implied probability for Over s (1/decimal_odds)",
    "unit": "probability"
  },
  {
    "name": "p^*",
    "meaning": "vig-corrected target probability",
    "unit": "probability"
  }
]
```

## Theoretical algorithm

- 1. Collect pre-match data: market odds for Over s, ancillary markets (correct score, team totals) if available; estimate market overround \kappa.
- 2. Convert raw market odds for Over s to implied probability \hat p_{mkt}=1/odds (decimal).
- 3. Adjust for vig: set p^*=\hat p_{mkt}/(1-\kappa). If multiple outcomes used for calibration, perform normalization across outcomes.
- 4. Solve for total expected goals \lambda_T^* satisfying P_{Pois(\lambda_T^*)}(T> s)=p^* via numerical root-finding on the Poisson CDF (monotone in \lambda).
- 5. If only total model required, set \lambda_H + \lambda_A = \lambda_T^*. If team-level rates needed, use auxiliary market data or pre-match team strength priors to apportion \lambda_T^* into \lambda_H and \lambda_A (e.g., via maximum a posteriori with Gamma priors).
- 6. Compute model probability for over: P(Over s)=1-\sum_{k=0}^{\lfloor s\rfloor}e^{-\lambda_T}\lambda_T^k/k!. Convert back to fair odds = 1/P(Over s).
- 7. For live application, update \lambda parameters in-play using time-decay or in-play event counts (see edge cases).

## Numeric examples

```json
[
  {
    "setup": "Market offers Over 2.5 at decimal odds 1.80. Assume estimated overround \\kappa=0.05.",
    "steps": "1) \\hat p_{mkt}=1/1.80=0.5556. 2) p^*=0.5556/(1-0.05)=0.5849. 3) Solve for \\lambda_T in 1-\\sum_{k=0}^2 e^{-\\lambda}\\lambda^k/k!=0.5849. Compute left CDF F(2;\\lambda)=e^{-\\lambda}(1+\\lambda+\\lambda^2/2). We need 1-F(2;\\lambda)=0.5849 so F(2;\\lambda)=0.4151. By trial: \\lambda=2.7 gives F= e^{-2.7}(1+2.7+3.645)=e^{-2.7}(7.345)≈0.0669*7.345=0.491 (too big). Try \\lambda=3.4: e^{-3.4}=0.0339*(1+3.4+5.78=10.18)=0.345 (too small). Interpolate gives \\lambda_T^*≈3.1 where F≈0.415. So \\lambda_T^*≈3.10 goals/match. 4) Fair probability recomputed: P(Over2.5)=1-F(2;3.10)≈0.585, fair odds≈1/0.585≈1.71.",
    "expected": "Estimated total expected goals \\lambda_T≈3.10. Model fair decimal odds for Over2.5 ≈1.71."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "On the use of the Poisson distribution to model football scores", "authors": "Maher, M.J.", "year": 1982, "doi": "10.1016/0167-9473(82)90055-2", "url": "https://doi.org/10.1016/0167-9473(82)90055-2", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A bivariate Poisson model for analysing association between counts", "authors": "Holgate, P.", "year": 1964, "doi": "", "url": "https://www.jstor.org/stable/2332678 (Holgate original paper reference)", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "Modeling the number of goals in football matches", "authors": "Karlis, D. and Ntzoufras, I.", "year": 2003, "doi": "10.1007/s11222-003-3168-3", "url": "https://doi.org/10.1007/s11222-003-3168-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }G_H\\sim\\mathrm{Pois}(\\lambda_H),\\;G_A\\sim\\mathrm{Pois}(\\lambda_A),\\;\\text{independent}.\\\\\nP(\\text{Total goals} = k) = \\sum_{i=0}^k \\frac{e^{-\\lambda_H}\\lambda_H^{i}}{i!}\\cdot\\frac{e^{-\\lambda_A}\\lambda_A^{k-i}}{(k-i)!}.\\\\\n\\text{Equivalently, }T=G_H+G_A\\sim \\mathrm{Pois}(\\lambda_H+\\lambda_A).\\\\\nP(\\text{Over }s) = 1 - \\sum_{k=0}^{\\lfloor s\\rfloor} e^{-(\\lambda_H+\\lambda_A)}\\frac{(\\lambda_H+\\lambda_A)^k}{k!}.\\\\\n\\text{Odds-adjusted market-calibration: solve }\\lambda_H,\\lambda_A\\text{ s.t. implied }P_{mkt}(\\text{Over }s)=\\frac{P(\\text{Over }s)}{1-\\kappa},\\\\\n\\text{where }\\kappa\\text{ is the assumed market vigorish.}\n",
    "formula_name": "Over/Under Poisson–Skellam Goal-Count Model with Market-Implied Calibration"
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
      "qwen/qwen3.7-flash": "p(s>k)=sum_{i=0}^{\\infty}sum_{j=0}^{\\infty}\\mathbb{i}(i+j>k)f(ijlambda_1lambda_2lambda_{12})\\quadp(s\\lek)=1-p(s>k)",
      "openai/gpt-5-mini": "\\text{let}g_h\\sim\\mathrm{pois}(lambda_h)\\g_a\\sim\\mathrm{pois}(lambda_a)\\\\text{independent}.\\\\p(\\text{totalgoals}=k)=sum_{i=0}^kfrac{e^{-lambda_h}lambda_h^{i}}{i!}\\cdotfrac{e^{-lambda_a}lambda_a^{k-i}}{(k-i)!}.\\\\\\text{equivalently}t=g_h+g_a\\sim\\mathrm{pois}(lambda_h+lambda_a).\\\\p(\\text{over}s)=1-sum_{k=0}^{\\lfloors\\rfloor}e^{-(lambda_h+lambda_a)}frac{(lambda_h+lambda_a)^k}{k!}.\\\\\\text{odds-adjustedmarket-calibration:solve}lambda_hlambda_a\\text{s.t.implied}p_{mkt}(\\text{over}s)=frac{p(\\text{over}s)}{1-\\kappa}\\\\\\text{where}\\kappa\\text{istheassumedmarketvigorish.}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "k",
        "lambda_1lambda_2",
        "lambda_{12}",
        "s"
      ],
      "openai/gpt-5-mini": [
        "\\hatp_{mkt}",
        "\\kappa",
        "g_a",
        "g_h",
        "lambda_a",
        "lambda_h",
        "lambda_t",
        "p^*",
        "s",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [],
      "openai/gpt-5-mini": [
        "10.1007/s11222-003-3168-3",
        "10.1016/0167-9473(82)90055-2",
        "abivariatepoissonmodelforanalysingassociationbetweencounts"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "P(O>2.5)=0.452, P",
      "openai/gpt-5-mini": "Estimated total expected goals \\lambda_T≈3.10. Model fair decimal odds for Over2.5 ≈1.71."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

