# 305 — League Predictability Index (Entropy-Based)

- Family: `MATH_CALCULATION`
- Category: Validazione statistica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`

## Equation

$$
\mathcal{P}_{\text{league}} = 1 - \frac{\frac{1}{M}\sum_{m=1}^{M} H\big(\mathbf{p}^{(m)}\big)}{\log_2(|\mathcal{O}|)}
$$

## Derivation

Predictability in competitive leagues is inversely related to the informational uncertainty of match outcomes. Let $\mathcal{O}$ be the discrete outcome space (e.g., Home Win, Draw, Away Win) with cardinality $|\mathcal{O}|$. For each match $m$, let $\mathbf{p}^{(m)} = (p_1^{(m)}, p_2^{(m)}, p_3^{(m)})$ denote calibrated probabilities assigned prior to kickoff. The Shannon entropy $H(\mathbf{p}^{(m)}) = -\sum_{o \in \mathcal{O}} p_o^{(m)} \log_2 p_o^{(m)}$ quantifies match-level uncertainty. Averaging over $M$ matches yields the league-wide expected uncertainty. Normalizing by the maximum possible entropy $\log_2(|\mathcal{O}|)$ (achieved under uniform priors) maps the index to $[0,1]$. Values near 1 indicate highly predictable leagues (low entropy relative to ceiling); values near 0 indicate maximum unpredictability. This formulation aligns with information-theoretic foundations of competitive balance and forecasting skill assessment.

## Variables

```json
[
  {
    "name": "$\\mathcal{P}_{\\text{league}}$",
    "meaning": "League predictability score",
    "unit": "dimensionless [0,1]"
  },
  {
    "name": "$M$",
    "meaning": "Total number of matches evaluated",
    "unit": "count"
  },
  {
    "name": "$\\mathbf{p}^{(m)}$",
    "meaning": "Calibrated outcome probability vector for match $m$",
    "unit": "probability"
  },
  {
    "name": "$|\\mathcal{O}|$",
    "meaning": "Size of outcome alphabet",
    "unit": "count"
  }
]
```

## Theoretical algorithm

- 1. Collect pre-match probability vectors $\mathbf{p}^{(m)}$ for all $M$ fixtures.
- 2. Apply Laplace smoothing: $\tilde{p}_o^{(m)} = (p_o^{(m)} + \epsilon)/Z_m$.
- 3. Compute per-match entropy: $H^{(m)} = -\sum_o \tilde{p}_o^{(m)} \log_2 \tilde{p}_o^{(m)}$.
- 4. Average entropies: $\bar{H} = \frac{1}{M}\sum_m H^{(m)}$.
- 5. Normalize: $\mathcal{P}_{\text{league}} = 1 - \bar{H}/\log_2(|\mathcal{O}|)$.
- 6. Report score alongside calibration metrics (ECE, Brier) for robustness.

## Numeric examples

```json
[
  {
    "setup": "3-match mini-league, $|\\mathcal{O}|=3$. Probabilities: $\\mathbf{p}^{(1)}=(0.8,0.1,0.1)$, $\\mathbf{p}^{(2)}=(0.5,0.3,0.2)$, $\\mathbf{p}^{(3)}=(0.3,0.4,0.3)$. $\\epsilon=10^{-6}$.",
    "steps": "Entropies: $H^{(1)}\\approx0.473$, $H^{(2)}\\approx1.485$, $H^{(3)}\\approx1.578$. Mean $\\bar{H}\\approx1.179$. Max entropy $\\log_2(3)\\approx1.585$. $\\mathcal{P}=1-(1.179/1.585)=0.256$.",
    "expected": "Predictability index $\\approx 0.26$, indicating moderate unpredictability"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Information Theory, Inference, and Learning Algorithms", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "MacKay, D.J.C.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1017/CBO9780511804779", "doi": "10.1017/CBO9780511804779", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Competitive Balance in Sports Leagues: An Introduction", "doi": "", "status": "pending_verification"}
- {"title": "Szymanski, S., Kuennel, S.", "doi": "", "status": "pending_verification"}
- {"title": "10.1257/0895330041720036", "doi": "10.1257/0895330041720036", "status": "pending_verification"}

## Scientific resolution

Single-model theoretical draft only; awaiting or lacking a second opinion. Not a scientific certification.

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

