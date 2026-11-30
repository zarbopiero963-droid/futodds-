# I10 — Defensive Stress Index

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{DSI} = \frac{\sum_{i=1}^{N} (\text{Opponent Shots}_i + \text{Opponent Shots on Target}_i + \text{Opponent Corners}_i + \text{Opponent Dangerous Attacks}_i)}{\text{Total Matches}}
$$

## Derivation

The Defensive Stress Index (DSI) is an aggregate measure designed to quantify the sustained pressure a team's defense experiences over a period. It is derived from the fundamental principle that various offensive actions by an opponent directly contribute to the workload and potential vulnerability of a defending team. Each component of the numerator represents a distinct type of offensive pressure:

1.  **Opponent Shots (OS):** Every shot taken by an opponent, regardless of accuracy, forces defensive players to react, block, or position themselves. It indicates an opponent's ability to penetrate the defensive third and create shooting opportunities.
2.  **Opponent Shots on Target (OST):** These are shots that require a save from the goalkeeper or are blocked by a defender on the goal line. They represent a higher level of immediate threat and directly test the defensive structure and goalkeeper's ability.
3.  **Opponent Corners (OC):** Corner kicks are set-piece situations that often lead to dangerous aerial duels, scrambles in the box, and direct goal-scoring opportunities. They signify sustained pressure in the attacking third.
4.  **Opponent Dangerous Attacks (ODA):** This metric, often derived from event data, quantifies periods of sustained offensive possession or rapid transitions that lead to a high probability of a shot or goal-scoring chance. It captures the qualitative intensity of offensive play that might not immediately result in a shot or corner but still stresses the defense.

The sum of these metrics over a series of matches ($N$) provides a cumulative measure of the total defensive workload. To make this index comparable across different teams or different periods for the same team, it is normalized by the total number of matches played ($	ext{Total Matches}$). This normalization yields an average defensive stress per match, allowing for a standardized comparison.

Mathematically, the derivation is a simple summation and averaging process:
Let $OS_i$ be opponent shots in match $i$.
Let $OST_i$ be opponent shots on target in match $i$.
Let $OC_i$ be opponent corners in match $i$.
Let $ODA_i$ be opponent dangerous attacks in match $i$.

The total defensive pressure over $N$ matches is:
$\text{Total Pressure} = \sum_{i=1}^{N} (OS_i + OST_i + OC_i + ODA_i)$

To get the average pressure per match, we divide by the number of matches:
$\text{DSI} = \frac{\text{Total Pressure}}{\text{Total Matches}} = \frac{\sum_{i=1}^{N} (OS_i + OST_i + OC_i + ODA_i)}{N}$

## Variables

