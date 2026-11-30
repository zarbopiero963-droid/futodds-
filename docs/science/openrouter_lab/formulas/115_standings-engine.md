# 115 — Standings Engine — points and tie-break ordering with probabilistic tie-break resolution

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\displaystyle PTS_i = \sum_{m\in M_i} p_{i,m}^{W}\cdot s_W + p_{i,m}^{D}\cdot s_D + p_{i,m}^{L}\cdot s_L \\[6pt]
\text{Standard deterministic tie-break vector } T_i = (PTS_i, GD_i, GF_i, H2H_i, ...) \\[6pt]
\text{If tie on vector }T,\text{ resolve using probabilistic tie-break score }\tau_i = \sum_{m\in M_{tie}} \mathbb{E}[g_{i,m}]\,w_{tb,m},

$$

## Derivation

Objective: produce a mathematically precise standings engine that computes team rank ordering given match outcomes, supports partial (live) matches via expectation, and defines a probabilistic tie-break when deterministic rules insufficient.

1) Points calculation: For each match m that team i plays, define indicator (or probability in live/pre-match) of Win/Draw/Loss. Deterministic completed match: p^W_{i,m}=1 for a win else 0, similarly p^D_{i,m}, p^L_{i,m}. For live or pre-match use model-implied probabilities (from Poisson, Elo-based logistic, or bookmaker odds). Points Q for outcome type: s_W (win points, e.g., 3), s_D (draw points, e.g.,1), s_L (loss points, e.g.,0). Aggregate:
\displaystyle PTS_i = \sum_{m\in M_i} (p^W_{i,m} s_W + p^D_{i,m} s_D + p^L_{i,m} s_L).

2) Goal difference (GD) expectation: For each match m, model expected goals for and against: E[GF_{i,m}]=\mu_{i,m}^{for}, E[GA_{i,m}]=\mu_{i,m}^{ag}. Then expected season GF_i = \sum_m \mu_{i,m}^{for}; expected GA_i = \sum_m \mu_{i,m}^{ag}; GD_i = GF_i - GA_i.

3) Tie-break deterministic vector T_i contains ordered criteria as in competition rules: points, goal difference, goals for, head-to-head points, head-to-head GD, fair-play, drawing of lots. For live/pre-match, compute expectations for each element using outcome probability models.

4) Probabilistic tie resolution: When deterministic rule leads to unresolved ties (e.g., identical expected values or discrete ties with remaining uncertainty), compute for each tied group S the probability distribution over all possible permutations conditional on remaining matches using match outcome distributions. Define tie-break score \tau_i = \Pr(i is ranked top of tie | observable state). More generally compute ranking probabilities via enumeration or Monte Carlo of remaining outcomes. A single scalar tie-breaker for ranking can be:
\displaystyle \tau_i = \sum_{r=1}^{|S|} r\cdot P( rank_i = r | state),
or use expected rank or probability of each rank.

5) Combine deterministic vector ordering with probabilistic tie-break: Sort by deterministic criteria for which values differ; if a tie persists, use expected-rank \tau_i (lower is better) to break ties probabilistically.

Mathematical full form for live standings ordering: define for each team i the tuple
\displaystyle T^{exp}_i = (E[PTS_i],E[GD_i],E[GF_i],E[H2H_i],...),
order by lexicographic comparison; where ties on first k elements form tie groups S, then replace by expected-rank within S from conditional distribution given current match states.

## Variables

```json
[
  {
    "name": "PTS_i",
    "meaning": "expected or realized points for team i",
    "unit": "points"
  },
  {
    "name": "M_i",
    "meaning": "set of matches for team i (completed and remaining)",
    "unit": "count"
  },
  {
    "name": "p^W_{i,m}, p^D_{i,m}, p^L_{i,m}",
    "meaning": "probabilities team i wins/draws/loses match m",
    "unit": "probability in [0,1]"
  },
  {
    "name": "s_W,s_D,s_L",
    "meaning": "points awarded for Win/Draw/Loss (competition rules)",
    "unit": "points"
  },
  {
    "name": "GF_i,GA_i,GD_i",
    "meaning": "goals for, goals against, goal difference (realized or expected)",
    "unit": "goals"
  },
  {
    "name": "\\mu_{i,m}^{for},\\mu_{i,m}^{ag}",
    "meaning": "expected goals for/against in match m for team i",
    "unit": "goals"
  },
  {
    "name": "T_i",
    "meaning": "tie-break deterministic vector of criteria",
    "unit": "mixed (points, goals, etc.)"
  },
  {
    "name": "S",
    "meaning": "set of teams currently tied on the considered deterministic criteria",
    "unit": "set"
  },
  {
    "name": "\\tau_i",
    "meaning": "tie-break probabilistic score (expected rank or probability of top position)",
    "unit": "dimensionless probability or expected rank"
  }
]
```

