# 208 — HT/FT Engine (Half-Time / Full-Time joint outcome probability model)

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `anthropic/claude-haiku-5.5`

## Equation

$$
P_{\text{HT/FT}}(a,b) = P(H_{1}=a,\; H_{\text{FT}}=b) = \sum_{g_1=0}^{\infty}\sum_{g_2=0}^{\infty} \mathbf{1}\{\sigma(g_1,\,g_2)=b\}\, \mathbf{1}\{\sigma_1(g_1)=a\}\, P(G_1=g_1,\,G_{2}=g_2) \quad\text{with } G_1 \perp G_2 \text{ (baseline)}
$$

## Derivation

Let $(X_1,Y_1)$ and $(X_2,Y_2)$ denote home and away goals scored in the first half (1H) and second half (2H). Set $G_1 = X_1+Y_1$ (not used directly for outcome), $H_{1}$ the 1H result, and $H_{\text{FT}}$ the full-time result. Under a bivariate Poisson (Karlis–Ntzoufras) baseline, $(X_1,Y_1,Z_1)$ with common-shock $Z_1$ gives $X_1=U_1+Z_1$, $Y_1=U_2+Z_1$, $U_i\sim\text{Pois}(\lambda_i)$, $Z_1\sim\text{Pois}(\lambda_3)$. Half-time expected goals are a fraction $\alpha$ of full-match rates: $\lambda_i^{(1H)}=\alpha\lambda_i$. Second-half rates are $\lambda_i^{(2H)}=(1-\alpha)\lambda_i$, with $\alpha\approx 0.42$–$0.45$ empirically. Full-time cumulative goals are $X=X_1+X_2$, $Y=Y_1+Y_2$. The HT/FT outcome is the pair $(\sigma_1,\sigma_{FT})\in\{1,X,2\}^2$ where $\sigma_t=\text{sign}(\text{goal difference at }t)$. Probability: $P(a,b)=\sum_{x_1,y_1,x_2,y_2}\mathbf{1}\{\text{sign}(x_1-y_1)=a\}\,\mathbf{1}\{\text{sign}(x_1+x_2-y_1-y_2)=b\}\,p_{1}(x_1,y_1)\,p_{2}(x_2,y_2\mid\text{state})$. Independence of halves given rates gives factorisation $p_1p_2$; with a shared Z term, the factor is evaluated by convolution of bivariate Poisson pmfs. Summing over the 9 cells of the 3x3 matrix yields a normalised distribution (check: $\sum_{a,b}P(a,b)=1$).

## Variables

```json
[
  {
    "name": "H1",
    "meaning": "Half-time result in {1,X,2}",
    "unit": "categorical"
  },
  {
    "name": "HFT",
    "meaning": "Full-time result in {1,X,2}",
    "unit": "categorical"
  },
  {
    "name": "X_t, Y_t",
    "meaning": "Home and away goals in half t (t=1 first half, t=2 second half)",
    "unit": "goals (count, dimensionless)"
  },
  {
    "name": "lambda_i",
    "meaning": "Full-match expected goals for team i",
    "unit": "goals per match"
  },
  {
    "name": "lambda_3",
    "meaning": "Common-shock (covariance) Poisson rate",
    "unit": "goals per match"
  },
  {
    "name": "alpha",
    "meaning": "Fraction of total goal rate occurring in first half",
    "unit": "dimensionless in (0,1)"
  }
]
```

## Theoretical algorithm

- 1. Estimate team-level lambda_1, lambda_2, lambda_3 from a historical likelihood (bivariate Poisson MLE).
- 2. Set first-half rates lambda_i^(1H) = alpha * lambda_i and second-half rates (1-alpha)*lambda_i.
- 3. Compute the joint pmf of first-half goals (X_1,Y_1) under the bivariate Poisson.
- 4. Compute the joint pmf of second-half goals (X_2,Y_2) under the same structure with (1-alpha) scaling.
- 5. For each (x_1,y_1), determine H1 = sign(x_1-y_1).
- 6. Convolve with second-half goals to obtain full-time difference D = (x_1-y_1)+(x_2-y_2); set HFT = sign(D).
- 7. Accumulate P(a,b) over all (x_1,y_1,x_2,y_2) with matching labels, producing a 3x3 matrix.
- 8. Apply a Dixon–Coles low-score correction and renormalise so the 9 probabilities sum to 1.

## Numeric examples

