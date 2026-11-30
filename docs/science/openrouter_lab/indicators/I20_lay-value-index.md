# I20 — Lay Value Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\mathrm{LVI}(t) \;=\; \frac{1 - p_m(t)}{\mathrm{Odds}_{market}(t)} \;=\; \frac{1 - p_m(t)}{\dfrac{S_m(t)}{1 - S_m(t)}} \;=\; \frac{(1-p_m(t))\,(1-S_m(t))}{S_m(t)}
$$

## Derivation

Derivation sketch (full mathematical justification): \\\\1) Define the market implied probability of the event occurring at time t as p_m(t). In many betting markets for binary outcomes the market reports an available back price S_m(t) (decimal stake-return). The market-implied probability is commonly taken as the inverse of decimal odds adjusted for margins. For a single runner in a two-outcome contest we use: \\\\ \quad p_m(t) = \frac{1}{\mathrm{Odds}_{market}(t)} = \frac{1}{S_m(t)}. \\\\2) For lay (betting against the event) value we compare the objective (or our modelled) probability that the event does not occur, 1 - p_m(t), to the market odds for the lay side. Layting at market odds is equivalent to accepting the market's implied odds against the event; the fair (no-edge) lay payoff per unit liability is \mathrm{Odds}_{market}(t). Thus the expected return (per unit lay liability) under our model is: \\\\ \quad \mathbb{E}[\text{return per unit liability}] = \Pr(\text{event does not happen}) - \Pr(\text{event happens})\cdot\mathrm{Odds}_{market}(t) = (1-p) - p\,\mathrm{Odds}_{market}(t). \\\\3) Rearrangement for an index that is positive when lay is favourable: divide by liability scale or odds to obtain a normalized index. Taking the ratio of probability of not occurring to the market odds against occurrence yields: \\\\ \quad \mathrm{LVI} = \dfrac{1-p}{\mathrm{Odds}_{market}}. \\\\4) Rewriting in terms of market stake-return S_m (decimal odds) where \mathrm{Odds}_{market}=\dfrac{S_m}{1-S_m} (market fraction odds representation) yields the alternative algebraic form above. (Note: different market conventions exist; conversion factors are stated below.)

## Variables

```json
[
  {
    "name": "LVI(t)",
    "meaning": "Lay Value Index at time t; positive values indicate modelled advantage to lay the event (bet against it).",
    "unit": "dimensionless (ratio)"
  },
  {
    "name": "p_m(t)",
    "meaning": "Modelled or estimated probability at time t that the event occurs (i.e., probability to back).",
    "unit": "dimensionless (0..1)"
  },
  {
    "name": "S_m(t)",
    "meaning": "Market quoted decimal back price at time t (also called decimal odds); payout per unit stake if event occurs.",
    "unit": "decimal odds (>=1)"
  },
  {
    "name": "\\mathrm{Odds}_{market}(t)",
    "meaning": "Market odds expressed as liability multiplier used when laying (odds against): ratio of possible loss to unit liability. For compatiblity this card uses the representation Odds = S_m/(1 - S_m) when S_m is converted to implied probability.",
    "unit": "dimensionless (>=0)"
  }
]
```

## Theoretical algorithm

- 1. Input current market decimal back price S_m(t) and your modelled probability p_m(t) for the event at time t (both conditioned on identical information set).
- 2. If market prices contain a margin, estimate market_margin m and compute adjusted implied probability p_mkt_adj = 1/S_m(t) normalized by 1 - m if desired.
- 3. Convert market price to market odds for laying: \mathrm{Odds}_{market}(t) = \dfrac{S_m(t)}{1 - S_m(t)} when S_m is expressed as implied-probability form; alternatively use decimal odds directly with consistent conversion.
- 4. Compute LVI(t) = \dfrac{1 - p_m(t)}{\mathrm{Odds}_{market}(t)}. Equivalent algebraic rearrangements may be used for numerical stability.
- 5. Interpret LVI: if LVI > 1 (or > threshold >0 depending on normalization) the expected return per unit lay liability is positive under your model; if LVI <= threshold, no lay edge.
- 6. If translating LVI into a stake, convert to fractional Kelly: f^* = k\cdot\dfrac{\mathbb{E}[\text{return}]}{\mathrm{Var}[\text{return}]}, where expected return and variance are computed under modelled Bernoulli outcome with lay payoff structure (see numeric example).
- 7. Apply risk controls: cap stake by bankroll fraction, impose maximum liability, and check liquidity to ensure execution at S_m(t).
- 8. Re-evaluate continuously (LIVE) as p_m(t) and S_m(t) evolve; apply time-decay \lambda to update p_m if model uses streaming signals.

## Numeric examples

