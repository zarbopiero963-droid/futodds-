# 324 — HT/2H/FT Consistency Engine (theoretical consistency of half-time, second-half and full-time outcome joint probabilities)

- Family: `MATH_CALCULATION`
- Category: Validazione temporale e coerenza matematica
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
\mathbf{P}_{\mathrm{HT/FT}} = \left[p_{ij}\right]_{i,j\in\{H,D,A\}}, \quad p_{ij} = \Pr(\mathrm{HT}=i,\ \mathrm{FT}=j), \quad \sum_{i,j} p_{ij}=1, \quad p_{ij}\ge 0.
\qquad
\mathrm{FT}=j \;\Leftrightarrow\; \mathrm{HT}\oplus\mathrm{2H}=j,\ \text{where } \mathbf{P}_{\mathrm{2H}}(k\mid i)=\Pr(\mathrm{2H}=k\mid \mathrm{HT}=i).
\qquad
\text{Coherence constraints: } p_{\cdot\cdot}\text{ must satisfy } \sum_i p_{ij}=\Pr(\mathrm{FT}=j),\ \sum_j p_{ij}=\Pr(\mathrm{HT}=i).
$$

## Derivation

1) Let the match outcome be decomposed into two sub-games: first half (HT) and second half (2H), with goal counts G_1 and G_2. 2) Define the 3-valued outcome map s(x)=\mathrm{sign}(x_{home}-x_{away})\in\{H,D,A\} applied to G_1 (HT) and to G_1+G_2 (FT). 3) The HT/FT joint table is the pushforward of the joint law of (G_1,G_2) under the map (G_1, G_1+G_2)\mapsto(s(G_1),s(G_1+G_2)). 4) Hence p_{ij}=\sum_{(g_1,g_2)\in A_{ij}}\Pr(G_1=g_1,G_2=g_2), A_{ij}=\{(g_1,g_2): s(g_1)=i,\ s(g_1+g_2)=j\}. 5) Consistency: marginals must equal the HT-1X2 and FT-1X2 implied probabilities; the engine checks that the 3x3 table is non-negative, sums to 1, and has marginals within tolerance of the univariate models. Each marginal condition is a linear constraint on the vector p, so feasibility is a linear-programming (polytope membership) problem.

## Variables

```json
[
  {
    "name": "G_1",
    "meaning": "goals scored in first half (both teams)",
    "unit": "goals (count)"
  },
  {
    "name": "G_2",
    "meaning": "goals scored in second half",
    "unit": "goals (count)"
  },
  {
    "name": "p_{ij}",
    "meaning": "joint probability HT outcome i and FT outcome j",
    "unit": "dimensionless probability"
  },
  {
    "name": "s(.)",
    "meaning": "sign map to {H,D,A} from goal difference",
    "unit": "categorical"
  }
]
```

## Theoretical algorithm

- 1. Obtain univariate marginal distributions for HT-1X2 and FT-1X2 from the upstream model.
- 2. Construct the underlying (G_1,G_2) joint law under the chosen count model (e.g. bivariate Poisson).
- 3. Compute p_{ij} by summing the joint mass over the sets A_{ij}.
- 4. Verify p_{ij}\ge -epsilon, |\sum p_{ij}-1|\le epsilon.
- 5. Verify row and column sums match the univariate marginals within epsilon.
- 6. If marginals are supplied from external sources, solve the feasibility LP: find p\ge0 with prescribed marginals; report infeasibility as a consistency violation.
- 7. Report the consistency residual norm and the set of violated constraints.

## Numeric examples