```json
[
  {
    "setup": "lambda_1=1.6, lambda_2=1.1, lambda_3=0.1, alpha=0.44 (truncated Poisson calculation at 0–4 goals per half).",
    "steps": "First-half rates: 0.704, 0.484, common 0.044. Second-half rates: 0.896, 0.616, common 0.056. Compute P(H1=1) from first-half pmf, then convolve with second-half pmf for the full-time difference. Illustrative values: P(H1=1)≈0.42, P(H1=X)≈0.34, P(H1=2)≈0.24. Conditional P(HFT=1 | H1=1) ≈ 0.78.",
    "expected": "Joint P(1,1) ≈ 0.42*0.78 ≈ 0.33; full 3x3 matrix sums to 1 after normalisation. Values are illustrative to show the method, not calibrated outputs."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Betting Market", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Pollard R", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/978-94-011-4462-8_10", "doi": "10.1007/978-94-011-4462-8_10", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A bivariate Poisson model for football results", "doi": "", "status": "pending_verification"}
- {"title": "Karlis D, Ntzafaras I", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/S0169-2070(02)00058-6", "doi": "10.1016/S0169-2070(02)00058-6", "status": "pending_verification"}
- {"title": "https://www.sciencedirect.com/science/article/pii/S0169207002000586", "doi": "", "status": "pending_verification"}
- {"title": "Analysis of Sports Data by Using Bivariate Poisson Models", "authors": "Karlis, D. & Ntzoufras, I.", "year": 2003, "doi": "10.1111/1467-9884.00366", "url": "https://doi.org/10.1111/1467-9884.00366", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Association Football Scores and Inefficiencies in the Football Betting Market", "authors": "Dixon, M. J. & Coles, S. G.", "year": 1997, "doi": "10.1111/1467-9876.00065", "url": "https://doi.org/10.1111/1467-9876.00065", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Modelling Football Match Results and the Efficiency of Fixed-Odds Betting", "authors": "Dixon, M. J. & Robinson, M. E.", "year": 1998, "doi": "10.1080/14697689800000032", "url": "https://doi.org/10.1080/14697689800000032", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}
- {"title": "Predicting Match Outcomes in Association Football Using Team Ratings and Covariates", "authors": "Maher, M. J.", "year": 1982, "doi": "10.1111/j.1467-9574.1982.tb00782.x", "url": "https://doi.org/10.1111/j.1467-9574.1982.tb00782.x", "doi_format_valid": true, "status": "format_valid_pending_bibliographic_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "anthropic/claude-haiku-5.5",
    "equation_latex": "P_{\\text{HT/FT}}(a,b) = P(H_{1}=a,\\; H_{\\text{FT}}=b) = \\sum_{g_1=0}^{\\infty}\\sum_{g_2=0}^{\\infty} \\mathbf{1}\\{\\sigma(g_1,\\,g_2)=b\\}\\, \\mathbf{1}\\{\\sigma_1(g_1)=a\\}\\, P(G_1=g_1,\\,G_{2}=g_2) \\quad\\text{with } G_1 \\perp G_2 \\text{ (baseline)}",
    "formula_name": "HT/FT Engine (Half-Time / Full-Time joint outcome probability model)"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}n_{1}(t)\\sim\\text{poisson}(lambda_1t)\\text{and}n_{2}(t)\\sim\\text{poisson}(lambda_2t)\\text{beindependentgoalprocessesforhomeandaway.}\\\\&\\text{let}\\rho\\in[-11]\\text{bethecorrelationcoefficientbetweenhalf-timescores.}\\\\&\\text{thejointprobabilityofhtscore}(h_ta_t)\\text{andftscore}(h_fa_f)\\text{is:}\\\\&p(ht=(h_ta_t)ft=(h_fa_f))=p(n_1(t/2)=h_t)p(n_2(t/2)=a_t)\\times\\\\&p(n_1(t/2)-n_1(0)=h_f-h_t|n_1(t/2)=h_t)\\timesp(n_2(t/2)-n_2(0)=a_f-a_t|n_2(t/2)=a_t)\\\\&\\text{undertheassumptionoftime-homogeneouspoissonprocesseswithratescalingfactor}\\alpha\\text{forsecondhalf:}\\\\&p(ht=h_tft=h_f)=frac{e^{-lambda_ht/2}(lambda_ht/2)^{h_t}}{h_t!}\\timesfrac{e^{-lambda_ht/2\\cdot\\alpha}(lambda_ht/2\\cdot\\alpha)^{h_f-h_t}}{(h_f-h_t)!}\\\\&\\text{forcorrelatedoutcomesweusethebivariatepoissondecompositionwhere}x=u_1+u_3y=u_2+u_3\\text{with}u_i\\sim\\text{poisson}(mu_i).\\\\&p(x=xy=y)=e^{-(mu_1+mu_2+mu_3)}sum_{k=0}^{\\min(xy)}frac{mu_1^{x-k}}{(x-k)!}frac{mu_2^{y-k}}{(y-k)!}frac{mu_3^k}{k!}\\end{aligned}",
      "anthropic/claude-haiku-5.5": "p_{\\text{ht/ft}}(ab)=p(h_{1}=a\\h_{\\text{ft}}=b)=sum_{g_1=0}^{\\infty}sum_{g_2=0}^{\\infty}\\mathbf{1}\\{sigma(g_1\\g_2)=b\\}\\\\mathbf{1}\\{sigma_1(g_1)=a\\}\\p(g_1=g_1\\g_{2}=g_2)\\quad\\text{with}g_1\\perpg_2\\text{(baseline)}"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$\\alpha$",
        "$h_fa_f$",
        "$h_ta_t$",
        "$lambda_hlambda_a$",
        "$mu_1mu_2mu_3$",
        "$t$"
      ],
      "anthropic/claude-haiku-5.5": [
        "alpha",
        "h1",
        "hft",
        "lambda_3",
        "lambda_i",
        "x_ty_t"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/978-94-011-4462-8_10",
        "10.1016/s0169-2070(02)00058-6",
        "abivariatepoissonmodelforfootballresults",
        "authors",
        "doi",
        "https://link.springer.com/chapter/10.1007/978-94-011-4462-8_10",
        "https://www.sciencedirect.com/science/article/pii/s0169207002000586",
        "karlisdntzafarasi",
        "modellingassociationfootballscoresandinefficienciesinthebettingmarket",
        "pollardr",
        "title",
        "url",
        "year"
      ],
      "anthropic/claude-haiku-5.5": [
        "10.1080/14697689800000032",
        "10.1111/1467-9876.00065",
        "10.1111/1467-9884.00366",
        "10.1111/j.1467-9574.1982.tb00782.x"
      ]
    }
  },
  {
    "field": "numerical_examples.expected",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": "0.0151 (1.51%)",
      "anthropic/claude-haiku-5.5": "Joint P(1,1) ≈ 0.42*0.78 ≈ 0.33; full 3x3 matrix sums to 1 after normalisation. Values are illustrative to show the method, not calibrated outputs."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

