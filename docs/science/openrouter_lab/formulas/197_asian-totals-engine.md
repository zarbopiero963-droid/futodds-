# 197 — Asian Totals via Truncated Poisson Convolution and Continuous-Limit Representation

- Family: `MATH_CALCULATION`
- Category: Probabilità dei mercati calcistici
- Technical status: `CATALOGUED`
- Formula class: `STANDARD_SCIENTIFIC`
- Certification: `NOT_SCIENTIFICALLY_VALIDATED`  
  **Theoretical documentation only — not a scientific certification.**
- Consulted models: `qwen/qwen3.7-flash`, `openai/gpt-5-mini`

## Equation

$$
\text{Let }G_H\sim\mathrm{Pois}(\lambda_H),\;G_A\sim\mathrm{Pois}(\lambda_A).\\
\text{Asian total market with line }s\in\mathbb{R} \text{ (can be quarter-goals) pays as:}\\
P(\text{Payout fraction }=1)=P\left(T>\lceil s\rceil\right),\\
P(\text{Payout fraction }=0.5)=P\left(T=\lceil s\rceil\right)\text{ if }s\text{ is half-integer (e.g. }2.5\text{ gives no half), else quarter-lines split}.\\
\text{More generally, represent Asian half-splits by convolution with continuous rounding operator }R_s:\\
\text{Expected normalized return }=P\left(T>\lfloor s\rfloor\right) + \alpha\,P\left(T=\lfloor s\rfloor\right),\\
\text{where }\alpha\in\{0,0.5,1\}\text{ depends on market split.}\\
\text{Use Poisson probabilities }P(T=k)=e^{-\lambda_T}\frac{\lambda_T^k}{k!}\\
\text{and \lambda_T=\lambda_H+\lambda_A as in slot 196.}\\
$$

## Derivation

1. Asian totals are structured to avoid pushes by splitting stakes across adjacent integer lines. For a line s that is a quarter/half increment:\\
\quad - If s is integer (e.g., 2), Asian line splits into two sub-markets (Over 1.5 and Over 2.5 with equal stake) or results in full push for exact total = s.\\
\quad - If s is half-integer (e.g., 2.5), there is no push; standard Over/Under applies.\\
2. Mathematically, model payout fraction as function f_s(T) which maps total goals count k to fraction in {0,0.5,1} depending on whether k> s, k= s (rounded), or k< s.\\
3. Expected payout probability for 'Over' normalized stake = E[f_s(T)] = \sum_{k=0}^\infty f_s(k)\,P(T=k).\\
4. For quarter-goal lines (e.g., 2.25, 2.75), the market effectively places fractions p and 1-p on adjacent half-lines; represent via convex combination:\\
\quad E[f_{s}(T)]=w\cdot P(T>m)+ (1-w)\cdot P(T>m+1) + (fractional mass on equals) where m=\lfloor s\rfloor.\\
5. Substitute Poisson probabilities P(T=k)=e^{-\lambda_T}\lambda_T^k/k! and compute sums or use CDF values.\\
6. Calibration of \lambda_T from market prices proceeds by solving E[f_s(T)]=p^* where p^* is vig-corrected market probability for the Asian Over (see slot 196 for vig handling).

## Variables

```json
[
  {
    "name": "T",
    "meaning": "total goals in the match",
    "unit": "goals (count)"
  },
  {
    "name": "s",
    "meaning": "Asian totals line (can be quarter, half, integer)",
    "unit": "goals"
  },
  {
    "name": "f_s(k)",
    "meaning": "payout fraction for an Over stake given total k",
    "unit": "fraction of stake returned as win"
  },
  {
    "name": "\\lambda_H,\\lambda_A,\\lambda_T",
    "meaning": "as in slot 196",
    "unit": "goals/match"
  },
  {
    "name": "w",
    "meaning": "weight when line is split between adjacent half-lines (0\\le w\\le1)",
    "unit": "unitless"
  }
]
```

## Theoretical algorithm

- 1. For chosen Asian line s, determine decomposition into fractional payouts f_s(k). Use market rulebook to identify whether s is integer/half/quarter and how stakes split.
- 2. Obtain market implied price for the Asian Over; compute vig-corrected target probability p^* as in slot 196.
- 3. Express E[f_s(T)] = \sum_{k=0}^\infty f_s(k) P(T=k) with P(T=k) from Poisson(\lambda_T).
- 4. Solve for \lambda_T such that E[f_s(T)]=p^* by numerical root-finding (univariate monotonically increasing in \lambda_T for typical f_s).
- 5. If team-level decomposition required, use additional markets (team totals, correct score) or priors to split \lambda_T into \lambda_H and \lambda_A.
- 6. For live use, adjust \lambda for remaining time and recompute expected fractional payouts conditional on goals already scored.

## Numeric examples

