# 113 — Schedule Strength Index (SSI) — weighted-opponent-rating aggregate

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle SSI_i = \frac{1}{W_i}\sum_{m\in M_i} w_{i,m} \; R^{adj}_{o(m)} \\[6pt]
\text{where } R^{adj}_{o} = \alpha R_o + (1-\alpha)\overline{R}_{league},
$$

## Derivation

Goal: produce a scalar index SSI_i for team i that summarizes difficulty of its schedule M_i (set of matches), weighting opponents by match importance and adjusting opponent ratings toward league mean to reduce noise.

1) Start with opponent base rating R_o (e.g., Elo, Glicko2 conservative mean, or season-aggregated strength). For each match m (opponent o(m)) assign a match weight w_{i,m} \ge 0 reflecting importance (home/away, playoff, tournament stage, rest days, travel cost). Normalize total weight W_i = \sum_{m\in M_i} w_{i,m}. Then define a weighted average of adjusted opponent ratings:

\displaystyle SSI_i = \frac{1}{W_i}\sum_{m\in M_i} w_{i,m} R^{adj}_{o(m)}.

2) Adjustment R^{adj}_o = \alpha R_o + (1-\alpha)\overline{R}_{league} is a shrinkage estimator (James–Stein idea) to pull extreme opponent ratings toward league mean when sample sizes are small. \alpha\in[0,1] controls shrinkage. If opponent ratings have known standard error s_o, set \alpha = \frac{\tau^2}{\tau^2 + s_o^2} with \tau^2 the between-opponent variance; derivation:

Given noisy estimate R_o = \theta_o + \epsilon_o, E[\epsilon_o]=0, Var(\epsilon_o)=s_o^2. Empirical Bayes posterior mean with prior N(\overline{R}_{league},\tau^2) gives posterior mean: E[\theta_o|R_o] = \frac{\tau^2}{\tau^2 + s_o^2} R_o + \frac{s_o^2}{\tau^2 + s_o^2}\overline{R}_{league}; so set \alpha=\frac{\tau^2}{\tau^2 + s_o^2}.

3) If match weights include home-field effect h_{i,m} multiply: w_{i,m} = w^{base}_{m} \times f_{home}(home_{i,m}) where f_{home}(1)=1, f_{home}(-1)=\rho>1 if opponent suffers home advantage. Alternatively incorporate additive home-field shift to R^{adj}_{o} : R^{adj}_{o,eff} = R^{adj}_o + \delta\cdot home_{i,m}.

4) To allow schedule strength variance by time, allow time decay on opponent rating: R_o(t_m) = R_o(t_0) e^{-\lambda (t_m-t_0)} + ... or use Elo that is time-indexed. Then use the same weighted sum.

This yields the full mathematical form above.

Complete equation combining these aspects:
\displaystyle SSI_i = \frac{1}{W_i}\sum_{m\in M_i} w^{base}_{m}\, f_{home}(home_{i,m})\left[\alpha_o R_o(t_m)+ (1-\alpha_o)\overline{R}_{league} + \delta\,home_{i,m}\right],
\\ W_i=\sum_{m\in M_i} w^{base}_{m}\, f_{home}(home_{i,m)},\quad \alpha_o=\frac{\tau^2}{\tau^2+s_o^2}.

## Variables

