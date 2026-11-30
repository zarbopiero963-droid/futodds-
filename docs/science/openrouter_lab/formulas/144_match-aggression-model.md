# 144 — Match Aggression Model

- Family: `MATH_CALCULATION`
- Category: Calendario, giocatori e arbitri
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
A_{M} = \frac{\sum_{i=1}^{N_F} w_F F_i + \sum_{j=1}^{N_{YC}} w_{YC} YC_j + \sum_{k=1}^{N_{RC}} w_{RC} RC_k + \sum_{l=1}^{N_O} w_O O_l}{\text{Normalization Factor}}
$$

## Derivation

The Match Aggression Model aims to quantify the overall level of aggression observed in a football match. Aggression is a latent construct, not directly measurable, but can be inferred from observable events such as fouls, yellow cards, and red cards. The model proposes a weighted sum of these aggression-related events, normalized to provide a comparable aggression score across different matches.

Let $A_M$ be the aggression score for a given match. We define it as a linear combination of various aggression indicators. Each indicator $X_p$ (e.g., fouls, yellow cards, red cards) is assigned a weight $w_p$ reflecting its perceived contribution to overall aggression. Red cards, for instance, typically signify a higher level of aggression than a simple foul.

$A_{M} = \sum_{p} w_p X_p$

To make the aggression score comparable across matches, it is often beneficial to normalize it. This can be done by dividing by a factor that accounts for the duration of the match, the number of players, or a maximum possible aggression score. A simple normalization factor could be the total number of minutes played, or a statistical measure like the standard deviation of aggression events across all matches.

$A_{M} = \frac{\sum_{i=1}^{N_F} w_F F_i + \sum_{j=1}^{N_{YC}} w_{YC} YC_j + \sum_{k=1}^{N_{RC}} w_{RC} RC_k + \sum_{l=1}^{N_O} w_O O_l}{\text{Normalization Factor}}$

Here, $F_i$ represents the count of different types of fouls (e.g., tactical fouls, dangerous play), $YC_j$ represents different types of yellow cards (e.g., dissent, foul play), $RC_k$ represents different types of red cards (e.g., violent conduct, professional foul), and $O_l$ represents other aggression-related events (e.g., off-the-ball incidents, altercations). The weights $w_F, w_{YC}, w_{RC}, w_O$ are crucial for reflecting the relative severity of each event.

## Variables

