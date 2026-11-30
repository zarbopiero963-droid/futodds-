# I37 — Data Confidence Score

- Family: `INDICATOR`
- Category: Original 37
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`

## Equation

$$
C = f(N, Q, R, T, S)
$$

## Derivation

A Data Confidence Score ($C$) is a composite metric designed to quantify the reliability and trustworthiness of a given dataset or a specific data point. It is not a single, universally defined mathematical formula but rather a conceptual framework that combines multiple factors influencing data quality. The core idea is that the utility and validity of any analysis or prediction depend heavily on the underlying data. A confidence score provides a quantitative assessment of this dependency. The derivation involves identifying key dimensions of data quality and then aggregating measures related to these dimensions into a single score. These dimensions typically include the volume of data ($N$), the intrinsic quality or accuracy of individual data points ($Q$), the recency of the data ($R$), the consistency or temporal stability ($T$), and the source reliability ($S$). The function $f$ is usually a weighted sum or a more complex aggregation function, often normalized to a specific range (e.g., 0-1 or 0-100). The specific form of $f$ and the exact metrics for $N, Q, R, T, S$ are domain-specific and often proprietary or tailored to the application.

## Variables

```json
[
  {
    "name": "C",
    "meaning": "Data Confidence Score",
    "unit": "dimensionless (typically normalized to [0,1] or [0,100])"
  },
  {
    "name": "N",
    "meaning": "Data Volume/Quantity",
    "unit": "dimensionless (e.g., number of observations, matches, events)"
  },
  {
    "name": "Q",
    "meaning": "Data Quality/Accuracy",
    "unit": "dimensionless (e.g., percentage of complete records, error rate)"
  },
  {
    "name": "R",
    "meaning": "Data Recency",
    "unit": "dimensionless (e.g., inverse of age, recency score)"
  },
  {
    "name": "T",
    "meaning": "Data Consistency/Temporal Stability",
    "unit": "dimensionless (e.g., variance over time, consistency score)"
  },
  {
    "name": "S",
    "meaning": "Source Reliability",
    "unit": "dimensionless (e.g., trust score of data provider, number of independent sources)"
  }
]
```

## Theoretical algorithm

- 1. **Define Components:** Identify the key dimensions of data quality relevant to the application (e.g., volume, accuracy, recency, consistency, source).
- 2. **Quantify Components:** For each identified dimension, define a specific metric and a method to quantify it from the available data. For example:
    *   $N$: Number of observations, number of matches, or number of events.
    *   $Q$: Percentage of non-missing values, percentage of values within expected ranges, or a calculated error rate.
    *   $R$: Time elapsed since the most recent data point, or an average age of data points.
    *   $T$: Variance or standard deviation of a key metric over time, or a measure of agreement across different time periods.
    *   $S$: A pre-assigned reliability score for the data source, or a count of corroborating sources.
- 3. **Normalize Components:** Apply normalization functions to each quantified component to scale them to a common range (e.g., [0,1]). This ensures that components with different natural scales do not disproportionately influence the final score.
- 4. **Aggregate Components:** Combine the normalized component scores using an aggregation function $f$. A common approach is a weighted sum: $C = w_N \cdot N' + w_Q \cdot Q' + w_R \cdot R' + w_T \cdot T' + w_S \cdot S'$, where $N', Q', R', T', S'$ are the normalized scores and $w_i$ are the weights.
- 5. **Final Scaling (Optional):** If desired, scale the final aggregated score to a specific range (e.g., 0-100).

## Numeric examples

```json
[
  {
    "setup": "Assume a simplified Data Confidence Score model: $C = 0.4 \\cdot N' + 0.3 \\cdot Q' + 0.3 \\cdot R'$, where $N'$ is normalized volume, $Q'$ is normalized quality, and $R'$ is normalized recency. Scores are normalized to [0,1].\n\nFor a specific dataset:\n- Raw Volume: 1000 matches. Normalized $N' = 0.8$ (e.g., 1000 is 80% of the maximum possible volume).\n- Raw Quality: 95% complete records. Normalized $Q' = 0.95$.\n- Raw Recency: Most recent match 1 week ago. Normalized $R' = 0.7$ (e.g., 1 week ago maps to 0.7 on a scale where 'today' is 1 and '1 month ago' is 0).",
    "steps": "1. Normalized Volume ($N'$) = 0.8\n2. Normalized Quality ($Q'$) = 0.95\n3. Normalized Recency ($R'$) = 0.7\n4. Calculate $C = (0.4 \\cdot 0.8) + (0.3 \\cdot 0.95) + (0.3 \\cdot 0.7)$\n   $C = 0.32 + 0.285 + 0.21$",
    "expected": "$C = 0.815$. This score of 0.815 (or 81.5%) indicates a relatively high level of confidence in the data, driven by good volume and quality, with moderate recency."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian Data Analysis", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Andrew Gelman", "doi": "", "status": "pending_verification"}
- {"title": "John B. Carlin", "doi": "", "status": "pending_verification"}
- {"title": "Hal S. Stern", "doi": "", "status": "pending_verification"}
- {"title": "David B. Dunson", "doi": "", "status": "pending_verification"}
- {"title": "Aki Vehtari", "doi": "", "status": "pending_verification"}
- {"title": "Donald B. Rubin", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/bia139", "doi": "10.1201/bia139", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.taylorfrancis.com/books/9781003278011/bayesian-data-analysis-andrew-gelman-john-carlin-hal-stern-david-dunson-aki-vehtari-donald-rubin", "doi": "", "status": "pending_verification"}
- {"title": "Model Selection and Multimodel Inference: A Practical Information-Theoretic Approach", "doi": "", "status": "pending_verification"}
- {"title": "Kenneth P. Burnham", "doi": "", "status": "pending_verification"}
- {"title": "David R. Anderson", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4612-0618-1", "doi": "10.1007/978-1-4612-0618-1", "status": "pending_verification"}
- {"title": "Data Quality: Concepts, Methodologies and Techniques", "doi": "", "status": "pending_verification"}
- {"title": "M. J. Eppler", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-3-540-34442-1", "doi": "10.1007/978-3-540-34442-1", "status": "pending_verification"}
- {"title": "Data Quality Assessment", "doi": "", "status": "pending_verification"}
- {"title": "T. Redman", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-1-4615-2603-1", "doi": "10.1007/978-1-4615-2603-1", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "C = f(N, Q, R, T, S)",
    "formula_name": "Data Confidence Score"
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
      "qwen/qwen3.7-flash": "\\text{dcs}=frac{\\mathcal{l}(d|h_1)p(h_1)}{\\mathcal{l}(d|h_1)p(h_1)+\\mathcal{l}(d|h_0)p(h_0)}",
      "google/gemini-2.5-flash": "c=f(nqrts)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "d",
        "dcs",
        "h_0",
        "h_1",
        "p(h_0)",
        "p(h_1)"
      ],
      "google/gemini-2.5-flash": [
        "c",
        "n",
        "q",
        "r",
        "s",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-1-4612-0618-1",
        "10.1201/bia139",
        "akivehtari",
        "andrewgelman",
        "authors",
        "bayesiandataanalysis",
        "davidb.dunson",
        "davidr.anderson",
        "doi",
        "donaldb.rubin",
        "hals.stern",
        "https://link.springer.com/book/10.1007/978-1-4612-0618-1",
        "https://www.taylorfrancis.com/books/9781003278011/bayesian-data-analysis-andrew-gelman-john-carlin-hal-stern-david-dunson-aki-vehtari-donald-rubin",
        "johnb.carlin",
        "kennethp.burnham",
        "modelselectionandmultimodelinference:apracticalinformation-theoreticapproach",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1007/978-1-4615-2603-1",
        "10.1007/978-3-540-34442-1",
        "authors",
        "dataquality:conceptsmethodologiesandtechniques",
        "dataqualityassessment",
        "doi",
        "m.j.eppler",
        "t.redman",
        "title",
        "year"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "DCS \\u2248 0.954",
      "google/gemini-2.5-flash": "$C = 0.815$. This score of 0.815 (or 81.5%) indicates a relatively high level of confidence in the data, driven by good volume and quality, with moderate recency."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