```json
[
  {
    "setup": "Asian Over 2 (integer line) market: bookmaker offers effective implied win probability for Over 2 as 0.48 after vig correction. Asian Over 2 typically pays: full win if total>=3, half-win if total=2, loss if <=1. Hence f_2(k)=1 for k>=3, 0.5 for k=2, 0 otherwise.",
    "steps": "1) Let \\lambda_T be unknown. Compute E[f_2(T)]=\\sum_{k=0}^\\infty f_2(k)P(T=k)= P(T\\ge3)+0.5 P(T=2)=1-(P(0)+P(1)+P(2))+0.5P(2). Using Poisson, P(0)=e^{-\\lambda}, P(1)=e^{-\\lambda}\\lambda, P(2)=e^{-\\lambda}\\lambda^2/2. So E=1-e^{-\\lambda}(1+\\lambda+\\lambda^2/2)+0.5 e^{-\\lambda}\\lambda^2/2. Simplify: E=1-e^{-\\lambda}(1+\\lambda+\\lambda^2/4). Set equal to 0.48 and solve for \\lambda.",
    "intermediate_values": "We need e^{-\\lambda}(1+\\lambda+\\lambda^2/4)=0.52. Try \\lambda=2.4: e^{-2.4}=0.0907*(1+2.4+1.44=4.84)=0.439 -> less than 0.52. Try \\lambda=2.0: e^{-2}=0.1353*(1+2+1=4)=0.541 -> slightly above 0.52. Interpolate gives \\lambda_T≈2.07 where left≈0.52.",
    "expected": "Estimated total expected goals \\lambda_T≈2.07 goals/match. Implied fair Over2 Asian payout probability matches 0.48."
  }
]
```

## Sources (pending bibliographic verification unless independently checked)

