# I84 — Pre-Match Expectation Deviation

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `INTERPRETATION_ONLY`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
UNRESOLVED: original documentary source for an official 'Pre-Match Expectation Deviation' formula in the vendor catalogue not cited. Below is a standard scientific interpretation formula. \\\\ D = E_{pre}[G_T] - E_{market}[G_T] 
$$

## Derivation

Because the slot is catalogued but no unique proprietary formula is documented in accessible literature by name, we present a rigorous scientifically-standard definition. Let G_T denote total goals by a team (or match) over match horizon [0,T]. Pre-match expectation from model A (bookmaker or internal model) is E_{pre}[G_T] computed using pre-match covariates X_{pre}. Market implied expectation E_{market}[G_T] can be derived from market odds converting to probabilities p_k for discrete scorelines and then summing goals. The deviation is D = E_{pre}[G_T] - E_{market}[G_T]. \\\\ Explicitly, if market provides set of mutually exclusive scorelines S = \{s_k\} with implied probabilities p_k (after removing margin via normalization), and each scoreline s_k yields goals g_k for the team, then 
\\\\ 
E_{market}[G_T] = \sum_{k} p_k g_k. 
\\\\ 
Pre-match model may produce a predictive distribution q(g) over goals; then E_{pre}[G_T]=\sum_g q(g) g. The deviation D is the difference; standardized deviation Z = D/\sqrt{Var_{pre}+Var_{market}} for signal significance.

## Variables

```json
[
  {
    "name": "D",
    "meaning": "Pre-Match Expectation Deviation",
    "unit": "goals (expected count)"
  },
  {
    "name": "G_T",
    "meaning": "Total goals by team or in match over horizon T",
    "unit": "goals (count)"
  },
  {
    "name": "E_{pre}[G_T]",
    "meaning": "Pre-match model expectation of G_T from internal model",
    "unit": "goals"
  },
  {
    "name": "E_{market}[G_T]",
    "meaning": "Market-implied expectation of G_T derived from odds",
    "unit": "goals"
  },
  {
    "name": "p_k",
    "meaning": "Market-implied probability of discrete scoreline s_k (normalized)",
    "unit": "probability (unitless)"
  },
  {
    "name": "q(g)",
    "meaning": "Pre-match predictive mass function for goals",
    "unit": "probability"
  }
]
```

## Theoretical algorithm

