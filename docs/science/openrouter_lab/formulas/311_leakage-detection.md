# 311 — Leakage Detection (Feature-Target Correlation Audit)

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `IMPLEMENTED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
D_{\text{leak}} = \max_{j \in \mathcal{F}_{\text{future}}} \left| \rho(X_j, Y) \right| > \tau_{\text{thresh}}
$$

## Derivation

Data leakage occurs when a feature $X_j$ contains information about the target variable $Y$ that would not be available at prediction time. Mathematically, this violates the causal ordering $t_{\text{feature}} < t_{\text{prediction}}$. We detect this by auditing the correlation between features labeled as 'future' or 'post-event' and the target. Under the null hypothesis of no leakage, $\rho(X_j, Y)$ should be statistically indistinguishable from zero (or consistent with noise). If $|\rho|$ exceeds a threshold $\tau_{\text{thresh}}$, it indicates that $X_j$ is either a proxy for the outcome or directly derived from it. The Pearson correlation coefficient $\rho$ is used here for linear relationships, though mutual information can capture non-linear leakage. The set $\mathcal{F}_{\text{future}}$ contains features known to be unavailable pre-match.

## Variables

```json
[
  {
    "name": "D_leak",
    "meaning": "Detection statistic indicating maximum leakage magnitude",
    "unit": "dimensionless"
  },
  {
    "name": "\\rho",
    "meaning": "Pearson correlation coefficient between feature j and target Y",
    "unit": "dimensionless [-1, 1]"
  },
  {
    "name": "X_j",
    "meaning": "Feature vector component j",
    "unit": "domain-specific"
  },
  {
    "name": "Y",
    "meaning": "Target variable (outcome)",
    "unit": "domain-specific"
  },
  {
    "name": "\\tau_thresh",
    "meaning": "Significance threshold for leakage detection",
    "unit": "dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Partition features into $\mathcal{F}_{\text{past}}$ (available pre-match) and $\mathcal{F}_{\text{future}}$ (unavailable pre-match).
- 2. For each feature $X_j \in \mathcal{F}_{\text{future}}$, calculate the correlation $\rho(X_j, Y)$ against the target.
- 3. Perform a statistical significance test (e.g., t-test for correlation) to ensure the correlation is not due to random chance.
- 4. Compare the absolute correlation $|\rho|$ against $\tau_{\text{thresh}}$.
- 5. If any $|\rho| > \tau_{\text{thresh}}$, flag $X_j$ as leaked.
- 6. Remove flagged features from the training pipeline and re-evaluate.

## Numeric examples

```json
[
  {
    "setup": "Feature X_future is 'Final Score Margin'. Target Y is 'Win/Loss'. N=1000 matches.",
    "steps": "Calculate $\\rho(X_{\\text{future}}, Y)$. Since Final Score determines Win/Loss, $\\rho \\approx 1.0$. Threshold $\\tau = 0.2$. $1.0 > 0.2$.",
    "expected": "Flagged as severe leakage. Feature must be removed."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Data Leakage in Machine Learning", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Kohavi, R.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1145/2347736.2347746", "doi": "10.1145/2347736.2347746", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://www.kaggle.com/competitions/discussion/2347746", "doi": "", "status": "pending_verification"}
- {"title": "Avoiding Data Leakage in Predictive Modeling", "doi": "", "status": "pending_verification"}
- {"title": "McElreath, R.", "doi": "", "status": "pending_verification"}
- {"title": "10.1201/9780429029903", "doi": "10.1201/9780429029903", "status": "pending_verification"}
- {"title": "https://bookdown.org/rmcelreath/statrethink/", "doi": "", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