```json
[
  {
    "name": "DSI",
    "meaning": "Defensive Stress Index",
    "unit": "dimensionless (average events per match)"
  },
  {
    "name": "Opponent Shots$_i$",
    "meaning": "Number of shots taken by the opponent in match $i$",
    "unit": "count"
  },
  {
    "name": "Opponent Shots on Target$_i$",
    "meaning": "Number of shots on target by the opponent in match $i$",
    "unit": "count"
  },
  {
    "name": "Opponent Corners$_i$",
    "meaning": "Number of corner kicks taken by the opponent in match $i$",
    "unit": "count"
  },
  {
    "name": "Opponent Dangerous Attacks$_i$",
    "meaning": "Number of dangerous attacks by the opponent in match $i$",
    "unit": "count"
  },
  {
    "name": "N",
    "meaning": "Total number of matches considered in the aggregation period",
    "unit": "count"
  },
  {
    "name": "Total Matches",
    "meaning": "Equivalent to N, the total number of matches over which the average is calculated",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Define the lookback window (N) for the number of past matches to consider for the team.
- 2. For each match $i$ within the defined lookback window, record the following opponent statistics: Shots (OS$_i$), Shots on Target (OST$_i$), Corners (OC$_i$), and Dangerous Attacks (ODA$_i$).
- 3. Sum the recorded statistics for each category across all $N$ matches: $\sum_{i=1}^{N} OS_i$, $\sum_{i=1}^{N} OST_i$, $\sum_{i=1}^{N} OC_i$, $\sum_{i=1}^{N} ODA_i$.
- 4. Calculate the total sum of all these offensive actions across the $N$ matches: $\text{Total Offensive Actions} = \sum_{i=1}^{N} (OS_i + OST_i + OC_i + ODA_i)$.
- 5. Divide the Total Offensive Actions by the number of matches $N$ to obtain the DSI: $\text{DSI} = \frac{\text{Total Offensive Actions}}{N}$.

## Numeric examples

```json
[
  {
    "setup": "Consider Team A's last 5 matches (N=5). We want to calculate their Defensive Stress Index.",
    "steps": "Match 1: Opponent Shots = 12, Opponent Shots on Target = 5, Opponent Corners = 7, Opponent Dangerous Attacks = 15\nMatch 2: Opponent Shots = 8, Opponent Shots on Target = 3, Opponent Corners = 4, Opponent Dangerous Attacks = 10\nMatch 3: Opponent Shots = 15, Opponent Shots on Target = 6, Opponent Corners = 8, Opponent Dangerous Attacks = 20\nMatch 4: Opponent Shots = 10, Opponent Shots on Target = 4, Opponent Corners = 5, Opponent Dangerous Attacks = 12\nMatch 5: Opponent Shots = 11, Opponent Shots on Target = 4, Opponent Corners = 6, Opponent Dangerous Attacks = 14\n\n1. Sum of Opponent Shots = 12 + 8 + 15 + 10 + 11 = 56\n2. Sum of Opponent Shots on Target = 5 + 3 + 6 + 4 + 4 = 22\n3. Sum of Opponent Corners = 7 + 4 + 8 + 5 + 6 = 30\n4. Sum of Opponent Dangerous Attacks = 15 + 10 + 20 + 12 + 14 = 71\n\nTotal Offensive Actions = 56 + 22 + 30 + 71 = 179\n\nDSI = Total Offensive Actions / N = 179 / 5",
    "expected": "DSI = 35.8 (average events per match)"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Measuring the Effectiveness of Pressing in Soccer", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Haug, E., & Fuchs, C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s40798-019-00207-8", "doi": "10.1007/s40798-019-00207-8", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Spatial Control in Soccer: A Review", "doi": "", "status": "pending_verification"}
- {"title": "Villemain, L., et al.", "doi": "", "status": "pending_verification"}
- {"title": "10.3390/sports8040045", "doi": "10.3390/sports8040045", "status": "pending_verification"}
- {"title": "https://www.mdpi.com/2227-9075/8/4/45", "doi": "", "status": "pending_verification"}
- {"title": "Football Analytics: An Introduction", "doi": "", "status": "pending_verification"}
- {"title": "David Sumpter", "doi": "", "status": "pending_verification"}
- {"title": "N/A (Book)", "doi": "", "status": "pending_verification"}
- {"title": "https://www.worldcat.org/title/football-analytics-an-introduction/oclc/953835639", "doi": "", "status": "pending_verification"}
- {"title": "The Numbers Game: Why Everything You Know About Football Is Wrong", "doi": "", "status": "pending_verification"}
- {"title": "Chris Anderson, David Sally", "doi": "", "status": "pending_verification"}
- {"title": "https://www.worldcat.org/title/numbers-game-why-everything-you-know-about-football-is-wrong/oclc/828833959", "doi": "", "status": "pending_verification"}
- {"title": "Quantifying the 'Dangerousness' of Shots in Football", "doi": "", "status": "pending_verification"}
- {"title": "L. Smith, S. Lucey, S. O'Donoghue", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/24739514.2018.1480398", "doi": "10.1080/24739514.2018.1480398", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{DSI} = \\frac{\\sum_{i=1}^{N} (\\text{Opponent Shots}_i + \\text{Opponent Shots on Target}_i + \\text{Opponent Corners}_i + \\text{Opponent Dangerous Attacks}_i)}{\\text{Total Matches}}",
    "formula_name": "Defensive Stress Index"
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
      "qwen/qwen3.7-flash": "\\text{dsi}=sum_{j=1}^{m}(frac{\\mathcal{l}_j}{\\mathcal{a}_j})^{\\alpha}\\cdot\\exp(-frac{d_j}{sigma_d})\\cdot\\mathbb{i}(\\text{threat}_j>\\tau)",
      "google/gemini-2.5-flash": "\\text{dsi}=frac{sum_{i=1}^{n}(\\text{opponentshots}_i+\\text{opponentshotsontarget}_i+\\text{opponentcorners}_i+\\text{opponentdangerousattacks}_i)}{\\text{totalmatches}}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha$",
        "$\\mathcal{a}_j$",
        "$\\mathcal{l}_j$",
        "$\\tau$",
        "$sigma_d$",
        "d_j",
        "dsi",
        "m"
      ],
      "google/gemini-2.5-flash": [
        "dsi",
        "n",
        "opponentcorners$_i$",
        "opponentdangerousattacks$_i$",
        "opponentshots$_i$",
        "opponentshotsontarget$_i$",
        "totalmatches"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s40798-019-00207-8",
        "10.3390/sports8040045",
        "authors",
        "doi",
        "hauge.&fuchsc.",
        "https://link.springer.com/article/10.1007/s40798-019-00207-8",
        "https://www.mdpi.com/2227-9075/8/4/45",
        "measuringtheeffectivenessofpressinginsoccer",
        "spatialcontrolinsoccer:areview",
        "title",
        "url",
        "villemainl.etal.",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1080/24739514.2018.1480398",
        "authors",
        "chrisandersondavidsally",
        "davidsumpter",
        "doi",
        "footballanalytics:anintroduction",
        "https://doi.org/10.1080/24739514.2018.1480398",
        "https://www.worldcat.org/title/football-analytics-an-introduction/oclc/953835639",
        "https://www.worldcat.org/title/numbers-game-why-everything-you-know-about-football-is-wrong/oclc/828833959",
        "l.smiths.luceys.o'donoghue",
        "n/a(book)",
        "quantifyingthe'dangerousness'ofshotsinfootball",
        "thenumbersgame:whyeverythingyouknowaboutfootballiswrong",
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
      "qwen/qwen3.7-flash": "DSI increment of ~3.15 units.",
      "google/gemini-2.5-flash": "DSI = 35.8 (average events per match)"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

