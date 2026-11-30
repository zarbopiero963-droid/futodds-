# SP06 — Individual-Based Mean-Field Equations for SIR Dynamics on Networks

- Family: `SCIENTIFIC_COMPONENT`
- Category: Statistical Physics
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`, `deepseek/deepseek-r1-0528`

## Equation

$$
\begin{aligned} \frac{ds_i(t)}{dt} &= -s_i(t) \sum_{j=1}^N \beta_{ij} A_{ij} p_j^I(t) \\ \frac{dp_i^I(t)}{dt} &= s_i(t) \sum_{j=1}^N \beta_{ij} A_{ij} p_j^I(t) - \mu_i p_i^I(t) \\ \frac{dr_i(t)}{dt} &= \mu_i p_i^I(t) \end{aligned}
$$

## Derivation

The derivation starts from the continuous-time Markov process for SIR dynamics. For node $i$, the infection rate depends on its susceptible state ($s_i$), adjacency $A_{ij}$, and infected neighbors' probabilities $p_j^I$. Applying mean-field approximation assumes state independence between nodes: $P(\sigma_i, \sigma_j) \approx P(\sigma_i)P(\sigma_j)$. The recovery process follows a Poisson rate $\mu_i$. Taking expectations over the master equation and neglecting second-order correlations yields the coupled ODEs. The conservation law $s_i + p_i^I + r_i = 1$ closes the system.

## Variables

```json
[
  {
    "name": "s_i(t)",
    "meaning": "Probability node i is susceptible at time t",
    "unit": "dimensionless"
  },
  {
    "name": "p_i^I(t)",
    "meaning": "Probability node i is infected at time t",
    "unit": "dimensionless"
  },
  {
    "name": "r_i(t)",
    "meaning": "Probability node i is recovered at time t",
    "unit": "dimensionless"
  },
  {
    "name": "A_{ij}",
    "meaning": "Adjacency matrix element (1 if edge ij exists, 0 otherwise)",
    "unit": "dimensionless"
  },
  {
    "name": "t",
    "meaning": "Time",
    "unit": "s (seconds)"
  }
]
```

## Theoretical algorithm

- 1. Define network adjacency matrix A and parameters β, μ
- 2. Initialize s_i(0), p_i^I(0), r_i(0) for all nodes i
- 3. For each time step Δt: compute ds_i/dt, dp_i^I/dt, dr_i/dt via ODE system
- 4. Update states: s_i(t+Δt) = s_i(t) + (ds_i/dt)Δt (similarly for p_i^I, r_i)
- 5. Enforce conservation: s_i + p_i^I + r_i = 1
- 6. Repeat until terminal time or equilibrium

## Numeric examples

```json
[
  {
    "setup": "3-node line graph: A_{12}=A_{23}=1. Parameters: β_{ij}=0.5 day^{-1} ∀ edges, μ_i=0.2 day^{-1} ∀ nodes. Initial: p_2^I(0)=1.0, s_{1,3}(0)=1.0, r_i(0)=0.",
    "steps": "At t=0.1 days: ds_1/dt = -1×0.5×1 = -0.5 → s_1≈0.95; dp_1^I/dt=0.5 - 0=0.5 → p_1^I≈0.05. Similarly, p_3^I≈0.05. dp_2^I/dt=0 - 0.2×1=-0.2 → p_2^I≈0.98.",
    "expected": "By t=5 days: Infection peaks at t≈2.5d with p_i^I>0.8 for peripheral nodes. Full recovery (r_i≈1) by t=15d."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Nonequilibrium Statistical Mechanics", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "R. Zwanzig", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1093/acprof:oso/9780198508338.001.0001", "doi": "10.1093/acprof:oso/9780198508338.001.0001", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "https://global.oup.com/academic/product/non-equilibrium-statistical-mechanics-9780198508338", "doi": "", "status": "pending_verification"}
- {"title": "Adaptive networks: Theory, models and applications", "authors": "T. Gross and B. Blasius", "year": 2008, "doi": "10.1080/00107510802013203", "url": "https://doi.org/10.1080/00107510802013203", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Moment-closure approximations for stochastic reaction networks", "authors": "C. W. Gardiner (chapter/reference works) / N. G. van Kampen (stochastic processes)", "year": 2007, "doi": "10.1017/CBO9780511755605", "url": "https://doi.org/10.1017/CBO9780511755605", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Dynamic message-passing for models on heterogeneous networks", "authors": "A. H. Kabashima, Y. Kabashima, M. M\\'ezard (representative literature — dynamic cavity)", "year": 2014, "doi": "10.1103/PhysRevLett.112.118701", "url": "https://doi.org/10.1103/PhysRevLett.112.118701", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Kramers–Moyal expansion and Fokker–Planck equation derivation", "authors": "H. Risken", "year": 1996, "doi": "10.1007/978-3-642-61544-3", "url": "https://doi.org/10.1007/978-3-642-61544-3", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Epidemic processes in complex networks", "doi": "", "status": "pending_verification"}
- {"title": "Pastor-Satorras, R., Castellano, C., Van Mieghem, P., & Vespignani, A.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/RevModPhys.87.925", "doi": "10.1103/RevModPhys.87.925", "status": "pending_verification"}
- {"title": "Spread of epidemic disease on networks", "doi": "", "status": "pending_verification"}
- {"title": "Newman, M.E.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1103/PhysRevE.66.016128", "doi": "10.1103/PhysRevE.66.016128", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Master equation for joint state-topology distribution:}\\\\\n\\frac{\\partial P(G,\\mathbf{x},t)}{\\partial t} = \\\\\n\\sum_{G',\\mathbf{x}'}\\Big[ W_{(G',\\mathbf{x}')\\to(G,\\mathbf{x})}\\,P(G',\\mathbf{x}',t) - W_{(G,\\mathbf{x})\\to(G',\\mathbf{x}')}\\,P(G,\\mathbf{x},t)\\Big],\\\\\n\\text{with transition rates decomposed as}\\quad W_{(G,\\mathbf{x})\\to(G',\\mathbf{x}')} = W^{\\text{node}}_{\\mathbf{x}\\to\\mathbf{x}'}(G)\\,\\delta_{G,G'} + W^{\\text{edge}}_{G\\to G'}(\\mathbf{x})\\,\\delta_{\\mathbf{x},\\mathbf{x}'},\\\\\n\\text{and continuous-diffusion node dynamics limit:}\\quad d\\mathbf{x} = f(\\mathbf{x},G,t)\\,dt + B(\\mathbf{x},G,t)\\,d\\mathbf{W}_t,\\\\\n\\text{corresponding Fokker-Planck term:}\\\\\n\\mathcal{L}_{\\text{FP}}[P]\\;=\\; -\\sum_i\\frac{\\partial}{\\partial x_i}\\big(f_i(\\mathbf{x},G,t)P\\big) + \\frac{1}{2}\\sum_{i,j}\\frac{\\partial^2}{\\partial x_i\\partial x_j}\\big((D)_{ij}(\\mathbf{x},G,t)\\,P\\big),\\\\\n\\text{where }D(\\mathbf{x},G,t)=B(\\mathbf{x},G,t)B(\\mathbf{x},G,t)^T.\\\\\n\\text{For pairwise mean-field reduction on node state marginal }p_i(x,t):\\\\\n\\frac{\\partial p_i(x,t)}{\\partial t} = -\\frac{\\partial}{\\partial x}\\big( f_i(x,\\mu_{N(i)}[p],G,t)\\,p_i\\big) + \\frac{1}{2}\\frac{\\partial^2}{\\partial x^2}\\big(D_i(x,\\mu_{N(i)}[p],G,t)\\,p_i\\big) + \\sum_{G'}\\big(\\hat{W}^{\\text{edge}}_{G'\\to G}[p] - \\hat{W}^{\\text{edge}}_{G\\to G'}[p]\\big) p_i(x,t).",
    "formula_name": "Network Dynamics Engine — Stochastic Graphical Master Equation with Coupled Node Dynamics and Topology Evolution"
  },
  {
    "model_id": "deepseek/deepseek-r1-0528",
    "equation_latex": "\\begin{aligned} \\frac{ds_i(t)}{dt} &= -s_i(t) \\sum_{j=1}^N \\beta_{ij} A_{ij} p_j^I(t) \\\\ \\frac{dp_i^I(t)}{dt} &= s_i(t) \\sum_{j=1}^N \\beta_{ij} A_{ij} p_j^I(t) - \\mu_i p_i^I(t) \\\\ \\frac{dr_i(t)}{dt} &= \\mu_i p_i^I(t) \\end{aligned}",
    "formula_name": "Individual-Based Mean-Field Equations for SIR Dynamics on Networks"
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
      "qwen/qwen3.7-flash": "frac{dp_n(t)}{dt}=sum_{m\\neqn}[w_{n|m}p_m(t)-w_{m|n}p_n(t)]",
      "openai/gpt-5-mini": "\\text{masterequationforjointstate-topologydistribution:}\\\\frac{\\partialp(g\\mathbf{x}t)}{\\partialt}=\\\\sum_{g'\\mathbf{x}'}\\big[w_{(g'\\mathbf{x}')\\to(g\\mathbf{x})}\\p(g'\\mathbf{x}'t)-w_{(g\\mathbf{x})\\to(g'\\mathbf{x}')}\\p(g\\mathbf{x}t)\\big]\\\\\\text{withtransitionratesdecomposedas}\\quadw_{(g\\mathbf{x})\\to(g'\\mathbf{x}')}=w^{\\text{node}}_{\\mathbf{x}\\to\\mathbf{x}'}(g)\\\\delta_{gg'}+w^{\\text{edge}}_{g\\tog'}(\\mathbf{x})\\\\delta_{\\mathbf{x}\\mathbf{x}'}\\\\\\text{andcontinuous-diffusionnodedynamicslimit:}\\quadd\\mathbf{x}=f(\\mathbf{x}gt)\\dt+b(\\mathbf{x}gt)\\d\\mathbf{w}_t\\\\\\text{correspondingfokker-planckterm:}\\\\\\mathcal{l}_{\\text{fp}}[p]\\=\\-sum_ifrac{\\partial}{\\partialx_i}\\big(f_i(\\mathbf{x}gt)p\\big)+frac{1}{2}sum_{ij}frac{\\partial^2}{\\partialx_i\\partialx_j}\\big((d)_{ij}(\\mathbf{x}gt)\\p\\big)\\\\\\text{where}d(\\mathbf{x}gt)=b(\\mathbf{x}gt)b(\\mathbf{x}gt)^t.\\\\\\text{forpairwisemean-fieldreductiononnodestatemarginal}p_i(xt):\\\\frac{\\partialp_i(xt)}{\\partialt}=-frac{\\partial}{\\partialx}\\big(f_i(xmu_{n(i)}[p]gt)\\p_i\\big)+frac{1}{2}frac{\\partial^2}{\\partialx^2}\\big(d_i(xmu_{n(i)}[p]gt)\\p_i\\big)+sum_{g'}\\big(\\hat{w}^{\\text{edge}}_{g'\\tog}[p]-\\hat{w}^{\\text{edge}}_{g\\tog'}[p]\\big)p_i(xt).",
      "deepseek/deepseek-r1-0528": "\\begin{aligned}frac{ds_i(t)}{dt}&=-s_i(t)sum_{j=1}^n\\beta_{ij}a_{ij}p_j^i(t)\\\\frac{dp_i^i(t)}{dt}&=s_i(t)sum_{j=1}^n\\beta_{ij}a_{ij}p_j^i(t)-mu_ip_i^i(t)\\\\frac{dr_i(t)}{dt}&=mu_ip_i^i(t)\\end{aligned}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "nm",
        "p_n(t)",
        "t",
        "w_{n|m}"
      ],
      "openai/gpt-5-mini": [
        "\\mathbf{x}=(x_1\\dotsx_n)",
        "b(\\mathbf{x}gt)",
        "d(\\mathbf{x}gt)=bb^t",
        "f_i(\\mathbf{x}gt)",
        "g",
        "p(g\\mathbf{x}t)",
        "p_i(xt)",
        "w_{(g\\mathbf{x})\\to(g'\\mathbf{x}')}"
      ],
      "deepseek/deepseek-r1-0528": [
        "a_{ij}",
        "p_i^i(t)",
        "r_i(t)",
        "s_i(t)",
        "t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1093/acprof:oso/9780198508338.001.0001",
        "authors",
        "doi",
        "https://global.oup.com/academic/product/non-equilibrium-statistical-mechanics-9780198508338",
        "nonequilibriumstatisticalmechanics",
        "r.zwanzig",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/978-3-642-61544-3",
        "10.1017/cbo9780511755605",
        "10.1080/00107510802013203",
        "10.1103/physrevlett.112.118701"
      ],
      "deepseek/deepseek-r1-0528": [
        "10.1103/physreve.66.016128",
        "10.1103/revmodphys.87.925",
        "authors",
        "doi",
        "epidemicprocessesincomplexnetworks",
        "https://journals.aps.org/pre/abstract/10.1103/physreve.66.016128",
        "https://journals.aps.org/rmp/abstract/10.1103/revmodphys.87.925",
        "newmanm.e.j.",
        "pastor-satorrasr.castellanoc.vanmieghemp.&vespignania.",
        "spreadofepidemicdiseaseonnetworks",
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
      "qwen/qwen3.7-flash": "P_Win(10) \\approx 0.342",
      "openai/gpt-5-mini": "Plugging into marginal PDE: the topology term contributes net gain/loss at rates ~0.617 and 0.1 (depending on current graph). Stationary mean-field fixed point for mean m=E[x_i] solves 0 = -\\alpha m + J \\bar{k} m where \\bar{k} is expected degree; for initial \\bar{k}\\approx1, m=0 is stable; variance balances diffusion and dissipation: s^2 \\approx \\sigma^2/(2(\\alpha - J\\bar{k})) if denominator>0. With numbers s^2\\approx 0.04/(2*(1-0.5))=0.04.",
      "deepseek/deepseek-r1-0528": "By t=5 days: Infection peaks at t≈2.5d with p_i^I>0.8 for peripheral nodes. Full recovery (r_i≈1) by t=15d."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