- 1. Obtain market odds for all enumerated scorelines S = {s_k} or outcome buckets (e.g., total goals over/under bins).
- 2. Remove bookmaker margin to produce a fair probabilistic vector p_k using chosen method (simple normalization or Shin's method).
- 3. Compute E_{market}[G_T] = sum_k p_k * g_k, where g_k is goals in scoreline s_k for the target team or match total.
- 4. Compute E_{pre}[G_T] from the pre-match predictive model: either (a) parametric model (Poisson with mean \lambda_{pre}), then E_{pre}=\lambda_{pre}; or (b) discrete predictive distribution q(g) from simulation or model, sum g*q(g).
- 5. Compute raw deviation D = E_{pre}[G_T] - E_{market}[G_T].
- 6. Estimate uncertainties: Var_{pre}[G_T] and Var_{market}[G_T] (market variance from p_k; model variance from predictive distribution or Poisson assumption).
- 7. Compute standardized deviation Z = D / sqrt(Var_{pre}+Var_{market}) for significance testing.
- 8. If desired, transform D into an expected value of betting edge by mapping to market prices and stakes (requires utility and transaction cost modeling).

## Numeric examples

```json
[
  {
    "setup": "Pre-match model: Poisson distribution with \\lambda_{pre}=1.3 goals for Team A. Market provides decimal odds for match total goals outcomes for Team A scorelines simplified to three buckets: 0 goals (odds 4.0), 1 goal (odds 3.0), 2+ goals (aggregate implied). For simplicity, market lists p_0,p_1,p_{2+} after margin removal as 0.25,0.35,0.40. For 2+ we approximate expected goals in that bucket as 2.5 (truncation/mean conditional).",
    "steps": "1) E_{pre}=\\lambda_{pre}=1.3. 2) E_{market}=0*0.25 + 1*0.35 + 2.5*0.40 = 0 + 0.35 + 1.0 = 1.35. 3) D=1.3-1.35 = -0.05 goals. 4) Var_market approx: for discrete buckets Var=\\sum p_k (g_k^2) - E^2 = (0.25*0^2 +0.35*1^2 +0.40*2.5^2) -1.35^2 = (0 +0.35 +0.40*6.25)-1.8225 = (0.35+2.5)-1.8225=2.85-1.8225=1.0275. Var_pre (Poisson)=\\lambda_{pre}=1.3. 5) Z = -0.05 / sqrt(1.3+1.0275)= -0.05/\\sqrt{2.3275} = -0.05/1.5256 = -0.0328 (not significant).",
    "expected": "Small negative deviation; not practically significant given variances."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "The Efficiency of Sports Betting Markets", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Froot, K. A., & Persad, M. R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1086/209460", "doi": "10.1086/209460", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Modelling totals and scorelines in association football (soccer): A review", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M., Robinson, M.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0167-5265(97)00025-7", "doi": "10.1016/S0167-5265(97)00025-7", "status": "pending_verification"}
- {"title": "On the estimation of probabilities from bookmaker odds", "doi": "", "status": "pending_verification"}
- {"title": "Shin, H. S.", "doi": "", "status": "pending_verification"}
- {"title": "10.2307/2585908", "doi": "10.2307/2585908", "status": "pending_verification"}
- {"title": "Econometrics of betting markets", "doi": "", "status": "pending_verification"}
- {"title": "García, J., et al.", "doi": "", "status": "pending_verification"}
- {"title": "", "doi": "", "status": "pending_verification"}
- {"title": "Survey literature; see references on odds-implied probabilities and margin removal.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "UNRESOLVED: original documentary source for an official 'Pre-Match Expectation Deviation' formula in the vendor catalogue not cited. Below is a standard scientific interpretation formula. \\\\\\\\ D = E_{pre}[G_T] - E_{market}[G_T] ",
    "formula_name": "Pre-Match Expectation Deviation"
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
      "qwen/qwen3.7-flash": "\\delta_{\\text{pmed}}=frac{1}{n}sum_{i=1}^{n}|\\ln(frac{p_i^{\\text{market}}}{p_i^{\\text{model}}})|",
      "openai/gpt-5-mini": "unresolved:originaldocumentarysourceforanofficial'pre-matchexpectationdeviation'formulainthevendorcataloguenotcited.belowisastandardscientificinterpretationformula.\\\\\\\\d=e_{pre}[g_t]-e_{market}[g_t]"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\delta_{\\text{pmed}}$",
        "$n$",
        "$p_i^{\\text{market}}$",
        "$p_i^{\\text{model}}$"
      ],
      "openai/gpt-5-mini": [
        "d",
        "e_{market}[g_t]",
        "e_{pre}[g_t]",
        "g_t",
        "p_k",
        "q(g)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1086/209460",
        "authors",
        "doi",
        "frootk.a.&persadm.r.",
        "https://www.journals.uchicago.edu/doi/10.1086/209460",
        "theefficiencyofsportsbettingmarkets",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1016/s0167-5265(97)00025-7",
        "10.2307/2585908",
        "authors",
        "dixonm.robinsonm.",
        "doi",
        "econometricsofbettingmarkets",
        "garcíaj.etal.",
        "https://doi.org/10.1016/s0167-5265(97)00025-7",
        "https://doi.org/10.2307/2585908",
        "modellingtotalsandscorelinesinassociationfootball(soccer):areview",
        "ontheestimationofprobabilitiesfrombookmakerodds",
        "shinh.s.",
        "surveyliteratureseereferencesonodds-impliedprobabilitiesandmarginremoval.",
        "title",
        "url",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "STANDARD_SCIENTIFIC",
      "openai/gpt-5-mini": "INTERPRETATION_ONLY"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.2027 nats",
      "openai/gpt-5-mini": "Small negative deviation; not practically significant given variances."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