```json
[
  {
    "name": "SSI_i",
    "meaning": "Schedule Strength Index of team i",
    "unit": "rating units (same as R)"
  },
  {
    "name": "M_i",
    "meaning": "set of matches played or scheduled by team i",
    "unit": "count"
  },
  {
    "name": "m",
    "meaning": "index of a single match in M_i",
    "unit": "index"
  },
  {
    "name": "w_{i,m}",
    "meaning": "weight of match m for team i (importance, travel, rest)",
    "unit": "dimensionless positive"
  },
  {
    "name": "W_i",
    "meaning": "sum of weights for team i: \\sum_m w_{i,m}",
    "unit": "dimensionless"
  },
  {
    "name": "R_o",
    "meaning": "base rating of opponent o (pre-match rating)",
    "unit": "rating units"
  },
  {
    "name": "R^{adj}_o",
    "meaning": "shrunken/adjusted opponent rating toward league mean",
    "unit": "rating units"
  },
  {
    "name": "\\overline{R}_{league}",
    "meaning": "league average team rating",
    "unit": "rating units"
  },
  {
    "name": "\\alpha,\\alpha_o",
    "meaning": "shrinkage coefficient in [0,1] (can vary per opponent)",
    "unit": "dimensionless"
  },
  {
    "name": "s_o",
    "meaning": "standard error of opponent rating estimate",
    "unit": "rating units"
  },
  {
    "name": "\\tau",
    "meaning": "between-opponent SD of true ratings used in empirical Bayes",
    "unit": "rating units"
  },
  {
    "name": "home_{i,m}",
    "meaning": "home indicator for team i in match m: +1 home, -1 away, 0 neutral",
    "unit": "unitless"
  },
  {
    "name": "f_{home}(.)",
    "meaning": "home weighting factor affecting match importance",
    "unit": "dimensionless"
  },
  {
    "name": "\\delta",
    "meaning": "additive home-field rating shift applied to opponent",
    "unit": "rating units"
  },
  {
    "name": "t_m",
    "meaning": "date/time of match m",
    "unit": "days since epoch"
  },
  {
    "name": "\\lambda",
    "meaning": "time-decay rate for ratings",
    "unit": "day^{-1}"
  }
]
```

## Theoretical algorithm

- 1. Collect match list M_i for team i with dates, opponents o(m), home indicator, and match types.
- 2. Obtain base opponent ratings R_o(t_m) evaluated at match times and their standard errors s_o (from Elo, Glicko2, or other rating system).
- 3. Estimate league mean \overline{R}_{league} and between-opponent variance \tau^2 (method-of-moments or hierarchical model).
- 4. Compute shrinkage coefficient \alpha_o = \tau^2/(\tau^2 + s_o^2) for each opponent o or use fixed \alpha tuned by cross-validation.
- 5. Define base match weights w^{base}_m and home weighting f_{home}(home_{i,m}), and compute w_{i,m} = w^{base}_m f_{home}(home_{i,m}).
- 6. If desired apply time decay: R_o(t_m) := R_o(t_m) e^{-\lambda (t_{now}-t_m)} or use time-indexed rating value.
- 7. Compute adjusted opponent rating R^{adj}_{o(m)} = \alpha_o R_o(t_m) + (1-\alpha_o)\overline{R}_{league} + \delta\,home_{i,m} (if additive home shift used).
- 8. Sum weighted adjusted ratings and normalize: SSI_i = (1/W_i) \sum_m w_{i,m} R^{adj}_{o(m)}.
- 9. (Optional) Compute variance of SSI_i: Var(SSI_i) = (1/W_i^2) \sum_m w_{i,m}^2 \alpha_o^2 s_o^2, using independence approximation.
- 10. Use SSI_i for comparisons, and propagate uncertainty where needed.

## Numeric examples