```json
[
  {
    "setup": "Independent Poisson, lambda_1=0.9 (HT), lambda_2=1.0 (2H); compute p_{HH} (HT home lead, FT home win).",
    "steps": "Under independence, the event HT=H and FT=H is {G_1 diff >=1 and G_1+G_2 diff >=1}. Approximating with the first-half home-lead probability ~0.30 and the conditional probability that the lead is retained in the second half ~0.80 gives p_{HH}~0.30 x 0.80 = 0.24.",
    "expected": "p_{HH}~0.24; row sums reproduce Pr(HT=H)~0.30; the table is coherent if the other rows also sum correctly."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling scoring rates in association football with small samples", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M.J., Coles, S.G.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1080/00401706.1997.10484607", "doi": "10.1080/00401706.1997.10484607", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "Bayesian regression models for predicting football results", "doi": "", "status": "pending_verification"}
- {"title": "Raftery, A.E., Madigan, D., Volinsky, C.T.", "doi": "", "status": "pending_verification"}
- {"title": "10.1214/11-STS378", "doi": "10.1214/11-STS378", "status": "pending_verification"}
- {"title": "Analysis of sports data by using bivariate Poisson models", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., and Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00366", "doi": "10.1111/1467-9884.00366", "status": "pending_verification"}
- {"title": "Modelling football match results and the efficiency of fixed-odds betting", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., and Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9876.00065", "doi": "10.1111/1467-9876.00065", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "\\mathbf{P}_{\\mathrm{HT/FT}} = \\left[p_{ij}\\right]_{i,j\\in\\{H,D,A\\}}, \\quad p_{ij} = \\Pr(\\mathrm{HT}=i,\\ \\mathrm{FT}=j), \\quad \\sum_{i,j} p_{ij}=1, \\quad p_{ij}\\ge 0.\n\\qquad\n\\mathrm{FT}=j \\;\\Leftrightarrow\\; \\mathrm{HT}\\oplus\\mathrm{2H}=j,\\ \\text{where } \\mathbf{P}_{\\mathrm{2H}}(k\\mid i)=\\Pr(\\mathrm{2H}=k\\mid \\mathrm{HT}=i).\n\\qquad\n\\text{Coherence constraints: } p_{\\cdot\\cdot}\\text{ must satisfy } \\sum_i p_{ij}=\\Pr(\\mathrm{FT}=j),\\ \\sum_j p_{ij}=\\Pr(\\mathrm{HT}=i).",
    "formula_name": "HT/2H/FT Consistency Engine (theoretical consistency of half-time, second-half and full-time outcome joint probabilities)"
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
      "qwen/qwen3.7-flash": "p(\\text{ft}=k)=sum_{i\\in\\mathcal{s}}sum_{j\\in\\mathcal{s}}q_{ij}^{2h}\\cdotp_i^{\\text{ht}}\\quadk\\in\\mathcal{s}",
      "anthropic/claude-haiku-5.5": "\\mathbf{p}_{\\mathrm{ht/ft}}=[p_{ij}]_{ij\\in\\{hda\\}}\\quadp_{ij}=\\pr(\\mathrm{ht}=i\\\\mathrm{ft}=j)\\quadsum_{ij}p_{ij}=1\\quadp_{ij}\\ge0.\\qquad\\mathrm{ft}=j\\rightarrow\\\\mathrm{ht}\\oplus\\mathrm{2h}=j\\\\text{where}\\mathbf{p}_{\\mathrm{2h}}(k\\midi)=\\pr(\\mathrm{2h}=k\\mid\\mathrm{ht}=i).\\qquad\\text{coherenceconstraints:}p_{\\cdot\\cdot}\\text{mustsatisfy}sum_ip_{ij}=\\pr(\\mathrm{ft}=j)\\sum_jp_{ij}=\\pr(\\mathrm{ht}=i)."
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "\\mathcal{s}",
        "p(ft=k)",
        "p_i^{ht}",
        "q_{ij}^{2h}"
      ],
      "anthropic/claude-haiku-5.5": [
        "g_1",
        "g_2",
        "p_{ij}",
        "s(.)"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1080/00401706.1997.10484607",
        "10.1214/11-sts378",
        "authors",
        "bayesianregressionmodelsforpredictingfootballresults",
        "dixonm.j.coless.g.",
        "doi",
        "https://doi.org/10.1080/00401706.1997.10484607",
        "https://doi.org/10.1214/11-sts378",
        "modellingscoringratesinassociationfootballwithsmallsamples",
        "rafterya.e.madigand.volinskyc.t.",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1111/1467-9876.00065",
        "10.1111/1467-9884.00366",
        "analysisofsportsdatabyusingbivariatepoissonmodels",
        "authors",
        "dixonm.j.andcoless.g.",
        "doi",
        "https://doi.org/10.1111/1467-9876.00065",
        "https://doi.org/10.1111/1467-9884.00366",
        "karlisd.andntzoufrasi.",
        "modellingfootballmatchresultsandtheefficiencyoffixed-oddsbetting",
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
      "qwen/qwen3.7-flash": "p^{FT}_{implied} = [0.395, 0.315, 0.290]. Consistency holds if direct FT estimate falls within epsilon of this vector.",
      "anthropic/claude-haiku-5.5": "p_{HH}~0.24; row sums reproduce Pr(HT=H)~0.30; the table is coherent if the other rows also sum correctly."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