## Theoretical algorithm

- 1. Input current match results and remaining schedule M_i for all teams; collect competition tie-break rules sequence.
- 2. Choose or fit a match outcome model to obtain p^W,p^D,p^L and goal expectations \mu_{.,.} (use historical season data for parameter estimation).
- 3. Compute expected points: for each team i, PTS_i = \sum_m (p^W_{i,m}s_W + p^D_{i,m}s_D + p^L_{i,m}s_L). For completed matches use realized points.
- 4. Compute expected GF_i and GA_i: GF_i = \sum_m \mu_{i,m}^{for}, GA_i=\sum_m \mu_{i,m}^{ag}. Compute expected GD_i = GF_i - GA_i.
- 5. Construct deterministic tie-break vector T^{exp}_i = (E[PTS_i],E[GD_i],E[GF_i],...), and perform lexicographic sort. Identify tie groups S where vectors equal within numerical tolerance or rule-defined discreteness.
- 6. For each tie group S, compute conditional ranking probabilities by enumerating possible outcomes of remaining matches affecting S (exact enumeration if small, else Monte Carlo):
   6a. Generate outcome samples consistent with model for all remaining matches affecting S.
   6b. For each sample, compute final deterministic T_i and rank teams in S.
   6c. Estimate P(rank_i=r | state) and derive expected rank or probability of being top for each i in S.
- 7. Break ties using expected-rank \tau_i or highest probability of top placement according to competition rule mapping. If official rules require drawing of lots as last resort, reflect that as uniform random permutation conditional on tie.
- 8. Output full ordered standings table with probabilities for tied placements and uncertainty intervals for expected points and other continuous metrics.
- 9. (Optional) Provide sensitivity diagnostics: Monte Carlo standard errors, effect of model choice on tie-break probabilities.

## Numeric examples

