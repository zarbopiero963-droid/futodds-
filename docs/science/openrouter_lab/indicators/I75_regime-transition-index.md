# I75 — Regime Transition Index

- Family: `INDICATOR`
- Category: LIVE I68–I97
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
\text{RTI}_t = \frac{1}{N} \sum_{i=1}^{N} \mathbb{I}(S_{i,t} \neq S_{i,t-1})
$$

## Derivation

The Regime Transition Index (RTI) is designed to quantify the aggregate level of change in underlying market regimes or states across a set of $N$ distinct indicators or models. Each indicator $i$ at time $t$ is assumed to classify the market into one of several discrete regimes, denoted $S_{i,t}$. A transition occurs for indicator $i$ if its current regime $S_{i,t}$ differs from its previous regime $S_{i,t-1}$. The indicator function $\mathbb{I}(\cdot)$ evaluates to 1 if its argument is true (i.e., a transition occurred) and 0 otherwise. By summing these indicator functions across all $N$ indicators and normalizing by $N$, the RTI provides a proportion of indicators that have undergone a regime change. This effectively measures the 'volatility' or 'instability' of the market's underlying state as perceived by a diverse set of models. A higher RTI suggests a more widespread shift in market dynamics, potentially signaling a significant change in the game's flow or strategic implications.

## Variables

```json
[
  {
    "name": "$\\text{RTI}_t$",
    "meaning": "Regime Transition Index at time $t$",
    "unit": "dimensionless (proportion)"
  },
  {
    "name": "$N$",
    "meaning": "Total number of distinct regime-classification indicators or models",
    "unit": "dimensionless"
  },
  {
    "name": "$S_{i,t}$",
    "meaning": "Regime or state classified by indicator $i$ at time $t$",
    "unit": "dimensionless (categorical label)"
  },
  {
    "name": "$S_{i,t-1}$",
    "meaning": "Regime or state classified by indicator $i$ at time $t-1$",
    "unit": "dimensionless (categorical label)"
  },
  {
    "name": "$\\mathbb{I}(\\cdot)$",
    "meaning": "Indicator function, equals 1 if the condition is true, 0 otherwise",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. At each time step $t$, for each of the $N$ pre-defined regime-classification indicators $i$, determine its current regime $S_{i,t}$.
- 2. For each indicator $i$, compare its current regime $S_{i,t}$ with its regime from the previous time step $S_{i,t-1}$.
- 3. If $S_{i,t} \neq S_{i,t-1}$, assign a value of 1 (transition occurred) for indicator $i$. Otherwise, assign 0 (no transition).
- 4. Sum these values across all $N$ indicators.
- 5. Divide the sum by $N$ to obtain the Regime Transition Index $\text{RTI}_t$ for time $t$.

## Numeric examples

```json
[
  {
    "setup": "Consider $N=5$ regime indicators. At time $t-1$, their regimes were $S_{1,t-1}=\text{Offensive}$, $S_{2,t-1}=\text{High-Pace}$, $S_{3,t-1}=\text{Balanced}$, $S_{4,t-1}=\text{Low-Scoring}$, $S_{5,t-1}=\text{Home-Dominant}$. At time $t$, after a significant event (e.g., a goal), their regimes are $S_{1,t}=\text{Defensive}$, $S_{2,t}=\text{Low-Pace}$, $S_{3,t}=\text{Balanced}$, $S_{4,t}=\text{High-Scoring}$, $S_{5,t}=\text{Away-Dominant}$.",
    "steps": "1. Compare $S_{1,t}$ with $S_{1,t-1}$: $\text{Defensive} \\neq \text{Offensive} \\implies 1$.\n2. Compare $S_{2,t}$ with $S_{2,t-1}$: $\text{Low-Pace} \\neq \text{High-Pace} \\implies 1$.\n3. Compare $S_{3,t}$ with $S_{3,t-1}$: $\text{Balanced} = \text{Balanced} \\implies 0$.\n4. Compare $S_{4,t}$ with $S_{4,t-1}$: $\text{High-Scoring} \\neq \text{Low-Scoring} \\implies 1$.\n5. Compare $S_{5,t}$ with $S_{5,t-1}$: $\text{Away-Dominant} \\neq \text{Home-Dominant} \\implies 1$.\n6. Sum of transitions: $1+1+0+1+1 = 4$.\n7. Calculate RTI: $\\text{RTI}_t = 4/5$.",
    "expected": "$\\text{RTI}_t = 0.8$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Entropy Rate of Markov Chains", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Massey, J.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/TIT.1988.104355", "doi": "10.1109/TIT.1988.104355", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Measuring the unpredictability of football matches", "doi": "", "status": "pending_verification"}
- {"title": "Pollard, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/026404102320684133", "doi": "10.1080/026404102320684133", "status": "pending_verification"}
- {"title": "Regime-Switching Models in Economics and Finance", "doi": "", "status": "pending_verification"}
- {"title": "James D. Hamilton", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511665421", "doi": "10.1017/CBO9780511665421", "status": "pending_verification"}
- {"title": "https://www.cambridge.org/core/books/regimeswitching-models-in-economics-and-finance/121A0F2107775955612F761102923594", "doi": "", "status": "pending_verification"}
- {"title": "Hidden Markov Models for Time Series: An Introduction Using R", "doi": "", "status": "pending_verification"}
- {"title": "Walter Zucchini, Iain L. MacDonald", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9781420097645", "doi": "10.1201/9781420097645", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781420097645", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\text{RTI}_t = \\frac{1}{N} \\sum_{i=1}^{N} \\mathbb{I}(S_{i,t} \\neq S_{i,t-1})",
    "formula_name": "Regime Transition Index"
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
      "qwen/qwen3.7-flash": "\\mathcal{t}_{\\text{index}}(t)=-sum_{ij}\\pi_i(t)p_{ij}\\logp_{ij}",
      "google/gemini-2.5-flash": "\\text{rti}_t=frac{1}{n}sum_{i=1}^{n}\\mathbb{i}(s_{it}\\neqs_{it-1})"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\mathcal{t}_{\\text{index}}$",
        "$\\pi_i(t)$",
        "$p_{ij}$"
      ],
      "google/gemini-2.5-flash": [
        "$\\mathbb{i}(\\cdot)$",
        "$\\text{rti}_t$",
        "$n$",
        "$s_{it-1}$",
        "$s_{it}$"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/026404102320684133",
        "10.1109/tit.1988.104355",
        "authors",
        "doi",
        "entropyrateofmarkovchains",
        "https://doi.org/10.1080/026404102320684133",
        "https://doi.org/10.1109/tit.1988.104355",
        "masseyj.",
        "measuringtheunpredictabilityoffootballmatches",
        "pollardr.",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1017/cbo9780511665421",
        "10.1201/9781420097645",
        "authors",
        "doi",
        "hiddenmarkovmodelsfortimeseries:anintroductionusingr",
        "https://www.cambridge.org/core/books/regimeswitching-models-in-economics-and-finance/121a0f2107775955612f761102923594",
        "https://www.taylorfrancis.com/books/9781420097645",
        "jamesd.hamilton",
        "regime-switchingmodelsineconomicsandfinance",
        "title",
        "url",
        "walterzucchiniiainl.macdonald",
        "year"
      ]
    }
  },
  {
    "field": "formula_class",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "INTERPRETATION_ONLY",
      "google/gemini-2.5-flash": "STANDARD_SCIENTIFIC"
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "Index $\\approx 0.57$ nats (moderate instability).",
      "google/gemini-2.5-flash": "$\\text{RTI}_t = 0.8$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