```json
[
  {
    "setup": "Team i has 4 upcoming matches vs opponents A,B,C,D. Base ratings (Elo) at match times: R_A=1600 (s_A=30), R_B=1500 (s_B=50), R_C=1700 (s_C=20), R_D=1400 (s_D=100). League mean \\overline{R}=1550. Base weights w^{base} all =1. Home indicator: A home(+1), B away(-1), C neutral(0), D away(-1). Home additive \\delta=100 Elo. Estimate \\tau^2 = (200)^2 => \\tau=200.",
    "steps": "Compute \\alpha_A=200^2/(200^2+30^2)=40000/40900=0.978, \\alpha_B=40000/(40000+2500)=0.941, \\alpha_C=40000/(40000+400)=0.990, \\alpha_D=40000/(40000+10000)=0.800.\nR^{adj}_A=0.978*1600+(1-0.978)*1550 + \\delta*home=0.978*1600+0.022*1550+100=1564.8+34.1+100=1698.9 approx.\nR^{adj}_B=0.941*1500+0.059*1550+(-100)=1411.5+91.5-100=1403.0.\nR^{adj}_C=0.99*1700+0.01*1550+0=1683+15.5=1698.5.\nR^{adj}_D=0.8*1400+0.2*1550-100=1120+310-100=1330.\nW_i=4. SSI_i=(1698.9+1403.0+1698.5+1330)/4= (6130.4)/4=1532.6 Elo.",
    "expected": "SSI_i ≈ 1533 Elo: slightly below league mean 1550, indicating somewhat easier upcoming schedule due to matches vs below-average opponents and away penalties."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A method for ranking populations", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Bradley RA, Terry ME", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/aoms/1177729029", "doi": "10.1214/aoms/1177729029", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The rating of chessplayers past and present", "doi": "", "status": "pending_verification"}
- {"title": "Elo AR", "doi": "", "status": "pending_verification"}
- {"title": "https://en.wikipedia.org/wiki/Elo_rating_system#History", "doi": "", "status": "pending_verification"}
- {"title": "The Mathematics of Ranking: PageRank and Related Applications", "authors": "L. Page et al.", "year": 1999, "doi": "10.1145/336551.336581", "url": "https://doi.org/10.1145/336551.336581", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Glickman, M. E. (1999). Parameter estimation in large dynamic paired comparison experiments.", "authors": "M. E. Glickman", "year": 1999, "doi": "10.1007/978-1-4757-3342-7_12", "url": "https://doi.org/10.1007/978-1-4757-3342-7_12", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "An empirical Bayes approach to estimating the success probability in sports betting", "authors": "Efron, B., Morris, C.", "year": 1977, "doi": "10.1214/aos/1176343969", "url": "https://doi.org/10.1214/aos/1176343969", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "The Elo rating system: a critical analysis", "authors": "R. J. David", "year": 2013, "doi": "10.1080/17461391.2012.748645", "url": "https://doi.org/10.1080/17461391.2012.748645", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle SSI_i = \\frac{1}{W_i}\\sum_{m\\in M_i} w_{i,m} \\; R^{adj}_{o(m)} \\\\[6pt]\n\\text{where } R^{adj}_{o} = \\alpha R_o + (1-\\alpha)\\overline{R}_{league},",
    "formula_name": "Schedule Strength Index (SSI) — weighted-opponent-rating aggregate"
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
      "qwen/qwen3.7-flash": "ss_i^{(t)}=frac{1}{k}sum_{j\\in\\mathcal{o}_i}sigma(r_j^{(t)}-r_i^{(t)})\\quadsigma(x)=frac{1}{1+e^{-x/400}}",
      "openai/gpt-5-mini": "\\displaystylessi_i=frac{1}{w_i}sum_{m\\inm_i}w_{im}\\r^{adj}_{o(m)}\\\\[6pt]\\text{where}r^{adj}_{o}=\\alphar_o+(1-\\alpha)\\overline{r}_{league}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathcal{o}_i",
        "k",
        "r_i",
        "r_j",
        "ss_i"
      ],
      "openai/gpt-5-mini": [
        "\\alpha\\alpha_o",
        "\\delta",
        "\\overline{r}_{league}",
        "\\tau",
        "f_{home}(.)",
        "home_{im}",
        "lambda",
        "m",
        "m_i",
        "r^{adj}_o",
        "r_o",
        "s_o",
        "ssi_i",
        "t_m",
        "w_i",
        "w_{im}"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1214/aoms/1177729029",
        "amethodforrankingpopulations",
        "authors",
        "bradleyraterryme",
        "doi",
        "eloar",
        "https://doi.org/10.1214/aoms/1177729029",
        "https://en.wikipedia.org/wiki/elo_rating_system#history",
        "theratingofchessplayerspastandpresent",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-1-4757-3342-7_12",
        "10.1080/17461391.2012.748645",
        "10.1145/336551.336581",
        "10.1214/aos/1176343969"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Schedule strength SS_A = 0.500. Team A faces an average-strength schedule.",
      "openai/gpt-5-mini": "SSI_i ≈ 1533 Elo: slightly below league mean 1550, indicating somewhat easier upcoming schedule due to matches vs below-average opponents and away penalties."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