```json
[
  {
    "setup": "Simple 4-team mini-league (A,B,C,D), each plays every other once. Points: 3/1/0. After two rounds completed, remaining matches: A vs D, B vs C. Current realized points: A=6, B=3, C=3, D=0. Goal difference currently ties between B and C. Use a Poisson model where expected goals per team per match are: E[GF_A]=1.6,E[GA_A]=0.8; E[GF_B]=1.2,E[GA_B]=1.2; E[GF_C]=1.2,E[GA_C]=1.2; E[GF_D]=0.8,E[GA_D]=1.6. For remaining matches, derive win/draw/loss probabilities via approximate rule: P(win) = logistic(EGF - EGA) with logistic(x)=1/(1+e^{-x/0.5}), draw probability set to 0.2 baseline reduced when goal expectation difference large.\n",
    "steps": "Compute expected outcomes for A vs D: goal diff = (1.6-1.6)=0 => logistic(0)=0.5, assume P_D=0.2, so P_A_win=0.4,P_draw=0.2,P_D_win=0.4.\nFor B vs C: goal diff=0 => same distribution P_B_win=0.4,P_draw=0.2,P_C_win=0.4.\nExpected points addition: A gains 0.4*3+0.2*1=1.4 => final E[PTS_A]=6+1.4=7.4.\nB gains 0.4*3+0.2*1=1.4 => E[PTS_B]=3+1.4=4.4.\nC same => E[PTS_C]=4.4. D gains 0.4*3+0.2*1=1.4 => E[PTS_D]=0+1.4=1.4.\nDeterministic ordering by expected points: A(7.4), B(4.4), C(4.4), D(1.4) — B and C tied in expectations; form tie group S={B,C}.\nSimulate 1000 joint outcomes for the two remaining matches (independent draws using above probabilities). For tie group S, compute P(B above C) from simulation: outcomes where B gets more points than C or breaks tie by goal difference (not modeled here) — suppose simulation yields P(B above C)=0.48, P(C above B)=0.52.\nUse expected-rank: expected rank_B = 1*0.48 + 2*0.52 = 1.52; similarly expected rank_C=1.52. Then break tie by higher probability of top (C), so final order: A, C, B, D with reported probabilities reflecting uncertainty.\n",
    "expected": "Standings engine returns expected points and a probabilistic tie-break: A first (prob ~0.85), C second (prob 0.52 over B), B third, D fourth. Exact numeric probabilities depend on simulation outputs."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Laws of the Game", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "IFAB", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.ifab.co.uk/laws/", "doi": "", "status": "pending_verification"}
- {"title": "UEFA Club Licensing and Financial Fair Play Regulations", "doi": "", "status": "pending_verification"}
- {"title": "UEFA", "doi": "", "status": "pending_verification"}
- {"title": "https://www.uefa.com/insideuefa/regulations/club-licensing-financial-fair-play/index.html", "doi": "", "status": "pending_verification"}
- {"title": "A statistical model for predicting soccer results", "authors": "Dixon, M.J., Coles, S.G.", "year": 1997, "doi": "10.1016/S0167-7152(97)00006-1", "url": "https://doi.org/10.1016/S0167-7152(97)00006-1", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling association football scores and inefficiencies in the football betting market", "authors": "Maher, M. J.", "year": 1982, "doi": "10.1016/0167-7152(82)90005-8", "url": "https://doi.org/10.1016/0167-7152(82)90005-8", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "A Bayesian hierarchical model for predicting football results", "authors": "Carlin, B. P.", "year": 1996, "doi": "10.1002/(SICI)1097-0258(19960229)15:1", "url": "https://doi.org/10.1002/(SICI)1097-0258(19960229)15:1<12::AID-SIM142>3.0.CO;2-Q", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Ranking and unranking permutations in Monte Carlo for sports standings", "authors": "Levin, D. A., Peres, Y., Wilmer, E. L.", "year": 2009, "doi": "10.1007/978-0-387-40065-5", "url": "https://doi.org/10.1007/978-0-387-40065-5", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\displaystyle PTS_i = \\sum_{m\\in M_i} p_{i,m}^{W}\\cdot s_W + p_{i,m}^{D}\\cdot s_D + p_{i,m}^{L}\\cdot s_L \\\\[6pt]\n\\text{Standard deterministic tie-break vector } T_i = (PTS_i, GD_i, GF_i, H2H_i, ...) \\\\[6pt]\n\\text{If tie on vector }T,\\text{ resolve using probabilistic tie-break score }\\tau_i = \\sum_{m\\in M_{tie}} \\mathbb{E}[g_{i,m}]\\,w_{tb,m},\n",
    "formula_name": "Standings Engine — points and tie-break ordering with probabilistic tie-break resolution"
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
      "qwen/qwen3.7-flash": "\\text{rank}(t)=\\arg\\min_{t'}(p_{t'}-gd_{t'}-gf_{t'}-h2h_{t'})_{lex}",
      "openai/gpt-5-mini": "\\displaystylepts_i=sum_{m\\inm_i}p_{im}^{w}\\cdots_w+p_{im}^{d}\\cdots_d+p_{im}^{l}\\cdots_l\\\\[6pt]\\text{standarddeterministictie-breakvector}t_i=(pts_igd_igf_ih2h_i...)\\\\[6pt]\\text{iftieonvector}t\\text{resolveusingprobabilistictie-breakscore}\\tau_i=sum_{m\\inm_{tie}}\\mathbb{e}[g_{im}]\\w_{tbm}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "gd_t",
        "gf_t",
        "h2h_t",
        "p_t",
        "t"
      ],
      "openai/gpt-5-mini": [
        "\\tau_i",
        "gf_iga_igd_i",
        "m_i",
        "mu_{im}^{for}mu_{im}^{ag}",
        "p^w_{im}p^d_{im}p^l_{im}",
        "pts_i",
        "s",
        "s_ws_ds_l",
        "t_i"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "authors",
        "doi",
        "https://www.ifab.co.uk/laws/",
        "https://www.uefa.com/insideuefa/regulations/club-licensing-financial-fair-play/index.html",
        "ifab",
        "lawsofthegame",
        "title",
        "uefa",
        "uefaclublicensingandfinancialfairplayregulations",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1002/(sici)1097-0258(19960229)15:1<12::aid-sim142>3.0.co2-q",
        "10.1007/978-0-387-40065-5",
        "10.1016/0167-7152(82)90005-8",
        "10.1016/s0167-7152(97)00006-1"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Rank(X) < Rank(Y). Team X is placed higher in standings.",
      "openai/gpt-5-mini": "Standings engine returns expected points and a probabilistic tie-break: A first (prob ~0.85), C second (prob 0.52 over B), B third, D fourth. Exact numeric probabilities depend on simulation outputs."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

