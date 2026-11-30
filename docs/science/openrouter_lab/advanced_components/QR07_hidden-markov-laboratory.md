# QR07 — Hidden Markov Model

- Family: `SCIENTIFIC_COMPONENT`
- Category: Quantitative Research
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `google/gemini-2.5-flash`, `deepseek/deepseek-r1-0528`

## Equation

$$
p(\mathbf{z}_{1:T}, \mathbf{x}_{1:T}) = p(z_1) \prod_{t=2}^T p(z_t | z_{t-1}) \prod_{t=1}^T p(x_t | z_t)
$$

## Derivation

Derivation follows the Markov property and conditional independence:\\1. Initial state distribution: $p(z_1)$\\2. State transition chain: $\prod_{t=2}^T p(z_t | z_{t-1})$ (Markov property)\\3. Emission probabilities: $\prod_{t=1}^T p(x_t | z_t)$ (conditional independence given hidden state)\\Combined via chain rule: $p(\mathbf{z},\mathbf{x}) = p(z_1)p(\mathbf{x}_1|z_1) \prod_{t=2}^T p(z_t|z_{t-1})p(\mathbf{x}_t|z_t)$

## Variables

```json
[
  {
    "name": "z_t",
    "meaning": "Hidden state at time t",
    "unit": "Discrete (dimensionless)"
  },
  {
    "name": "x_t",
    "meaning": "Observed variable at time t",
    "unit": "Continuous or discrete (domain-specific)"
  },
  {
    "name": "T",
    "meaning": "Total time steps",
    "unit": "Dimensionless"
  }
]
```

## Theoretical algorithm

- 1. Initialize forward variable $\alpha_1(i) = \pi_i b_i(x_1)$
- 2. Forward recursion: $\alpha_t(j) = b_j(x_t) \sum_{i=1}^K \alpha_{t-1}(i) A_{ij}$ for $t=2..T$
- 3. Initialize backward variable $\beta_T(i) = 1$
- 4. Backward recursion: $\beta_t(i) = \sum_{j=1}^K A_{ij} b_j(x_{t+1}) \beta_{t+1}(j)$ for $t=T-1..1$
- 5. State posterior: $\gamma_t(i) = \frac{\alpha_t(i)\beta_t(i)}{\sum_{j=1}^K \alpha_t(j)\beta_t(j)}$
- 6. Pairwise posterior: $\xi_{t}(i,j) = \frac{\alpha_t(i) A_{ij} b_j(x_{t+1}) \beta_{t+1}(j)}{\sum_{i,j} \alpha_t(i) A_{ij} b_j(x_{t+1}) \beta_{t+1}(j)}$

## Numeric examples