- {"title": "title", "doi": "", "status": "pending_verification"}
- {"title": "Modelling association football scores and in-play betting", "doi": "", "status": "pending_verification"}
- {"title": "authors", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., & Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "year", "doi": "", "status": "pending_verification"}
- {"title": "doi", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s10463-008-0193-3", "doi": "10.1007/s10463-008-0193-3", "status": "pending_verification"}
- {"title": "url", "doi": "", "status": "pending_verification"}
- {"title": "A Markov Chain Approach to Modelling Match Results in Football League Competitions", "doi": "", "status": "pending_verification"}
- {"title": "Dixon, M. J., & Coles, S. G.", "doi": "", "status": "pending_verification"}
- {"title": "10.1111/1467-9884.00069", "doi": "10.1111/1467-9884.00069", "status": "pending_verification"}
- {"title": "Bivariate Poisson and its uses in modeling football scores", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D. and Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "10.1007/s11222-003-3168-3", "doi": "10.1007/s11222-003-3168-3", "status": "pending_verification"}
- {"title": "The Skellam distribution and football: modeling goal differences", "doi": "", "status": "pending_verification"}
- {"title": "Karlis, D., and Ntzoufras, I.", "doi": "", "status": "pending_verification"}
- {"title": "https://arxiv.org/abs/0804.1581", "doi": "", "status": "pending_verification"}
- {"title": "On the use of Poisson models for football scores", "doi": "", "status": "pending_verification"}
- {"title": "Maher, M.J.", "doi": "", "status": "pending_verification"}
- {"title": "10.1016/0167-9473(82)90055-2", "doi": "10.1016/0167-9473(82)90055-2", "status": "pending_verification"}

## Alternative formulas from other models

```json
[
  {
    "model_id": "openai/gpt-5-mini",
    "equation_latex": "\\text{Let }G_H\\sim\\mathrm{Pois}(\\lambda_H),\\;G_A\\sim\\mathrm{Pois}(\\lambda_A).\\\\\n\\text{Asian total market with line }s\\in\\mathbb{R} \\text{ (can be quarter-goals) pays as:}\\\\\nP(\\text{Payout fraction }=1)=P\\left(T>\\lceil s\\rceil\\right),\\\\\nP(\\text{Payout fraction }=0.5)=P\\left(T=\\lceil s\\rceil\\right)\\text{ if }s\\text{ is half-integer (e.g. }2.5\\text{ gives no half), else quarter-lines split}.\\\\\n\\text{More generally, represent Asian half-splits by convolution with continuous rounding operator }R_s:\\\\\n\\text{Expected normalized return }=P\\left(T>\\lfloor s\\rfloor\\right) + \\alpha\\,P\\left(T=\\lfloor s\\rfloor\\right),\\\\\n\\text{where }\\alpha\\in\\{0,0.5,1\\}\\text{ depends on market split.}\\\\\n\\text{Use Poisson probabilities }P(T=k)=e^{-\\lambda_T}\\frac{\\lambda_T^k}{k!}\\\\\n\\text{and \\lambda_T=\\lambda_H+\\lambda_A as in slot 196.}\\\\",
    "formula_name": "Asian Totals via Truncated Poisson Convolution and Continuous-Limit Representation"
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
      "qwen/qwen3.7-flash": "\\begin{aligned}&\\text{let}g_{home}\\sim\\text{poisson}(lambda_h)\\quadg_{away}\\sim\\text{poisson}(lambda_a)\\text{beindependent.}\\\\&\\text{totalgoals}t=g_{home}+g_{away}.\\text{then}t\\sim\\text{poisson}(lambda_t)\\text{where}lambda_t=lambda_h+lambda_a.\\\\&\\text{foranasiantotalline}l=k+0.5\\text{(where}k\\in\\mathbb{z}_{\\ge0}):\\\\&p(t>l)=1-f_{t}(k)=1-sum_{i=0}^{k}frac{e^{-lambda_t}lambda_t^i}{i!}\\\\&p(t<l)=f_{t}(k)=sum_{i=0}^{k}frac{e^{-lambda_t}lambda_t^i}{i!}\\\\&\\text{since}l\\text{isahalf-integer}p(t=l)=0.\\text{thus:}\\\\&p(\\text{over})=1-f_{t}(k)\\\\&p(\\text{under})=f_{t}(k)\\end{aligned}",
      "openai/gpt-5-mini": "\\text{let}g_h\\sim\\mathrm{pois}(lambda_h)\\g_a\\sim\\mathrm{pois}(lambda_a).\\\\\\text{asiantotalmarketwithline}s\\in\\mathbb{r}\\text{(canbequarter-goals)paysas:}\\\\p(\\text{payoutfraction}=1)=p(t>\\lceils\\rceil)\\\\p(\\text{payoutfraction}=0.5)=p(t=\\lceils\\rceil)\\text{if}s\\text{ishalf-integer(e.g.}2.5\\text{givesnohalf)elsequarter-linessplit}.\\\\\\text{moregenerallyrepresentasianhalf-splitsbyconvolutionwithcontinuousroundingoperator}r_s:\\\\\\text{expectednormalizedreturn}=p(t>\\lfloors\\rfloor)+\\alpha\\p(t=\\lfloors\\rfloor)\\\\\\text{where}\\alpha\\in\\{00.51\\}\\text{dependsonmarketsplit.}\\\\\\text{usepoissonprobabilities}p(t=k)=e^{-lambda_t}frac{lambda_t^k}{k!}\\\\\\text{andlambda_t=lambda_h+lambda_aasinslot196.}\\\\"
    }
  },
  {
    "field": "variables",
    "severity": "major",
    "values": {
      "qwen/qwen3.7-flash": [
        "$f_t(k)$",
        "$k$",
        "$lambda_a$",
        "$lambda_h$",
        "$lambda_t$"
      ],
      "openai/gpt-5-mini": [
        "f_s(k)",
        "lambda_hlambda_alambda_t",
        "s",
        "t",
        "w"
      ]
    }
  },
  {
    "field": "sources",
    "severity": "minor",
    "values": {
      "qwen/qwen3.7-flash": [
        "10.1007/s10463-008-0193-3",
        "10.1111/1467-9884.00069",
        "amarkovchainapproachtomodellingmatchresultsinfootballleaguecompetitions",
        "authors",
        "dixonm.j.&coless.g.",
        "doi",
        "https://link.springer.com/article/10.1007/s10463-008-0193-3",
        "https://rss.onlinelibrary.wiley.com/doi/abs/10.1111/1467-9884.00069",
        "karlisd.&ntzoufrasi.",
        "modellingassociationfootballscoresandin-playbetting",
        "title",
        "url",
        "year"
      ],
      "openai/gpt-5-mini": [
        "10.1007/s11222-003-3168-3",
        "10.1016/0167-9473(82)90055-2",
        "authors",
        "bivariatepoissonanditsusesinmodelingfootballscores",
        "doi",
        "https://arxiv.org/abs/0804.1581",
        "https://doi.org/10.1007/s11222-003-3168-3",
        "https://doi.org/10.1016/0167-9473(82)90055-2",
        "karlisd.andntzoufrasi.",
        "maherm.j.",
        "ontheuseofpoissonmodelsforfootballscores",
        "theskellamdistributionandfootball:modelinggoaldifferences",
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
      "qwen/qwen3.7-flash": "Under Probability: 42.3%, Over Probability: 57.7%",
      "openai/gpt-5-mini": "Estimated total expected goals \\lambda_T≈2.07 goals/match. Implied fair Over2 Asian payout probability matches 0.48."
    }
  }
]
```

## Scientific resolution

Multi-AI consensus is not a mathematical proof and does not by itself confer SCIENTIFICALLY_VALIDATED status. Numerical examples differ across consultants. Major divergence detected; escalate one tier (max Tier 3).

This card is a projection of the single Master Scientific Formula Registry.
Multi-AI consensus is not a mathematical proof.