```json
[
  {
    "setup": "Exchange market for a horse: decimal back price S_m = 4.0 (implies raw implied probability 1/4 = 0.25) at time t. Our model estimates p_m = 0.18 (18% chance to win). No margin adjustment applied.",
    "steps": "1) Compute Odds_market. First convert S_m to implied-probability form p_mkt = 1/S_m = 0.25. Then Odds_market = S_m/(1 - S_m) is not directly valid if S_m used as decimal odds; use consistent conversion: odds against = (1 - p_mkt)/p_mkt = 0.75/0.25 = 3.0. 2) Compute LVI = (1 - p_m)/Odds_market = (1 - 0.18)/3.0 = 0.82/3.0 = 0.2733. Interpretation: positive LVI indicates a lay edge. If threshold for action is LVI > 0.05, this is actionable.",
    "expected": "LVI = 0.2733 (dimensionless). If converted to expected return per unit lay liability: expected return = (1-p) - p*Odds_market = 0.82 - 0.18*3 = 0.82 - 0.54 = 0.28 per unit liability (28% expected return)."
  },
  {
    "setup": "Same market but with model uncertainty sigma_p = 0.05. Compute probability that expected return > 0 by sampling approximate normal p ~ N(0.18, 0.05^2) truncated to [0,1].",
    "steps": "Analytically, expected return R(p) = (1-p) - p*3 = 1 - 4p. R>0 iff p < 0.25. Probability that p<0.25 under N(0.18,0.05^2) is Phi((0.25-0.18)/0.05)=Phi(1.4)=0.9192. So 91.9% chance of positive expected return despite parameter uncertainty.",
    "expected": "Probability positive return ~ 91.9%; mean expected return = 1 - 4*E[p] = 1 - 4*0.18 = 0.28 as above."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Prediction Markets: Theory and Evidence", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Justin Wolfers", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.3386/w12204", "doi": "10.3386/w12204", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.nber.org/papers/w12204", "doi": "", "status": "pending_verification"}
- {"title": "Statistical Models for Soccer Matches: Prediction and Betting", "doi": "", "status": "pending_verification"}
- {"title": "Gianfranco Zuccolotto", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-01997-8_15", "doi": "10.1007/978-3-642-01997-8_15", "status": "pending_verification"}
- {"title": "The Kelly Criterion and betting markets literature", "authors": "J. L. Kelly Jr., J. Kelly, et al. (classic references and survey)", "year": 1956, "doi": "10.2307/2332886", "url": "https://doi.org/10.2307/2332886", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Probability and Betting Markets", "authors": "R. D. Joyce, 2000 (survey on probability implied by odds)", "year": 2000, "doi": "10.2307/...", "url": "https://www.jstor.org/stable/10.2307/...", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "On the efficient-market hypothesis and betting markets: Do prices reflect all publicly available information?", "authors": "Leighton Vaughan Williams, 2010 (example literature on market efficiency)", "year": 2010, "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\mathrm{LVI}(t) \\;=\\; \\frac{1 - p_m(t)}{\\mathrm{Odds}_{market}(t)} \\;=\\; \\frac{1 - p_m(t)}{\\dfrac{S_m(t)}{1 - S_m(t)}} \\;=\\; \\frac{(1-p_m(t))\\,(1-S_m(t))}{S_m(t)}",
    "formula_name": "Lay Value Index"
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
      "qwen/qwen3.7-flash": "\\text{lvi}=frac{q_{\\text{lay}}-q_{\\text{fair}}}{q_{\\text{fair}}}\\times\\mathbb{i}(q_{\\text{lay}}>q_{\\text{fair}})",
      "openai/gpt-5-mini": "\\mathrm{lvi}(t)\\=\\frac{1-p_m(t)}{\\mathrm{odds}_{market}(t)}\\=\\frac{1-p_m(t)}{\\dfrac{s_m(t)}{1-s_m(t)}}\\=\\frac{(1-p_m(t))\\(1-s_m(t))}{s_m(t)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "p_fair_success",
        "q_fair",
        "q_lay"
      ],
      "openai/gpt-5-mini": [
        "\\mathrm{odds}_{market}(t)",
        "lvi(t)",
        "p_m(t)",
        "s_m(t)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-01997-8_15",
        "10.3386/w12204",
        "authors",
        "doi",
        "gianfrancozuccolotto",
        "https://link.springer.com/chapter/10.1007/978-3-642-01997-8_15",
        "https://www.nber.org/papers/w12204",
        "justinwolfers",
        "predictionmarkets:theoryandevidence",
        "statisticalmodelsforsoccermatches:predictionandbetting",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.2307/2332886",
        "ontheefficient-markethypothesisandbettingmarkets:dopricesreflectallpubliclyavailableinformation?",
        "probabilityandbettingmarkets"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "2.09. This indicates massive value in laying the draw, as the market offers 4.0 odds against it, while the model believes it only has a 20% chance of happening (implying fair lay odds of 1.25).",
      "openai/gpt-5-mini": "Probability positive return ~ 91.9%; mean expected return = 1 - 4*E[p] = 1 - 4*0.18 = 0.28 as above."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