```json
[
  {
    "setup": "2-state HMM: $\\pi = [0.6, 0.4]$, $A = [[0.7,0.3],[0.4,0.6]]$, $B = [[0.9,0.1],[0.2,0.8]]$ (emission probabilities for binary x). Observation sequence: [1,1,0]",
    "steps": "1. $\\alpha_1(1) = 0.6*0.9=0.54$, $\\alpha_1(2)=0.4*0.2=0.08$\\\\2. $\\alpha_2(1)=0.9*(0.54*0.7 + 0.08*0.4)=0.9*0.41=0.369$\\\\3. $\\alpha_2(2)=0.2*(0.54*0.3 + 0.08*0.6)=0.2*0.21=0.042$\\\\4. $\\alpha_3(1)=0.1*(0.369*0.7 + 0.042*0.4)=0.1*0.2775=0.02775$\\\\5. $\\alpha_3(2)=0.8*(0.369*0.3 + 0.042*0.6)=0.8*0.1395=0.1116$",
    "expected": "Sequence likelihood: $0.02775 + 0.1116 = 0.13935$; State posteriors at t=3: $\\gamma_3(1)=0.02775/0.13935\\approx0.199$, $\\gamma_3(2)\\approx0.801$"
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Lawrence R. Rabiner", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/5.13537", "doi": "10.1109/5.13537", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/13537", "doi": "", "status": "pending_verification"}
- {"title": "10.1109/5.18626", "doi": "10.1109/5.18626", "status": "pending_verification"}
- {"title": "https://ieeexplore.ieee.org/document/18626", "doi": "", "status": "pending_verification"}
- {"title": "Speech and Language Processing: An Introduction to Natural Language Processing, Computational Linguistics, and Speech Recognition", "doi": "", "status": "pending_verification"}
- {"title": "Daniel Jurafsky, James H. Martin", "doi": "", "status": "pending_verification"}
- {"title": "https://web.stanford.edu/~jurafsky/slp3/ed3book.pdf", "doi": "", "status": "pending_verification"}
- {"title": "Rabiner, Lawrence R.", "doi": "", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "google/gemini-2.5-flash",
    "equation_latex": "\\begin{aligned}\n\\text{An HMM is defined by the tuple } \\lambda = (A, B, \\pi)\n\\text{where:}\n\\\\ A &= \\{a_{ij}\\} \\text{ is the state transition probability matrix, } a_{ij} = P(q_t = S_j | q_{t-1} = S_i)\n\\\\ B &= \\{b_j(k)\\} \\text{ is the observation emission probability matrix, } b_j(k) = P(o_t = V_k | q_t = S_j)\n\\\\ \\pi &= \\{\\pi_i\\} \\text{ is the initial state distribution, } \\pi_i = P(q_1 = S_i)\n\\end{aligned}",
    "formula_name": "Hidden Markov Model (HMM)"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "p(\\mathbf{z}_{1:T}, \\mathbf{x}_{1:T}) = p(z_1) \\prod_{t=2}^T p(z_t | z_{t-1}) \\prod_{t=1}^T p(x_t | z_t)",
    "formula_name": "Hidden Markov Model"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}p(o|lambda)&=sum_{q}p(oq|lambda)\\\\&=sum_{q_1=1}^n\\dotssum_{q_t=1}^n\\pi_{q_1}b_{q_1}(o_1)a_{q_1q_2}b_{q_2}(o_2)\\dotsa_{q_{t-1}q_t}b_{q_t}(o_t)\\\\\\text{where}b_k(o_t)&=frac{1}{\\sqrt{2\\pisigma_k^2}}\\exp(-frac{(o_t-mu_k)^2}{2sigma_k^2})\\end{aligned}",
      "google/gemini-2.5-flash": "\\begin{aligned}\\text{anhmmisdefinedbythetuple}lambda=(ab\\pi)\\text{where:}\\\\a&=\\{a_{ij}\\}\\text{isthestatetransitionprobabilitymatrix}a_{ij}=p(q_t=s_j|q_{t-1}=s_i)\\\\b&=\\{b_j(k)\\}\\text{istheobservationemissionprobabilitymatrix}b_j(k)=p(o_t=v_k|q_t=s_j)\\\\\\pi&=\\{\\pi_i\\}\\text{istheinitialstatedistribution}\\pi_i=p(q_1=s_i)\\end{aligned}",
      "deepseek/deepseek-r1-0528": "p(\\mathbf{z}_{1:t}\\mathbf{x}_{1:t})=p(z_1)\\prod_{t=2}^tp(z_t|z_{t-1})\\prod_{t=1}^tp(x_t|z_t)"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\pi",
        "a",
        "b",
        "n",
        "o",
        "q",
        "t"
      ],
      "google/gemini-2.5-flash": [
        "$m$",
        "$n$",
        "$o_t$",
        "$q_t$",
        "$s_i$",
        "$t$",
        "$v_k$"
      ],
      "deepseek/deepseek-r1-0528": [
        "t",
        "x_t",
        "z_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1109/5.13537",
        "atutorialonhiddenmarkovmodelsandselectedapplicationsinspeechrecognition",
        "authors",
        "doi",
        "https://ieeexplore.ieee.org/document/13537",
        "lawrencer.rabiner",
        "title",
        "url",
        "year"
      ],
      "google/gemini-2.5-flash": [
        "10.1109/5.18626",
        "atutorialonhiddenmarkovmodelsandselectedapplicationsinspeechrecognition",
        "authors",
        "danieljurafskyjamesh.martin",
        "doi",
        "https://ieeexplore.ieee.org/document/18626",
        "https://web.stanford.edu/~jurafsky/slp3/ed3book.pdf",
        "lawrencer.rabiner",
        "speechandlanguageprocessing:anintroductiontonaturallanguageprocessingcomputationallinguisticsandspeechrecognition",
        "title",
        "url",
        "year"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1109/5.18626",
        "atutorialonhiddenmarkovmodelsandselectedapplicationsinspeechrecognition",
        "authors",
        "doi",
        "https://doi.org/10.1109/5.18626",
        "rabinerlawrencer.",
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
      "qwen/qwen3.7-flash": "Likelihood value between 0 and 1, representing fit quality.",
      "google/gemini-2.5-flash": "The probability of the observed sequence $O$ is the sum of the final forward probabilities:\n$P(O | \\lambda) = \\alpha_3(S_1) + \\alpha_3(S_2) = 0.02904 + 0.004572 = 0.033612$",
      "deepseek/deepseek-r1-0528": "Sequence likelihood: $0.02775 + 0.1116 = 0.13935$; State posteriors at t=3: $\\gamma_3(1)=0.02775/0.13935\\approx0.199$, $\\gamma_3(2)\\approx0.801$"
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