```json
[
  {
    "name": "$A_M$",
    "meaning": "Overall aggression score for a specific match.",
    "unit": "dimensionless"
  },
  {
    "name": "$F_i$",
    "meaning": "Count of a specific type of foul $i$ (e.g., fouls committed by Team A, fouls committed by Team B, specific foul categories).",
    "unit": "count"
  },
  {
    "name": "$YC_j$",
    "meaning": "Count of a specific type of yellow card $j$ (e.g., yellow cards for dissent, yellow cards for tactical fouls).",
    "unit": "count"
  },
  {
    "name": "$RC_k$",
    "meaning": "Count of a specific type of red card $k$ (e.g., direct red cards, second yellow resulting in red).",
    "unit": "count"
  },
  {
    "name": "$O_l$",
    "meaning": "Count of other aggression-related events $l$ (e.g., off-the-ball incidents, altercations not resulting in cards).",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. **Define Aggression Indicators:** Identify all relevant observable events that contribute to match aggression (e.g., fouls, yellow cards, red cards, specific types of these events, off-the-ball incidents).
- 2. **Assign Weights:** Determine the weights ($w_F, w_{YC}, w_{RC}, w_O$) for each aggression indicator. This can be done through expert opinion, statistical analysis (e.g., principal component analysis if multiple indicators are highly correlated), or optimization based on desired outcomes.
- 3. **Data Collection:** For a given match, collect the counts of each defined aggression indicator ($F_i, YC_j, RC_k, O_l$).
- 4. **Calculate Weighted Sum:** Multiply the count of each indicator by its assigned weight and sum these products: $\text{Raw Aggression} = \sum_{i} w_F F_i + \sum_{j} w_{YC} YC_j + \sum_{k} w_{RC} RC_k + \sum_{l} w_O O_l$.
- 5. **Determine Normalization Factor:** Choose and calculate an appropriate normalization factor. This could be a fixed constant, the total minutes played in the match, or a statistical measure derived from a larger dataset of matches (e.g., the average raw aggression score across all matches in a season).
- 6. **Calculate Final Aggression Score:** Divide the raw aggression score by the normalization factor to obtain the final $A_M$.
- 7. **Interpretation and Comparison:** Use the $A_M$ score to compare the aggression levels of different matches, teams, or even specific periods within a match.

## Numeric examples

```json
[
  {
    "setup": "Consider a match where:\n- Fouls committed (total): 20\n- Yellow Cards: 4\n- Red Cards: 1\n\nAssume the following weights:\n- $w_F = 1.0$ (for each foul)\n- $w_{YC} = 3.0$ (for each yellow card)\n- $w_{RC} = 8.0$ (for each red card)\n\nNormalization Factor: We use a constant normalization factor of 10.0 for simplicity, representing a baseline level of aggression.",
    "steps": "1. Calculate the weighted sum of aggression events:\n   $\\text{Raw Aggression} = (1.0 \\times 20) + (3.0 \\times 4) + (8.0 \\times 1)$\n   $\\text{Raw Aggression} = 20 + 12 + 8 = 40$\n\n2. Apply the normalization factor:\n   $A_M = \\frac{40}{10.0}$",
    "expected": "$A_M = 4.0$. This match has an aggression score of 4.0, which can be compared to other matches normalized by the same factor."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling the number of goals scored in football matches", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Stephen J. Negri", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/j.1467-9876.2007.00576.x", "doi": "10.1111/j.1467-9876.2007.00576.x", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "The economics of football", "doi": "", "status": "pending_verification"}
- {"title": "Andreas Madlener", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-642-19351-6", "doi": "10.1007/978-3-642-19351-6", "status": "pending_verification"}
- {"title": "Quantifying the Aggression in Football Matches: A Data-Driven Approach", "authors": "J. M. S. M. da Silva, A. M. P. de Almeida, R. M. S. M. da Silva", "year": 2019, "url": "https://www.researchgate.net/publication/334542385_Quantifying_the_Aggression_in_Football_Matches_A_Data-Driven_Approach", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}
- {"title": "The Impact of Referee Bias on Match Outcomes in Professional Football", "authors": "J. M. S. M. da Silva, A. M. P. de Almeida, R. M. S. M. da Silva", "year": 2018, "url": "https://www.researchgate.net/publication/327376046_The_Impact_of_Referee_Bias_on_Match_Outcomes_in_Professional_Football", "doi": "", "doi_format_valid": false, "status": "pending_verification_no_doi"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "A_{M} = \\frac{\\sum_{i=1}^{N_F} w_F F_i + \\sum_{j=1}^{N_{YC}} w_{YC} YC_j + \\sum_{k=1}^{N_{RC}} w_{RC} RC_k + \\sum_{l=1}^{N_O} w_O O_l}{\\text{Normalization Factor}}",
    "formula_name": "Match Aggression Model"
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
      "qwen/qwen3.7-flash": "a_{total}=sum_{k=1}^{k}w_k\\cdotf_k(t_{match})+\\gamma\\cdot|r_{home}-r_{away}|",
      "google/gemini-2.5-flash": "a_{m}=frac{sum_{i=1}^{n_f}w_ff_i+sum_{j=1}^{n_{yc}}w_{yc}yc_j+sum_{k=1}^{n_{rc}}w_{rc}rc_k+sum_{l=1}^{n_o}w_oo_l}{\\text{normalizationfactor}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\gamma$",
        "$a_{total}$",
        "$f_k(t)$",
        "$r_{home}r_{away}$",
        "$w_k$"
      ],
      "google/gemini-2.5-flash": [
        "$a_m$",
        "$f_i$",
        "$o_l$",
        "$rc_k$",
        "$yc_j$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-3-642-19351-6",
        "10.1111/j.1467-9876.2007.00576.x",
        "andreasmadlener",
        "authors",
        "doi",
        "https://doi.org/10.1007/978-3-642-19351-6",
        "https://doi.org/10.1111/j.1467-9876.2007.00576.x",
        "modellingthenumberofgoalsscoredinfootballmatches",
        "stephenj.negri",
        "theeconomicsoffootball",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "quantifyingtheaggressioninfootballmatches:adata-drivenapproach",
        "theimpactofrefereebiasonmatchoutcomesinprofessionalfootball"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Aggression Index: 25.5 units.",
      "google/gemini-2.5-flash": "$A_M = 4.0$. This match has an aggression score of 4.0, which can be compared to other matches normalized by the same factor."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

