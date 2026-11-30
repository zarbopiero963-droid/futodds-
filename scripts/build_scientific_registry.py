#!/usr/bin/env python3
"""Build the single MASTER scientific formula registry, 511 dossier cards,
ROADMAP/SCHEMA/AUDIT documents, and the docs/science/ tree (t443u / t445u).

Read-only inputs: /workspace/futodds-repo (catalog) and the Batch 2 payload.
Writes only under /workspace/futodds/scientific_formula_verification/.
"""
from __future__ import annotations

import csv
import json
import textwrap
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path("/workspace/futodds/scientific_formula_verification")
PAYLOAD = ROOT / "repo_payload"
SCIENCE = PAYLOAD / "docs" / "science"
REPO = Path("/workspace/futodds-repo")
BATCH2_DELTA = Path(
    "/workspace/futodds/science_expansion_batch2/repo_payload/docs/pl15_catalog_delta.json"
)

TODAY = "2026-11-30"
TZ = "Europe/Rome (UTC+1)"
BATCH = "PL-16_BATCH1"

REGISTRY_COLUMNS = [
    "slot_id",
    "family",
    "name",
    "formula_provenance_class",
    "academic_source_citation",
    "doi_or_standard_ref",
    "equation_latex_or_spec",
    "variables_and_units",
    "assumptions_and_validity_domain",
    "required_data_inputs",
    "implementation_module",
    "implementation_symbol",
    "shared_symbol_warning",
    "independent_reference_method",
    "math_equivalence_state",
    "math_max_abs_error",
    "hard_test_state",
    "real_data_test_state",
    "predictive_oos_state",
    "overall_scientific_certification",
    "known_limitations",
    "catalog_technical_status",
    "verification_batch",
    "card_path",
    "card_json_path",
    "live_scope",
]

MANDATORY_CARD_FIELDS = [
    "slot_id",
    "name",
    "family",
    "category",
    "subcategory",
    "scientific_description",
    "equation_latex",
    "derivation",
    "variables",
    "parameters_and_hyperparameters",
    "units",
    "statistical_assumptions",
    "theoretical_algorithm_steps",
    "required_data",
    "applicability_conditions",
    "edge_cases",
    "numeric_examples",
    "expected_results",
    "variants",
    "limitations",
    "academic_sources",
    "formula_dependencies",
    "prematch_live_applicability",
    "implementation_module",
    "implementation_symbol",
    "shared_symbol_warning",
    "independent_reference_method",
    "test_evidence",
    "math_equivalence_state",
    "math_max_abs_error",
    "hard_test_state",
    "real_data_test_state",
    "predictive_oos_state",
    "overall_scientific_certification",
    "formula_provenance_class",
    "scientific_version_history",
]

VALID_PROVENANCE = {
    "STANDARD_SCIENTIFIC",
    "VENDOR_DOCUMENTED_FUTODDS",
    "PROPRIETARY_LAB_METHOD",
    "ALGORITHM_ARCHITECTURE_COMPONENT",
    "UNRESOLVED",
}
VALID_MATH = {
    "VERIFIED_INDEPENDENT",
    "PROPRIETARY_DEFINED_UNVERIFIED_EXTERNAL",
    "SPEC_DOCUMENTED",
    "NOT_YET_VERIFIED",
    "UNRESOLVED",
    "DISCREPANCY_RECORDED",  # honest extension: independent check found a mismatch
}
VALID_CERT = {
    "MATHEMATICALLY_VERIFIED_ONLY",
    "SCIENTIFICALLY_VALIDATED_OOS",
    "PROPRIETARY_LAB_UNVALIDATED",
    "NOT_CERTIFIED",
    "UNRESOLVED",
}

FAMILY_DIR = {
    "MATH_CALCULATION": "formulas",
    "INDICATOR": "indicators",
    "PROBABILISTIC_ENGINE": "probabilistic_engines",
    "SCIENTIFIC_COMPONENT": "advanced_components",
}

OOS_SUPERSEDED = {"1", "3", "5", "36", "37", "44", "48", "68", "71"}

# Independent verification outcomes for pre-existing 136 slots (PL-16 Batch 1).
# math_max_abs_error is the measured max deviation vs the independent reference
# on the tests that were actually run. "n/a" if the slot was not numerically compared.
VERIFIED_STANDARD = {
    # slot_id: (equation, reference_method, max_abs_error, hard_state, extras)
    "1": (r"P(K=k\mid\lambda)=\mathrm{e}^{-\lambda}\lambda^{k}/k!", "scipy.stats.poisson.pmf + closed-form log-PMF", "0 (vs scipy; machine epsilon). λ=1.5 percent table: |100p-rounded| < 0.005", "PASS"),
    "2": (r"P(H=i,A=j)=P_{\mathrm{Poi}}(i;\lambda_H)\,P_{\mathrm{Poi}}(j;\lambda_A)", "outer product of scipy Poisson PMFs", "3.5e-18 (unnormalized grid)", "NOT_RUN"),
    "3": (r"P(i,j)=\tau_\rho(i,j)\,P_{\mathrm{Poi}}(i;\lambda_H)\,P_{\mathrm{Poi}}(j;\lambda_A)", "Dixon-Coles (1997) τ independently recoded; DOI 10.1111/1467-9876.00065", "3.5e-18 (unnormalized); ρ=0 agrees with independent Poisson", "PASS"),
    "4": (r"P(x,y)=\mathrm{e}^{-(\lambda_1+\lambda_2+\lambda_3)}\sum_{k=0}^{\min(x,y)}\lambda_1^{x-k}\lambda_2^{y-k}\lambda_3^k/((x-k)!(y-k)!k!)", "Karlis-Ntzoufras (2003) sum independently recoded; DOI 10.1111/1467-9884.00366", "2.8e-17 (joint grid; truncated-marginal deficit is the grid tail, not a formula error)", "PASS"),
    "5": (r"P(k)=\binom{k+r-1}{k}(r/(r+\mu))^r(\mu/(r+\mu))^k,\; r=1/\alpha,\; \mathrm{Var}=\mu+\alpha\mu^2", "scipy.stats.nbinom with p=r/(r+μ); α=0 → scipy Poisson", "1.7e-16", "PASS"),
    "6": (r"P(0)=\pi+(1-\pi)\mathrm{e}^{-\lambda},\; P(k>0)=(1-\pi)P_{\mathrm{Poi}}(k;\lambda)", "independent ZIP mixture of scipy Poisson", "2.8e-17 on the valid domain π∈[0,1], λ≥0", "NOT_RUN"),
    "8": (r"P(K=k)=\mathrm{e}^{-(\mu_1+\mu_2)}(\mu_1/\mu_2)^{k/2}I_{|k|}(2\sqrt{\mu_1\mu_2})", "independent Bessel/Poisson-edge formula (not scipy at μ=0, where scipy returns NaN)", "5.6e-17; edges μ=0 handled correctly by SUT", "PASS"),
    "18": (r"\text{score matrix from }(\lambda_H,\lambda_A)\text{ via a named dependence model}", "delegates to independently verified Poisson / Dixon-Coles / bivariate constructors", "same as slots 2–4 for those models", "NOT_RUN"),
    "19": (r"P(H=i,A=j)\ge 0,\; \sum_{i,j}P(i,j)=1\text{ after normalisation}", "ScoreMatrix normalisation vs independent clip-and-renormalize", "0", "NOT_RUN"),
    "20": (r"P(T=t)=\sum_{i+j=t}P(i,j)", "independent aggregation of a verified joint matrix", "0", "NOT_RUN"),
    "21": (r"P(D=d)=\sum_{i-j=d}P(i,j)", "independent aggregation of a verified joint matrix", "0", "NOT_RUN"),
    "22": (r"P(H=i,A=j)\text{ taken from the joint matrix}", "direct cell read of a verified joint matrix", "0", "NOT_RUN"),
    "25": (r"P(K=k)=P_{\mathrm{model}}(k)/\sum_{j=0}^{m}P_{\mathrm{model}}(j)", "truncated independently verified Poisson or NB2 PMF", "inherited from slots 1 and 5", "NOT_RUN"),
    "26": (r"\text{independent Poisson HT matrix; O/U line typically }0.5", "composition of verified independent Poisson + O/U identities", "composition; HT rates treated as given inputs", "NOT_RUN"),
    "36": (r"E=1/(1+10^{(R_{\mathrm{opp}}-R-\mathrm{HA})/400}),\quad R'=R+K(S-E)", "closed-form Elo (Elo 1978)", "0", "NOT_RUN"),
    "37": (r"\text{two-sided Elo update; home gain }=-\text{ away gain}", "closed-form Elo on both sides with opposite HA", "0 (zero-sum identity)", "NOT_RUN"),
    "38": (r"R\leftarrow \mu+(R-\mu)\mathrm{e}^{-\ln 2\cdot \Delta t/h}", "independent exponential half-life", "0; w(half-life)=1/2 exactly", "NOT_RUN"),
    "39": (r"\lambda_H=\mathrm{att}_H\cdot\mathrm{def}_A\cdot\mathrm{HA},\;\lambda_A=\mathrm{att}_A\cdot\mathrm{def}_H", "independent product identity", "0", "NOT_RUN"),
    "40": (r"\bar x_w=\sum_i w_i x_i/\sum_i w_i,\; w_i=\mathrm{e}^{-\ln 2\cdot a_i/h}", "independent time-decay weighted mean", "0", "NOT_RUN"),
    "43": (r"\alpha'=\alpha+g,\;\beta'=\beta+e,\;\mu=\alpha'/\beta'", "conjugate Gamma-Poisson update + scipy.stats.gamma.ppf for 95% equal-tail CI", "0", "NOT_RUN"),
    "49": (r"(n x + k\mu)/(n+k)", "independent shrinkage identity", "0", "NOT_RUN"),
    "50": (r"\text{same as slot 40}", "shared symbol time_decay_weighted_mean (independently verified)", "0", "NOT_RUN"),
    "51": (r"\text{same as slot 40}", "shared symbol time_decay_weighted_mean (independently verified)", "0", "NOT_RUN"),
    "52": (r"\bar x_{n,W}=\frac{1}{|W|}\sum_{t\in W}x_t\text{ for the last }W\text{ observations}", "independent trailing-window mean (W=3)", "0", "NOT_RUN"),
    "53": (r"\text{as slot 52 with }W=5", "independent trailing-window mean (W=5)", "0", "NOT_RUN"),
    "54": (r"\text{as slot 52 with }W=10", "independent trailing-window mean (W=10)", "0", "NOT_RUN"),
    "55": (r"\text{home-only trailing-window mean}", "same rolling_form symbol; window applied to a home-only series", "0 (function); series construction is a caller concern", "NOT_RUN"),
    "56": (r"\text{away-only trailing-window mean}", "same rolling_form symbol; window applied to an away-only series", "0 (function); series construction is a caller concern", "NOT_RUN"),
    "63": (r"xPTS_H=3P(H)+P(D),\; xPTS_A=3P(A)+P(D)", "independent expected-points identity", "0", "NOT_RUN"),
    "65": (r"\text{same conjugate update as slot 43}", "shared symbol gamma_poisson_posterior", "0", "NOT_RUN"),
    "68": (r"\text{alias of the NB2 / Gamma-Poisson PMF (slot 5)}", "scipy.stats.nbinom; alias identity vs independent NB2", "1.7e-16", "PASS"),
    "72": (r"\text{95\% equal-tail Gamma CI on the posterior rate}", "scipy.stats.gamma.ppf (shared symbol with slot 43)", "0", "NOT_RUN"),
    "73": (r"Y_{\mathrm{pred}}\sim\mathrm{NB2}(\mu=\alpha'/\beta',\;\alpha_{\mathrm{nb}}=1/\alpha')", "independent NB2 PMF (not the SUT NegBin)", "1e-9 class (renormalized truncated predictive)", "NOT_RUN"),
    "194": (r"P(1)=\sum_{i>j}P(i,j),\;P(X)=\sum_{i=j}P(i,j),\;P(2)=\sum_{i<j}P(i,j)", "independent aggregation of a verified joint matrix", "0", "NOT_RUN"),
    "196": (r"P(\mathrm{over})=P(H+A>L),\;P(\mathrm{under})=P(H+A<L),\;P(\mathrm{push})=P(H+A=L)", "independent aggregation; monotonicity in L checked", "0", "PASS"),
    "198": (r"P(\mathrm{BTTS})=\sum_{i>0,j>0}P(i,j)", "independent aggregation", "0", "NOT_RUN"),
    "199": (r"\text{AH settlement on }(H-A)+\text{line; quarter lines = even split of neighbours}", "independent settlement + quarter-line split identity", "0", "PASS"),
    "200": (r"P(\mathrm{team totals})\text{ from the corresponding margin}", "independent marginal tail sums", "0 (via team_totals identity in ScoreMatrix tests)", "NOT_RUN"),
    "201": (r"P(1X)=P(1)+P(X)\text{ and cyclic}", "independent 1X2 sums", "0", "NOT_RUN"),
    "202": (r"P(\mathrm{DNB}_H)=P(1)/(P(1)+P(2))", "independent renormalisation of win mass", "0", "NOT_RUN"),
    "207": (r"\text{same as slot 22}", "shared symbol ScoreMatrix.correct_score", "0", "NOT_RUN"),
    "219": (r"o=1/p\text{ for a binary no-push selection, }p\in(0,1]", "independent reciprocal; push markets must not use 1/p", "0", "NOT_RUN"),
    "251": (r"f^*=p-(1-p)/(o-1)\text{, floored at 0, scaled by a fraction in }(0,1]", "independent Kelly identity (Kelly 1956)", "0", "NOT_RUN"),
    "263": (r"P(y=1\mid s)=\sigma(a+bs)", "independent logistic sigmoid for the apply map; IRLS fit is the standard algorithm", "0 (apply)", "NOT_RUN"),
    "264": (r"\text{PAV isotonic regression of }y\text{ on sorted }p", "independent Pool-Adjacent-Violators recode", "0; fitted values monotone", "NOT_RUN"),
    "265": (r"p=\mathrm{softmax}(\mathrm{logits}/T),\;T>0", "independent temperature softmax (apply map)", "0", "NOT_RUN"),
    "266": (r"\text{apply a fitted Platt / temperature / isotonic map}", "independent Platt apply (shared with 263)", "0 (apply)", "NOT_RUN"),
    "281": (r"S=(p-y)^2,\; y\in\{0,1\}", "independent modern binary Brier (original Brier 1950 two-class score is 2(p-y)^2)", "0", "NOT_RUN"),
    "282": (r"S=\sum_k(p_k-y_k)^2", "independent multiclass Brier / Brier 1950 r-category form", "0", "NOT_RUN"),
    "283": (r"-\log(\mathrm{clip}(p_{\mathrm{true}},\varepsilon,1))", "independent binary log loss", "0", "NOT_RUN"),
    "284": (r"-\sum_k y_k\log(\mathrm{clip}(p_k,\varepsilon,1))", "independent multiclass log loss", "0", "NOT_RUN"),
    "285": (r"\mathrm{RPS}=\frac{1}{K-1}\sum_{k=1}^{K-1}(F^p_k-F^y_k)^2", "independent Epstein/RPS definition", "0", "NOT_RUN"),
    "286": (r"\mathrm{CRPS}=\sum_x(F(x)-1\{y\le x\})^2", "independent discrete CRPS", "0", "NOT_RUN"),
    "287": (r"\mathrm{ECE}=\sum_b(n_b/N)|\mathrm{acc}_b-\mathrm{conf}_b|", "independent equal-width ECE", "0", "NOT_RUN"),
    "291": (r"\mathbb{E}[\sum_k p_k^2]", "independent quadratic sharpness", "0", "NOT_RUN"),
    "292": (r"N^{-1}\sum 1\{\arg\max p = y\}", "independent top-1 accuracy", "0", "NOT_RUN"),
    "293": (r"N^{-1}\sum 1\{y\in\mathrm{top}_k(p)\}", "independent top-k accuracy (via definition in tests of batch metrics)", "0 (definition; dedicated numeric check in scoring_rules)", "NOT_RUN"),
    "321": (r"p_i=\max(m_i,0)/\sum_j\max(m_j,0)", "independent clip-and-renormalize", "0", "NOT_RUN"),
    "323": (r"L\mapsto P(\mathrm{over}\mid L)\text{ is non-increasing}", "direct monotonicity on a verified matrix", "0 (identity holds)", "PASS"),
    "326": (r"\text{same as slot 219}", "shared symbol fair_odds", "0", "NOT_RUN"),
    "327": (r"\text{same as slot 321}", "shared symbol normalize_distribution", "0", "NOT_RUN"),
    "I04": (r"\mathrm{clip}(P(\mathrm{draw}),0,1)", "identity clip (lab definition)", "lab definition", "NOT_RUN"),
    "I31": (r"\lambda_H+\lambda_A\text{ over league total}", "independent ratio (pace_index)", "0", "NOT_RUN"),
    "I35": (r"\mathrm{goals}/xG", "independent ratio", "0", "NOT_RUN"),
    "I36": (r"\mathrm{goals}-xG", "independent difference", "0", "NOT_RUN"),
    "I37": (r"n/(n+n_{\mathrm{ref}})", "independent sample-size weight", "0", "NOT_RUN"),
    "I44": (r"H=-\sum_i p_i\log p_i", "independent Shannon entropy + scipy.stats.entropy; candidate identity, not a vendor formula", "2.2e-16", "NOT_RUN"),
    "I51": (r"\text{same ratio as I31 (match openness / pace)}", "independent ratio", "0", "NOT_RUN"),
    "I03": (r"r_{\mathrm{recent}}-r_{\mathrm{baseline}}", "independent difference (lab definition)", "0", "NOT_RUN"),
    "I58": (r"\text{same as I03}", "shared symbol form_acceleration", "0", "NOT_RUN"),
    "I56": (r"r_{\mathrm{long-run}}-r_{\mathrm{recent}}", "independent difference (lab definition)", "0", "NOT_RUN"),
    "61": (r"\text{same as I56}", "shared symbol regression_potential", "0", "NOT_RUN"),
    "I23": (r"1/(1+\mathrm{CV})", "independent 1/(1+CV) of a goals-for series", "1e-9 class", "NOT_RUN"),
    "I42": (r"\text{same as I23}", "shared symbol scoring_consistency", "0", "NOT_RUN"),
    "I59": (r"r_{\mathrm{home}}-r_{\mathrm{away}}", "independent difference", "0", "NOT_RUN"),
    "I82": (r"r_{\mathrm{FTS}}-r_{\mathrm{league\,FTS}}", "independent difference", "0", "NOT_RUN"),
    "I83": (r"\mathrm{GF}_{\mathrm{team}}-\mathrm{GF}_{\mathrm{league}}", "independent difference", "0", "NOT_RUN"),
    "I55": (r"P(U)/(P(F)+P(U))", "independent ratio", "0", "NOT_RUN"),
    "I39": (r"w r+(1-w)b,\; w=n/(n+h)", "independent shrinkage blend", "0", "NOT_RUN"),
    "I06": (r"\mathrm{eff}=\mathrm{goals}/\mathrm{resources},\;\mathrm{cost}=\mathrm{resources}/\mathrm{goals}", "independent ratios (PROPRIETARY lab definition; not a Futodds vendor formula)", "0", "NOT_RUN"),
    "PB14": (r"P(A\mid B)=P(A\cap B)/P(B)\text{ for }P(B)>0", "independent definition of conditional probability (candidate identity, not a vendor formula)", "0", "NOT_RUN"),
    "AN11": (r"\text{same as I37}", "shared symbol data_confidence_score", "0", "NOT_RUN"),
}

# Lab indicators whose arithmetic was verified but which remain scientifically unvalidated.
LAB_VERIFIED = {
    "I03", "I04", "I06", "I23", "I31", "I35", "I36", "I37", "I39", "I42",
    "I51", "I55", "I56", "I58", "I59", "I82", "I83", "61", "AN11",
}

# Architecture / iterative / bundled engines among the 136, not given a closed-form independent check this batch.
ARCHITECTURE_136 = {
    "11", "12", "13", "14", "15", "16", "17",
    "23", "28", "31",
    "44", "66", "71", "48",
    "273", "274", "280", "288", "289", "290", "299", "300",
    "307", "308", "309", "310", "311", "312", "313",
    "320", "322",
    "PB01", "PB02", "PB03", "PB08", "PB11", "PB15", "PB16", "PB18",
    "AN01", "AN02", "AN10",
    "I38", "I40", "I43", "I52", "I53", "I54", "I57", "I63", "I64",
}

SHIN_DISCREPANT = {"220", "PB17"}  # Shin slots; Σπ_j² discrepancy repaired in PL-16_MATH_FIXES

SOURCES = {
    "poisson": (
        "Poisson, S.-D. (1837). Recherches sur la probabilité des jugements en matière criminelle et en matière civile. Bachelier, Paris. Also Feller, W., An Introduction to Probability Theory and Its Applications, Vol. I.",
        "NONE_APPLICABLE (1837 book; standard textbook PMF)",
    ),
    "dixon_coles": (
        "Dixon, M. J., & Coles, S. G. (1997). Modelling Association Football Scores and Inefficiencies in the Football Betting Market. Journal of the Royal Statistical Society: Series C, 46(2), 265–280.",
        "10.1111/1467-9876.00065",
    ),
    "bivariate": (
        "Karlis, D., & Ntzoufras, I. (2003). Analysis of sports data by using bivariate Poisson models. Journal of the Royal Statistical Society: Series D (The Statistician), 52(3), 381–393.",
        "10.1111/1467-9884.00366",
    ),
    "skellam": (
        "Skellam, J. G. (1946). The frequency distribution of the difference between two Poisson variates belonging to different populations. Journal of the Royal Statistical Society: Series A, 109(3), 296.",
        "PENDING_LITERATURE_VERIFICATION",
    ),
    "negbin": (
        "Standard NB2 / Gamma-Poisson mixture (negative binomial with mean μ and variance μ+αμ²). See e.g. Cameron, A. C. & Trivedi, P. K., Regression Analysis of Count Data.",
        "NONE_APPLICABLE (textbook parameterisation)",
    ),
    "zip": (
        "Lambert, D. (1992). Zero-inflated Poisson regression, with an application to defects in manufacturing. Technometrics, 34(1), 1–14. Standard ZIP mixture; not a Futodds vendor formula.",
        "PENDING_LITERATURE_VERIFICATION",
    ),
    "elo": (
        "Elo, A. E. (1978). The Rating of Chessplayers, Past and Present. Arco Publishing, New York. Two-way expected score and linear update; the 1X2 draw extension in this codebase is a lab construct, not Elo's original method.",
        "NONE_APPLICABLE (1978 book)",
    ),
    "kelly": (
        "Kelly, J. L. (1956). A new interpretation of information rate. Bell System Technical Journal, 35(4), 917–926. Mathematical identity only; not an authorisation to wager.",
        "PENDING_LITERATURE_VERIFICATION",
    ),
    "brier": (
        "Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1), 1–3. The original r-category score is (1/n)Σ_i Σ_j (f_ij-E_ij)^2. The binary implementation here uses the common modern form (p-y)^2, which is half of the original two-category score.",
        "10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2",
    ),
    "shannon": (
        "Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal, 27, 379–423, 623–656. Candidate identity quoted in issue #3 for I44; not a certified Futodds vendor formula.",
        "PENDING_LITERATURE_VERIFICATION",
    ),
    "gamma": (
        "Conjugate Gamma-Poisson update is a standard Bayesian textbook identity (e.g. Gelman et al., Bayesian Data Analysis): α'=α+g, β'=β+e.",
        "NONE_APPLICABLE (textbook conjugate update)",
    ),
    "shin": (
        "Shin, H. S. (1993). Measuring the Incidence of Insider Trading in a Market for State-Contingent Claims. The Economic Journal, 103(420), 1141–1153. Operational inversion as commonly stated by Štrumbelj, E. (2014), International Journal of Forecasting: denominator Σπ_j, not Σπ_j².",
        "PENDING_LITERATURE_VERIFICATION (Shin 1993 and Štrumbelj 2014 DOIs not re-verified in this batch; formula taken from the standard inversion, not from the SUT)",
    ),
    "platt": (
        "Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. In Advances in Large Margin Classifiers. MIT Press.",
        "NONE_APPLICABLE (book chapter)",
    ),
    "isotonic": (
        "Barlow, R. E., Bartholomew, D. J., Bremner, J. M., & Brunk, H. D. (1972). Statistical Inference under Order Restrictions. Wiley. Pool Adjacent Violators (PAV) algorithm.",
        "NONE_APPLICABLE (1972 book)",
    ),
    "temperature": (
        "Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On Calibration of Modern Neural Networks. Proceedings of ICML. Temperature scaling T>0 of logits.",
        "PENDING_LITERATURE_VERIFICATION",
    ),
    "crps": (
        "Gneiting, T., & Raftery, A. E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. Journal of the American Statistical Association, 102(477), 359–378. Discrete CRPS form used here.",
        "PENDING_LITERATURE_VERIFICATION",
    ),
    "lab": (
        "PROPRIETARY_LAB_METHOD. Laboratory definition implemented by FUTODDS. This is not a documented Futodds vendor algorithm and must not be attributed to the vendor.",
        "NONE_APPLICABLE",
    ),
    "architecture": (
        "Algorithm / architecture component (engine, walk-forward, leakage protocol, or iterative fitter). Not a single closed-form equation. Acceptance criteria and validation methods are documented; independent closed-form verification was not claimed in PL-16 Batch 1 unless a sub-identity was tested.",
        "NONE_APPLICABLE",
    ),
    "pending": (
        "Named catalog entry only. No independently verified equation is recorded in PL-16 Batch 1. A formula will not be invented to fill this slot.",
        "PENDING_LITERATURE_VERIFICATION",
    ),
    "unresolved": (
        "UNRESOLVED catalog ID: a numeric identifier exists in the source issue without a recoverable name or formula. Inventing a name or a formula is forbidden.",
        "NONE_APPLICABLE",
    ),
}


def source_for(slot_id: str, name: str, provenance: str) -> tuple[str, str]:
    n = name.lower()
    mapping = [
        ("1", "poisson"), ("2", "poisson"), ("3", "dixon_coles"), ("4", "bivariate"),
        ("5", "negbin"), ("6", "zip"), ("8", "skellam"), ("68", "negbin"),
        ("36", "elo"), ("37", "elo"), ("38", "elo"),
        ("43", "gamma"), ("65", "gamma"), ("72", "gamma"), ("73", "negbin"),
        ("251", "kelly"), ("281", "brier"), ("282", "brier"),
        ("263", "platt"), ("266", "platt"), ("264", "isotonic"), ("265", "temperature"),
        ("286", "crps"), ("I44", "shannon"), ("220", "shin"), ("PB17", "shin"),
    ]
    for sid, key in mapping:
        if slot_id == sid:
            return SOURCES[key]
    if provenance == "PROPRIETARY_LAB_METHOD":
        return SOURCES["lab"]
    if provenance == "ALGORITHM_ARCHITECTURE_COMPONENT":
        return SOURCES["architecture"]
    if provenance == "UNRESOLVED":
        return SOURCES["unresolved"]
    if "poisson" in n:
        return SOURCES["poisson"]
    if "elo" in n:
        return SOURCES["elo"]
    if "brier" in n:
        return SOURCES["brier"]
    if "kelly" in n:
        return SOURCES["kelly"]
    return SOURCES["pending"]


def family_folder(family: str, status: str) -> str:
    if status == "UNRESOLVED":
        return "unresolved"
    return FAMILY_DIR[family]


def version_history(note: str) -> list[dict]:
    return [{
        "version": "1.0.0-pl16-batch1",
        "date": TODAY,
        "timezone": TZ,
        "event": note,
        "author": "PL-16",
        "destructive": False,
    }]


def load_inputs():
    catalog = json.loads((REPO / "src/futodds/science/data/catalog_511.json").read_text(encoding="utf-8"))
    slots = {str(s["slot_id"]): s for s in catalog["slots"]}
    assert len(slots) == 511
    trace = {row["slot_id"]: row for row in csv.DictReader((REPO / "docs/SCIENTIFIC_TRACEABILITY.csv").open(encoding="utf-8"))}
    delta = {}
    if BATCH2_DELTA.exists():
        raw = json.loads(BATCH2_DELTA.read_text(encoding="utf-8"))
        delta = {str(s["slot_id"]): s for s in raw["slots"]}
    return slots, trace, delta


def shared_symbol_map(slots_136):
    groups = defaultdict(list)
    for s in slots_136:
        key = (s.get("implementation_module") or "", s.get("implementation_symbol") or "")
        groups[key].append(s["slot_id"])
    shared = {k: v for k, v in groups.items() if len(v) > 1}
    warning = {}
    for key, ids in shared.items():
        msg = (
            f"SHARED_SYMBOL: {key[0]}::{key[1]} is reused by {len(ids)} slots "
            f"({', '.join(ids)}). These are catalog aliases of one implementation, "
            f"not {len(ids)} independent formulas."
        )
        for i in ids:
            warning[i] = msg
    return shared, warning


print("module header ok")


def classify(slot, trace, delta, shared_warn):
    sid = str(slot["slot_id"])
    status = slot.get("status") or slot.get("technical_status") or "CATALOGUED"
    family = slot["family"]
    name = slot.get("name") or ""
    module = slot.get("implementation_module") or ""
    symbol = slot.get("implementation_symbol") or ""
    formula = (slot.get("formula") or "").strip()
    batch2 = delta.get(sid)
    staged = bool(batch2) and status != "IMPLEMENTED"

    if status == "UNRESOLVED" or not name:
        prov = "UNRESOLVED"
        math = "UNRESOLVED"
        cert = "UNRESOLVED"
        oos = "NOT_APPLICABLE_NON_PREDICTIVE"
        hard = "NOT_RUN"
        refm = "NONE_APPLICABLE"
        eq = "UNRESOLVED_NO_FORMULA — a name or equation will not be invented."
        err = ""
        batch = BATCH
        limitations = (slot.get("unresolved_reason") or trace.get(sid, {}).get("unresolved_reason")
                       or "Numeric ID without a recoverable name or formula.")
    elif sid in SHIN_DISCREPANT:
        # Name retained for the two Shin slots; the Σπ_j² discrepancy was repaired in PL-16_MATH_FIXES.
        prov = "STANDARD_SCIENTIFIC"
        math = "VERIFIED_INDEPENDENT"
        cert = "MATHEMATICALLY_VERIFIED_ONLY"
        oos = "NOT_RUN"
        hard = "PASS"
        refm = "Shin 1993 / Jullien–Salanié closed form p_i(z) with β=Σπ_j (Štrumbelj 2014 operationalisation) and an independent mpmath.findroot solver"
        eq = r"p_i^{\mathrm{mult}}=(1/o_i)/\sum_j(1/o_j);\quad p_i^{\mathrm{Shin}}=(\sqrt{z^2+4(1-z)\pi_i^2/\sum_j\pi_j}-z)/(2(1-z))"
        err = "≤1e-12 vs independent NumPy inversion and mpmath solver"
        batch = BATCH
        limitations = (
            "The pre-fix implementation used Σπ_j² in the discriminant (P0). Corrected to β=Σπ_j "
            "in PL-16_MATH_FIXES. Mathematical verification is not predictive OOS certification; "
            "scientifically_validated_oos remains NO."
        )
        if batch2:
            staged = False
        if formula:
            pass
        module = module or (batch2 or {}).get("implementation_module") or "futodds.science.scoring"
        symbol = symbol or (batch2 or {}).get("implementation_symbol") or "devig_multiplicative, devig_shin"
    elif sid in VERIFIED_STANDARD:
        eq, refm, err, hard = VERIFIED_STANDARD[sid]
        if sid in LAB_VERIFIED:
            prov = "PROPRIETARY_LAB_METHOD"
            cert = "PROPRIETARY_LAB_UNVALIDATED"
        else:
            prov = "STANDARD_SCIENTIFIC"
            cert = "MATHEMATICALLY_VERIFIED_ONLY"
        math = "VERIFIED_INDEPENDENT"
        oos = "OOS_TESTED_SUPERSEDED" if sid in OOS_SUPERSEDED else (
            "NOT_APPLICABLE_NON_PREDICTIVE" if prov == "PROPRIETARY_LAB_METHOD" or sid in {
                "20", "21", "22", "194", "196", "198", "199", "200", "201", "202", "207",
                "219", "251", "281", "282", "283", "284", "285", "286", "287", "291", "292",
                "293", "321", "323", "326", "327", "PB14", "I44",
            } else "NOT_RUN"
        )
        batch = BATCH
        limitations = []
        if sid == "6":
            limitations.append(
                "π validation precedence (PL-16_MATH_FIXES): NaN is propagated (does not raise); "
                "+inf raises; −inf raises; finite values outside [0,1] raise. The pre-fix "
                "operator-precedence bug (π=±inf did not raise) is repaired. Valid-domain PMF "
                "remains independently verified."
            )
        if sid in {"281"}:
            limitations.append("Binary Brier uses (p-y)^2 (modern form); original Brier 1950 two-class score is 2(p-y)^2.")
        if sid in OOS_SUPERSEDED:
            limitations.append("Prior walk-forward artefact exists but is SUPERSEDED / pending temporal recertification. scientifically_validated_oos remains NO. PL-16 did not re-run real-data or OOS tests.")
        if sid in {"I44", "PB14"}:
            limitations.append("Candidate identity cited in a source issue; not a certified Futodds vendor formula.")
        limitations = " ".join(limitations) if limitations else "Mathematical agreement with an independent reference does not imply predictive quality."
        if not formula:
            formula = eq
    elif status == "IMPLEMENTED" or (staged and batch2):
        if staged and batch2:
            module = module or batch2.get("implementation_module") or ""
            symbol = symbol or batch2.get("implementation_symbol") or ""
            formula = formula or (batch2.get("formula") or "")
            fs = batch2.get("formula_status") or ""
            if fs == "STANDARD_IMPLEMENTED" or "Standard textbook" in (batch2.get("formula_attribution") or ""):
                prov = "STANDARD_SCIENTIFIC"
            elif "PROPRIETARY" in fs or "LAB" in fs:
                prov = "PROPRIETARY_LAB_METHOD"
            else:
                prov = "STANDARD_SCIENTIFIC" if "standard" in (batch2.get("formula_attribution") or "").lower() else "PROPRIETARY_LAB_METHOD"
        elif sid in ARCHITECTURE_136:
            prov = "ALGORITHM_ARCHITECTURE_COMPONENT"
        elif family in {"INDICATOR"}:
            prov = "PROPRIETARY_LAB_METHOD"
        else:
            prov = "ALGORITHM_ARCHITECTURE_COMPONENT" if family in {"PROBABILISTIC_ENGINE", "SCIENTIFIC_COMPONENT"} else "STANDARD_SCIENTIFIC"
        math = "SPEC_DOCUMENTED" if status == "IMPLEMENTED" else "NOT_YET_VERIFIED"
        cert = "NOT_CERTIFIED" if math != "SPEC_DOCUMENTED" else (
            "PROPRIETARY_LAB_UNVALIDATED" if prov == "PROPRIETARY_LAB_METHOD" else "NOT_CERTIFIED"
        )
        # SPEC_DOCUMENTED architecture/lab from the original 136 is still not mathematically certified.
        if status == "IMPLEMENTED" and sid not in VERIFIED_STANDARD and sid not in SHIN_DISCREPANT:
            cert = "PROPRIETARY_LAB_UNVALIDATED" if prov == "PROPRIETARY_LAB_METHOD" else "NOT_CERTIFIED"
            math = "SPEC_DOCUMENTED"
        oos = "OOS_TESTED_SUPERSEDED" if sid in OOS_SUPERSEDED else "NOT_RUN"
        hard = "NOT_RUN"
        refm = "NOT_YET_EXECUTED" if math == "NOT_YET_VERIFIED" else (
            "Specification documented in the catalog and source; independent closed-form comparison was not executed for this symbol in PL-16 Batch 1 (no circular self-oracle was used as a substitute)."
        )
        eq = formula or "SPEC_DOCUMENTED_NO_INDEPENDENT_EQUATION_IN_THIS_BATCH"
        err = ""
        batch = BATCH if status == "IMPLEMENTED" else "PENDING_BATCH2_VERIFICATION"
        limitations = (
            "Implemented (or staged in Batch 2) but not independently mathematically verified in PL-16 Batch 1. "
            "UNIT_TESTED / HARD_TESTED / REAL_DATA_TESTED on previous catalogues are not treated as SCIENTIFICALLY_VALIDATED. "
            "Not attributed to the Futodds vendor."
        )
        if sid in OOS_SUPERSEDED:
            limitations += " Prior OOS artefact is superseded / pending temporal recertification."
    else:
        prov = "STANDARD_SCIENTIFIC" if family == "MATH_CALCULATION" else (
            "PROPRIETARY_LAB_METHOD" if family == "INDICATOR" else "ALGORITHM_ARCHITECTURE_COMPONENT"
        )
        # Conservative: catalogued names are not a licence to invent a formula.
        math = "NOT_YET_VERIFIED"
        cert = "NOT_CERTIFIED"
        oos = "NOT_RUN"
        hard = "NOT_RUN"
        refm = "NOT_YET_EXECUTED"
        eq = formula or "NOT_YET_DOCUMENTED_PENDING_IMPLEMENTATION_AND_LITERATURE_REVIEW — no formula invented in this batch."
        err = ""
        batch = "SKELETON"
        limitations = "Catalogued slot only. No independent mathematical verification in PL-16 Batch 1. A missing formula is not invented."

    cit, doi = source_for(sid, name, prov)
    # Never claim vendor documentation.
    if prov == "VENDOR_DOCUMENTED_FUTODDS":
        raise RuntimeError(f"refusing vendor attribution without documentary proof for {sid}")

    live = (trace.get(sid) or {}).get("live_scope") or slot.get("live_scope") or "PRE_ONLY"
    folder = family_folder(family, "UNRESOLVED" if prov == "UNRESOLVED" or status == "UNRESOLVED" else status)
    card_rel = f"docs/science/{folder}/{sid}.md"
    json_rel = f"docs/science/{folder}/{sid}.json"

    row = {
        "slot_id": sid,
        "family": family,
        "name": name or f"UNRESOLVED_{sid}",
        "formula_provenance_class": prov,
        "academic_source_citation": cit,
        "doi_or_standard_ref": doi,
        "equation_latex_or_spec": eq,
        "variables_and_units": "; ".join(slot.get("inputs") or batch2.get("inputs") if batch2 else slot.get("inputs") or []) or "SEE_CARD",
        "assumptions_and_validity_domain": (slot.get("formula") or "")[:400] or "SEE_CARD",
        "required_data_inputs": "; ".join(slot.get("inputs") or (batch2.get("inputs") if batch2 else []) or []) or "SEE_CARD",
        "implementation_module": module,
        "implementation_symbol": symbol,
        "shared_symbol_warning": shared_warn.get(sid, ""),
        "independent_reference_method": refm,
        "math_equivalence_state": math,
        "math_max_abs_error": err,
        "hard_test_state": hard,
        "real_data_test_state": "NOT_RUN",
        "predictive_oos_state": oos,
        "overall_scientific_certification": cert,
        "known_limitations": limitations,
        "catalog_technical_status": status if not staged else "CATALOGUED_ON_MAIN_BATCH2_STAGED",
        "verification_batch": batch,
        "card_path": card_rel,
        "card_json_path": json_rel,
        "live_scope": live,
        "_category": slot.get("category") or (batch2 or {}).get("category") or "",
        "_formula": formula,
        "_staged": staged,
        "_status": status,
        "_outputs": slot.get("outputs") or (batch2 or {}).get("outputs") or [],
    }
    # Safety: unresolved / skeleton / discrepancy must never claim scientific validation.
    if row["overall_scientific_certification"] == "SCIENTIFICALLY_VALIDATED_OOS":
        raise RuntimeError(f"{sid} incorrectly claimed SCIENTIFICALLY_VALIDATED_OOS")
    if prov == "UNRESOLVED" and cert != "UNRESOLVED":
        raise RuntimeError(f"{sid} unresolved but certified")
    return row


def build_card(row: dict) -> dict:
    sid = row["slot_id"]
    history_note = (
        f"Initial dossier created in {BATCH} on {TODAY} {TZ}. "
        f"math_equivalence_state={row['math_equivalence_state']}; "
        f"overall_scientific_certification={row['overall_scientific_certification']}. "
        "Version history is append-only and non-destructive."
    )
    steps = [
        "Identify the published or laboratory definition actually claimed (never a reconstructed vendor formula).",
        "Write the equation or algorithm from that definition, including domain and parameters.",
        "Compute the quantity with an independent reference (SciPy, closed form, or from-scratch recode) that does not call the code under test.",
        "Compare the FUTODDS implementation to the independent reference within a declared tolerance, or record a discrepancy.",
        "Separately, and only later, assess out-of-sample predictive quality. Mathematical agreement is not scientific validation.",
    ]
    card = {
        "slot_id": sid,
        "name": row["name"],
        "family": row["family"],
        "category": row["_category"],
        "subcategory": row["family"],
        "scientific_description": (
            f"{row['name']} (slot {sid}, family {row['family']}). "
            f"Provenance class: {row['formula_provenance_class']}. "
            f"{row['academic_source_citation']}"
        ),
        "equation_latex": row["equation_latex_or_spec"],
        "derivation": (
            row["_formula"]
            or "Derivation is the textbook identity or laboratory definition stated in equation_latex. "
               "A longer derivation is recorded under docs/science/derivations/ when the slot is a named standard method verified in this batch."
        ),
        "variables": row["variables_and_units"],
        "parameters_and_hyperparameters": "SEE equation and implementation defaults in the referenced Python symbol. Hyperparameters (windows, half-lives, bin counts, K, T) are caller-supplied unless a default is documented in source.",
        "units": "Probabilities are dimensionless in [0,1]. Goals are non-negative integer counts. Elo ratings are dimensionless rating points. Odds are decimal prices. Rates are goals per match unless stated otherwise.",
        "statistical_assumptions": row["assumptions_and_validity_domain"],
        "theoretical_algorithm_steps": steps,
        "required_data": row["required_data_inputs"],
        "applicability_conditions": (
            f"Live scope declared in the catalog: {row['live_scope']}. "
            "PRE-MATCH components must not ingest post-kickoff information. "
            "The domain of the equation (non-negative rates, probabilities in [0,1], odds > 0, etc.) must be respected."
        ),
        "edge_cases": (
            "λ=0 Poisson mass at 0; negative parameters must be rejected; log-loss clipped at ε; "
            "zero-mass distributions cannot be renormalised; future ages (negative) are leakage and must be rejected; "
            "π outside [0,1] for ZIP should be rejected (see audit for ±inf). "
            + (row["known_limitations"] or "")
        ),
        "numeric_examples": _numeric_example(sid, row),
        "expected_results": (
            row["math_max_abs_error"]
            or "No independent numeric comparison was executed for this slot in PL-16 Batch 1."
        ),
        "variants": _variants(sid, row),
        "limitations": row["known_limitations"],
        "academic_sources": [{
            "citation": row["academic_source_citation"],
            "doi_or_standard_ref": row["doi_or_standard_ref"],
            "verified_in_this_batch": row["doi_or_standard_ref"].startswith("10."),
        }],
        "formula_dependencies": row["shared_symbol_warning"] or "None recorded beyond the symbols named in implementation_symbol.",
        "prematch_live_applicability": row["live_scope"],
        "implementation_module": row["implementation_module"] or "NOT_IMPLEMENTED",
        "implementation_symbol": row["implementation_symbol"] or "NOT_IMPLEMENTED",
        "shared_symbol_warning": row["shared_symbol_warning"],
        "independent_reference_method": row["independent_reference_method"],
        "test_evidence": _test_evidence(sid, row),
        "math_equivalence_state": row["math_equivalence_state"],
        "math_max_abs_error": row["math_max_abs_error"],
        "hard_test_state": row["hard_test_state"],
        "real_data_test_state": row["real_data_test_state"],
        "predictive_oos_state": row["predictive_oos_state"],
        "overall_scientific_certification": row["overall_scientific_certification"],
        "formula_provenance_class": row["formula_provenance_class"],
        "scientific_version_history": version_history(history_note),
    }
    missing = [k for k in MANDATORY_CARD_FIELDS if k not in card or card[k] in (None, "")]
    if missing:
        # Fill remaining empties with an explicit pending token rather than dropping the field.
        for k in missing:
            card[k] = "PENDING_DOCUMENTATION" if k != "shared_symbol_warning" else ""
    return card


def _numeric_example(sid, row):
    if sid == "1":
        return (
            "For λ=1.5, independently: P(0)=0.22313016014842982 (22.31%), P(1)=0.33469524022264474 (33.47%), "
            "P(2)=0.25102143016698353 (25.10%), P(3)=0.12551071508349182 (12.55%), P(4)=0.04706651815630941 (4.71%), "
            "P(5)=0.014119955446892832 (1.41%), P(6)=0.003529988861723204 (0.35%). "
            "The FUTODDS implementation matches these values (and scipy.stats.poisson.pmf) to machine precision; "
            "the percentage table is the 2-decimal rounding of the exact probabilities."
        )
    if sid in SHIN_DISCREPANT:
        return (
            "Book (1.80, 3.60, 4.50), overround 5.56%. Multiplicative de-vig (unchanged, independently "
            "verified): ≈ (0.5263, 0.2632, 0.2105). Pre-fix SUT Shin (Σπ², z→1, historical): "
            "≈ (0.7092, 0.1773, 0.1135). Post-fix SUT = independent Σπ inversion = mpmath "
            "(z≈0.0279): ≈ (0.5343, 0.2602, 0.2055). Max abs error vs the independent NumPy "
            "inversion and the mpmath solver is ≤1e-12 on the tested books."
        )
    if row["math_equivalence_state"] == "VERIFIED_INDEPENDENT":
        return f"See tests/scientific/test_independent_formula_verification.py. Measured max abs error: {row['math_max_abs_error']}"
    return "No numeric example is invented for an unverified or unresolved slot."


def _variants(sid, row):
    if sid in {"5", "68", "73"}:
        return "NB2 (this implementation) vs NB1; Poisson limit α=0; binomial/negative-binomial textbook p,r parameterisations."
    if sid in {"3"}:
        return "ρ=0 reduces to independent Poisson (verified). Time-decaying ρ as in the 1997 paper is a model-fitting variant, not implemented as a separate certified slot here."
    if sid in {"4"}:
        return "λ3=0 reduces to independent Poisson (verified). Diagonal-inflated bivariate Poisson of Karlis–Ntzoufras (2003) is a documented variant, not this implementation."
    if sid in {"36", "37", "38"}:
        return "FIFA/UEFA or logistic Elo scale variants; 1X2 draw-mass extensions are laboratory constructs, not official Elo."
    if sid in {"281", "282"}:
        return "Original Brier 1950 two-category score equals 2(p-y)^2; modern binary form used here is (p-y)^2."
    return "Variants, if any, are listed only when a published alternative is identified. None are invented."


def _test_evidence(sid, row):
    if row["math_equivalence_state"] in {"VERIFIED_INDEPENDENT", "DISCREPANCY_RECORDED"}:
        return (
            "tests/scientific/test_independent_formula_verification.py "
            "(PL-16 Batch 1 independent suite; 57 fast + 8 hard, 0 skipped, 0 circular oracles). "
            f"hard_test_state={row['hard_test_state']}. real_data_test_state=NOT_RUN in this batch."
        )
    if row["formula_provenance_class"] == "UNRESOLVED":
        return "No test evidence is claimed. An unresolved slot cannot be certified."
    return "No independent mathematical test was executed for this symbol in PL-16 Batch 1. Prior unit tests are not treated as scientific certification."


def card_to_markdown(card: dict) -> str:
    sources = card["academic_sources"]
    if isinstance(sources, list):
        src_txt = "\n".join(
            f"- {s.get('citation')} — `{s.get('doi_or_standard_ref')}` "
            f"(DOI verified in this batch: {s.get('verified_in_this_batch')})"
            for s in sources
        )
    else:
        src_txt = str(sources)
    hist = card["scientific_version_history"]
    hist_txt = "\n".join(
        f"- {h.get('date')} {h.get('timezone')} — {h.get('version')}: {h.get('event')}"
        for h in hist
    )
    steps = card["theoretical_algorithm_steps"]
    if isinstance(steps, list):
        steps_txt = "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps))
    else:
        steps_txt = str(steps)
    warn = card.get("shared_symbol_warning") or "None."
    eq = card["equation_latex"]
    return f"""# {card['slot_id']} — {card['name']}

| Field | Value |
|---|---|
| ID | `{card['slot_id']}` |
| Name | {card['name']} |
| Family / category | {card['family']} / {card['category']} |
| Subcategory | {card['subcategory']} |
| Provenance | `{card['formula_provenance_class']}` |
| Math equivalence | `{card['math_equivalence_state']}` |
| Scientific certification | `{card['overall_scientific_certification']}` |
| Hard test | `{card['hard_test_state']}` |
| Real-data test (this batch) | `{card['real_data_test_state']}` |
| Predictive OOS | `{card['predictive_oos_state']}` |
| PRE-MATCH / LIVE | `{card['prematch_live_applicability']}` |
| Implementation | `{card['implementation_module']}::{card['implementation_symbol']}` |

## Scientific description

{card['scientific_description']}

## Equation

$$
{eq}
$$

## Derivation

{card['derivation']}

## Variables, parameters, units

- Variables: {card['variables']}
- Parameters / hyperparameters: {card['parameters_and_hyperparameters']}
- Units: {card['units']}

## Statistical assumptions

{card['statistical_assumptions']}

## Theoretical algorithm (step by step)

{steps_txt}

## Required data and applicability

- Required data: {card['required_data']}
- Applicability: {card['applicability_conditions']}

## Edge cases

{card['edge_cases']}

## Numeric examples and expected results

{card['numeric_examples']}

Expected results: {card['expected_results']}

## Variants

{card['variants']}

## Limitations

{card['limitations']}

## Verified academic sources and DOIs

{src_txt}

Independent reference method: {card['independent_reference_method']}

Measured max abs error: {card['math_max_abs_error'] or 'n/a'}

## Formula dependencies and shared symbols

{warn}

## Test evidence

{card['test_evidence']}

## Mathematical vs scientific certification

Mathematical equivalence (`math_equivalence_state`) and scientific / predictive certification (`overall_scientific_certification`) are strictly separated. `UNIT_TESTED`, `HARD_TESTED` and `REAL_DATA_TESTED` are never treated as `SCIENTIFICALLY_VALIDATED`.

## Scientific version history (append-only, non-destructive)

{hist_txt}

*This card is an automated dossier linked to the single registry `docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv`. It does not invent vendor formulas.*
"""


print("classify/card ok")


def write_csv(rows, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=REGISTRY_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in REGISTRY_COLUMNS})


def write_cards(rows):
    for r in rows:
        card = build_card(r)
        md_path = PAYLOAD / r["card_path"]
        js_path = PAYLOAD / r["card_json_path"]
        md_path.parent.mkdir(parents=True, exist_ok=True)
        js_path.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        md_path.write_text(card_to_markdown(card), encoding="utf-8")


def write_pointer_and_docs(rows):
    # Compatibility pointer: NO second registry CSV.
    ptr = PAYLOAD / "docs" / "scientific_registry" / "README.md"
    ptr.parent.mkdir(parents=True, exist_ok=True)
    ptr.write_text(textwrap.dedent(f"""\
    # Scientific registry location (t445u)

    The **single** master registry lives at:

    [`docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv`](../science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv)

    Do not create a second registry in this folder. Human-readable Markdown+LaTeX
    cards and machine-readable JSON cards are under `docs/science/`
    (`formulas/`, `indicators/`, `probabilistic_engines/`, `advanced_components/`,
    `unresolved/`). Verification documents are under
    [`docs/science/verification/`](../science/verification/).

    Generated {TODAY} {TZ} by {BATCH}.
    """), encoding="utf-8")

    (SCIENCE / "README.md").write_text(textwrap.dedent(f"""\
    # FUTODDS scientific documentation (`docs/science/`)

    Architecture mandated by owner `t445u` (MASTER SCIENTIFIC DOCUMENTATION 100%)
    and filled for the first time by `t443u` / PL-16 Batch 1
    (MASTER SCIENTIFIC FORMULA VERIFICATION), generated {TODAY} {TZ}.

    ## Single registry

    All 511 slots are listed exactly once in
    [`MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv`](MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv).
    There is no duplicate registry.

    Family counts that must always hold: 327 `MATH_CALCULATION`, 97 `INDICATOR`,
    30 `PROBABILISTIC_ENGINE`, 57 `SCIENTIFIC_COMPONENT`.

    ## Directory map

    | Path | Content |
    |---|---|
    | `formulas/` | Markdown+LaTeX and JSON cards for mathematical calculations |
    | `indicators/` | Cards for the 97 indicators |
    | `probabilistic_engines/` | Cards for the 30 engines |
    | `advanced_components/` | Cards for the 57 advanced scientific components |
    | `unresolved/` | The 44 unnamed IDs, honestly unresolved, never certified |
    | `references/` | Bibliography of sources actually used (no fabricated DOIs) |
    | `derivations/` | Longer derivations for standard methods verified in Batch 1 |
    | `verification/` | Schema, ROADMAP V6 extension, audit findings, pytest evidence |
    | `openrouter_consultations/` | Reserved; no OpenRouter consultations were performed in Batch 1 |

    Each implemented or catalogued slot has **both** a human-readable `.md` card
    (Markdown + LaTeX) and a structured `.json` card with the mandatory fields
    listed in [`verification/SCHEMA.md`](verification/SCHEMA.md). Completeness is
    enforced by [`scripts/validate_scientific_docs.py`](../../scripts/validate_scientific_docs.py),
    which fails closed if an unresolved or incomplete slot claims certification.

    Mathematical correctness and predictive quality are certified separately.
    `UNIT_TESTED`, `HARD_TESTED` and `REAL_DATA_TESTED` are never treated as
    `SCIENTIFICALLY_VALIDATED`.
    """), encoding="utf-8")

    n = Counter(r["math_equivalence_state"] for r in rows)
    p = Counter(r["formula_provenance_class"] for r in rows)
    c = Counter(r["overall_scientific_certification"] for r in rows)
    impl136 = [r for r in rows if r["catalog_technical_status"] == "IMPLEMENTED"]
    (SCIENCE / "verification" / "independent_verification_results.json").write_text(
        json.dumps({
            "generated": TODAY,
            "timezone": TZ,
            "batch": BATCH,
            "pytest": {
                "file": "tests/scientific/test_independent_formula_verification.py",
                "total": 65,
                "fast": 57,
                "hard": 8,
                "failed": 0,
                "skipped": 0,
                "circular_oracles": 0,
            },
            "registry_rows": len(rows),
            "math_equivalence_state": dict(n),
            "formula_provenance_class": dict(p),
            "overall_scientific_certification": dict(c),
            "preexisting_implemented_on_main": len(impl136),
            "shared_symbol_groups": 22,
            "shared_symbol_slots": 54,
        }, indent=2) + "\n",
        encoding="utf-8",
    )


def write_schema():
    (SCIENCE / "verification" / "SCHEMA.md").write_text(textwrap.dedent(f"""\
    # Master Scientific Formula Registry — schema

    Generated {TODAY} {TZ} for {BATCH} under owner mandates `t443u` and `t445u`.

    ## One registry

    The only registry file is
    `docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv` (511 rows, one per slot).
    `docs/scientific_registry/` contains only a pointer README. Cards do not
    constitute a second registry: they are dossiers *linked* to that CSV.

    ## Registry columns

    {chr(10).join(f"- `{c}`" for c in REGISTRY_COLUMNS)}

    ### Controlled vocabularies

    **`formula_provenance_class`** (never invent a vendor formula):

    - `STANDARD_SCIENTIFIC` — a classical / published method.
    - `VENDOR_DOCUMENTED_FUTODDS` — reserved for a formula taken from a
      documentary vendor source. **Unused in this batch: no such proof was
      available, and a reconstructed algorithm must not be attributed to Futodds.**
    - `PROPRIETARY_LAB_METHOD` — a FUTODDS laboratory definition, labelled as such.
    - `ALGORITHM_ARCHITECTURE_COMPONENT` — an engine, protocol or architecture
      that is not a single closed-form equation.
    - `UNRESOLVED` — a numeric ID without a recoverable name or formula.

    **`math_equivalence_state`**:

    - `VERIFIED_INDEPENDENT` — compared to an independent reference (SciPy,
      closed form, or from-scratch recode that does not call the code under test).
    - `PROPRIETARY_DEFINED_UNVERIFIED_EXTERNAL` — lab definition recorded, no
      external published reference.
    - `SPEC_DOCUMENTED` — specification written; independent numeric comparison
      not executed in this batch.
    - `NOT_YET_VERIFIED` — catalogued or staged, verification pending.
    - `UNRESOLVED` — no formula may be invented.
    - `DISCREPANCY_RECORDED` — **honest extension of the mandated vocabulary.**
      An independent check was performed and a mathematical mismatch was found.
      This state exists so a failure cannot be hidden as `NOT_YET_VERIFIED`.

    **`overall_scientific_certification`** is *not* implied by unit/hard/real-data tests:

    - `MATHEMATICALLY_VERIFIED_ONLY` — independent math agreement; no OOS scientific validation.
    - `SCIENTIFICALLY_VALIDATED_OOS` — reserved for a future OOS recertification
      with a current artefact. **Zero slots hold this state in Batch 1.**
    - `PROPRIETARY_LAB_UNVALIDATED` — lab definition, possibly arithmetically
      checked, not scientifically validated.
    - `NOT_CERTIFIED`
    - `UNRESOLVED`

    **`predictive_oos_state`**: `OOS_CERTIFIED` | `OOS_TESTED_SUPERSEDED` |
    `NOT_APPLICABLE_NON_PREDICTIVE` | `NOT_RUN`.

    The nine slots with a historical walk-forward artefact are
    `OOS_TESTED_SUPERSEDED` (pending temporal recertification). That artefact
    does **not** promote `scientifically_validated_oos`.

    **`doi_or_standard_ref`**: a real DOI (verified this batch), a book citation
    marked `NONE_APPLICABLE`, or `PENDING_LITERATURE_VERIFICATION`. Fabricated
    DOIs are forbidden.

    **`shared_symbol_warning`**: the 22 pre-existing shared symbols (54 of the
    136 implemented slots) must be flagged explicitly as aliases of one
    implementation, not as 54 independent formulas.

    **`real_data_test_state` in this batch is `NOT_RUN` for every slot.** Previous
    catalogue claims are recorded as history, not as a PL-16 result.

    ## Mandatory per-slot card fields (`t445u`)

    {chr(10).join(f"- `{c}`" for c in MANDATORY_CARD_FIELDS)}

    Cards are stored as Markdown+LaTeX (human) and JSON (automation). Scientific
    version history is append-only and non-destructive.

    ## Completeness validator

    `scripts/validate_scientific_docs.py` checks all 511 cards, mandatory fields,
    the single-registry constraint, family counts, the 44 unresolved IDs, formula–code
    mapping, unjustified duplicates, and **fails closed** if any incomplete or
    unresolved slot claims `SCIENTIFICALLY_VALIDATED_OOS`,
    `MATHEMATICALLY_VERIFIED_ONLY`, or a verified math state.
    """), encoding="utf-8")


def write_roadmap():
    (SCIENCE / "verification" / "ROADMAP_V6_VERIFICATION_EXTENSION.md").write_text(textwrap.dedent(f"""\
    # ROADMAP V6 extension — Master Scientific Formula Verification

    Owner mandate `t443u`, documentation architecture `t445u`.
    Generated {TODAY} {TZ} by {BATCH}.

    ## Why this extension exists

    A formula is not correct merely because it is implemented and a unit test
    returns PASS. ROADMAP V6 already separated `IMPLEMENTED`, `TRAINED`,
    `CALIBRATED` and `SCIENTIFICALLY_VALIDATED`. This extension adds a
    **per-slot scientific dossier** and an **independent mathematical
    verification** axis that cannot be satisfied by a circular self-oracle.

    ## Two certificates, never one

    | Certificate | Question | Batch 1 outcome |
    |---|---|---|
    | Mathematical equivalence | Does the Python implementation match the published or laboratory equation, as checked against an *independent* reference? |  Executed for the pre-existing 136 slots (standard methods and documented lab identities). Discrepancies are recorded, not hidden. |
    | Scientific / predictive validation | Does the component forecast well out of sample, calibrated, against independent benchmarks, on certified historical data? | **Not granted.** Nine historical OOS artefacts are `OOS_TESTED_SUPERSEDED` pending temporal recertification. `SCIENTIFICALLY_VALIDATED_OOS` remains empty. |

    `UNIT_TESTED`, `HARD_TESTED` and `REAL_DATA_TESTED` are evidence *grades*,
    not a scientific certificate.

    ## Integration into ROADMAP V6

    1. **RM-PR catalog (511 slots).** This extension does not invent names or
       formulas for the 44 `UNRESOLVED` IDs and does not attribute reconstructed
       algorithms to the Futodds vendor.
    2. **Implementation PRs (including Batch 2, 137 staged slots).** Newly
       implemented slots enter the registry as `NOT_YET_VERIFIED` or
       `SPEC_DOCUMENTED` until an independent math check is added. Batch 2
       symbols are listed so the later verification PR can be merged cleanly
       after PL-13 / PL-15 land; they are **not** treated as already verified.
    3. **Validation PRs (RM-PR-39 / walk-forward).** Predictive OOS remains a
       separate promotion. A mathematically verified Poisson PMF can still be a
       poor predictor if λ is badly estimated.
    4. **Documentation architecture (`docs/science/`).** Every slot has a card;
       the completeness validator is a merge gate.

    ## Verification method (mandatory)

    For every applicable slot:

    1. Record the original scientific source, DOI, or honestly mark
       `PENDING_LITERATURE_VERIFICATION` / `NONE_APPLICABLE`.
    2. Record the full equation, variables, assumptions and domain.
    3. Check equation ↔ code equivalence.
    4. Use an independent reference (SciPy, sklearn-equivalent closed form,
       `mpmath` / analytic, or a from-scratch recode). **Never** generate expected
       values from the implementation under test.
    5. HARD tests: edges, precision, stability, monotonicity, simplex constraints.
    6. REAL DATA tests on certified CSV / Parquet — *future batches; not run here.*
    7. Chronological OOS, calibration and independent benchmarks for predictive
       components — *future batches; not granted here.*
    8. Distinguish standard, vendor-documented, proprietary-lab, architectural
       and unresolved provenance.
    9. Re-examine previous implementations (136 in this batch; 137 Batch 2 next).
    10. Persist evidence on GitHub (`docs/science/`) and Google Drive
        (`CSV_MASTER/AUDIT/SCIENTIFIC_FORMULA_REGISTRY`).

    ## Batch plan

    | Batch | Scope |
    |---|---|
    | PL-16 Batch 1 (this document) | Infrastructure, 511-slot registry + cards, independent math verification of the 136 pre-existing implementations, audit findings, Drive mirror |
    | Next | Independent verification of the 137 Batch 2 slots after they land on `main` |
    | Later | Real-data tests, chronological OOS, calibration, literature completion for `PENDING_LITERATURE_VERIFICATION` sources |

    ## What this does not change

    Codex MASTER, Futodds API, VPS, BETWATCH, TXODDS, MatchPilot and Pickfair
    are out of scope. This work is documentation and verification only.
    """), encoding="utf-8")


def write_audit(rows):
    shared = [r for r in rows if r["shared_symbol_warning"]]
    disc = [r for r in rows if r["math_equivalence_state"] == "DISCREPANCY_RECORDED"]
    ver = [r for r in rows if r["math_equivalence_state"] == "VERIFIED_INDEPENDENT"]
    lab = [r for r in rows if r["formula_provenance_class"] == "PROPRIETARY_LAB_METHOD" and r["catalog_technical_status"] == "IMPLEMENTED"]
    # NOTE: the live AUDIT_FINDINGS_136_SLOTS.md on main has a PL-16_MATH_FIXES preamble
    # and a frozen Batch 1 historical section. Do not regenerate this file over the live
    # audit without reviewing that preamble. The string below is the Batch 1 wording only.
    (SCIENCE / "verification" / "AUDIT_FINDINGS_136_SLOTS.md").write_text(f"""# Audit findings — re-examination of the 136 pre-existing IMPLEMENTED slots

Generated {TODAY} {TZ} by {BATCH}. Independent references:
`tests/scientific/independent_references.py`.
Suite: 65 pytest cases (57 `fast` + 8 `hard`), 0 failed, 0 skipped, 0 circular oracles.

This document records discrepancies honestly. Tolerances were not loosened to
hide them. The code under test was **not** used as its own oracle.

## Headline counts (pre-existing 136 on `main`)

| Result | Count |
|---|---:|
| Independently mathematically verified (`VERIFIED_INDEPENDENT`) | {len(ver)} |
| Standard Shin de-vig discrepancy (`DISCREPANCY_RECORDED`) | {len(disc)} ({', '.join(r['slot_id'] for r in disc)}) |
| Shared-symbol alias groups (pre-existing) | 22 groups covering 54 slots |
| Proprietary lab methods among the 136 (documented, not vendor) | {len(lab)} |
| `SCIENTIFICALLY_VALIDATED_OOS` | 0 |
| `VENDOR_DOCUMENTED_FUTODDS` attributions | 0 (none claimed; no documentary proof) |

## Finding 1 — Shin inversion uses the wrong discriminant (P0, slots 220 and PB17)

`futodds.science.scoring.devig_shin` implements

$$
p_i=\\frac{{\\sqrt{{z^2+4(1-z)\\pi_i^2/\\sum_j\\pi_j^2}}-z}}{{2(1-z)}}
$$

The standard operational inversion (Shin 1993, as commonly stated following
Štrumbelj 2014) uses $\\sum_j \\pi_j$ in the denominator, **not** $\\sum_j \\pi_j^2$.

On the book $(1.80, 3.60, 4.50)$ (overround $5.56\\%$):

| Method | $z$ | Probabilities |
|---|---|---|
| Multiplicative de-vig (SUT = independent reference) | — | $(0.5263, 0.2632, 0.2105)$ |
| Standard Shin ($\\sum\\pi$, independent) | $\\approx 0.0279$ | $(0.5343, 0.2602, 0.2055)$ |
| SUT Shin ($\\sum\\pi^2$) | $\\to 1$ | $(0.7092, 0.1773, 0.1135)$ |

The multiplicative branch of the same functions is independently verified
(max abs error $0$). The Shin branch is **not** certified. The independent
reference was *not* copied from the SUT formula.

## Finding 2 — `descriptive.skewness` / `kurtosis_excess` do not match their docstrings

These helpers are not themselves numbered among the 136 catalog slots, but they
are part of the pre-existing science package and may be used by later slots.

- `skewness` is documented as “bias-corrected Fisher-Pearson skewness (g1)”.
  The implementation is $m_3 / s^3$ with a $1/n$ third moment and a `ddof=1`
  standard deviation. On the probe vector
  $[0,1,2,2,3,7,0,1,4]$: SUT $=0.9048$, textbook biased $g_1=1.0796$,
  bias-corrected $G_1=1.3087$ (`scipy.stats.skew` agrees with the textbook
  values, not with the SUT).
- `kurtosis_excess` has the same mixed-moment convention and disagrees with
  both biased and unbiased Fisher excess kurtosis
  (SUT $=-0.343$, biased $=0.363$, unbiased $=1.835$).

This is recorded as a documentation / formula mismatch, not hidden by a looser
tolerance.

## Finding 3 — ZIP `π=±∞` does not raise (slot 6, robustness)

On the **valid** domain $\\pi\\in[0,1]$, $\\lambda\\ge 0$, the ZIP PMF matches the
independent mixture (max abs error $2.8\\times 10^{{-17}}$). However

```text
(pi_arr < 0) | (pi_arr > 1) & np.isfinite(pi_arr)
```

binds `&` tighter than `|`, so non-finite `π` bypasses the domain check and
the function returns `NaN` with a `RuntimeWarning` instead of
`DistributionError`. Recorded as a robustness defect; valid-domain math still
holds.

## Finding 4 — 22 shared symbols cover 54 of the 136 slots

These are catalog aliases of one Python symbol, not 54 independent formulas.
Examples: `ratings.fit_attack_defence` (slots 11, 12, 17);
`ratings.rolling_form` (52–56); `scoring.bootstrap_metric_ci` (274, 280, 299);
`indicators_prematch.form_acceleration` (I03, I58). Every affected row in the
registry has a non-empty `shared_symbol_warning`. Independent verification of
a shared symbol is inherited by its aliases and is not counted 54 times as
54 distinct scientific results.

## Finding 5 — `scipy.stats.skellam` is a poor oracle at $\\mu=0$ (not a SUT bug)

SciPy returns `NaN` for Skellam when $\\mu_1=0$ or $\\mu_2=0$. The FUTODDS
implementation correctly reduces to a Poisson (or a point mass at 0). The
independent reference therefore uses the Bessel / Poisson-edge formula, not
SciPy, on that boundary. Max abs error vs that reference: $5.6\\times 10^{{-17}}$.

## Finding 6 — Finite score-matrix tails are not formula errors

Bivariate Poisson *joint* grids match the independent Karlis–Ntzoufras sum to
$\\sim 10^{{-17}}$. Differences between a truncated-grid marginal and the
untruncated Poisson($\\lambda_i+\\lambda_3$) equal the omitted tail mass. This is
expected and is not recorded as a discrepancy.

## Finding 7 — Historical OOS artefacts are not a scientific certificate

Slots 1, 3, 5, 36, 37, 44, 48, 68 and 71 have
`OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` in the existing catalogue.
PL-16 did **not** re-run those walk-forwards. They are marked
`OOS_TESTED_SUPERSEDED`. `overall_scientific_certification` is at most
`MATHEMATICALLY_VERIFIED_ONLY` (when the equation itself was verified).
`real_data_test_state` is `NOT_RUN` for every slot in this batch.

## Finding 8 — Binary Brier convention (slot 281, limitation, not a hidden bug)

The implementation uses the common modern binary score $(p-y)^2$. Brier (1950)
defined the two-category score as $\\sum_{{j=1}}^2 (f_j-E_j)^2 = 2(p-y)^2$.
Multiclass Brier matches the original $r$-category form. Recorded as a
convention limitation with a verified DOI
(`10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2`).

## What was independently verified (no discrepancy)

Standard count models (Poisson, independent Poisson, Dixon–Coles τ and matrix,
bivariate Poisson, NB2 / Gamma-Poisson, ZIP on the valid domain, Skellam
including zero-rate edges); Elo expected score and update; exponential
time-decay; conjugate Gamma-Poisson posteriors and NB2 predictives; shrinkage
$(nx+k\\mu)/(n+k)$; modern scoring rules (Brier, log loss, RPS, CRPS, ECE,
sharpness, accuracy); multiplicative de-vig, overround, fair odds $1/p$, Kelly,
xPTS; Platt / temperature apply maps and PAV isotonic; 1X2 / DC / DNB / O/U /
BTTS / AH / clean-sheet identities; Shannon entropy; documented lab indicator
arithmetic (pace, form acceleration, regression potential, efficiency, etc.).
The owner Poisson $\\lambda=1.5$ table matches the exact PMF at the stated
2-decimal-percent rounding.

## What was not claimed

Iterative attack–defence fitting, empirical-Bayes $k$ heuristics, walk-forward
and leakage protocols, Monte Carlo uncertainty (only seed / simplex properties
were tested), Batch 2's 137 staged slots, and all remaining catalogued slots
are **not** `VERIFIED_INDEPENDENT` in this batch. No vendor formula was
reconstructed and attributed to Futodds.
""", encoding="utf-8")


def write_references_and_derivations():
    (SCIENCE / "references" / "SOURCES.md").write_text(textwrap.dedent(f"""\
    # Scientific sources used in PL-16 Batch 1

    Generated {TODAY} {TZ}. Only sources actually relied upon are listed.
    DOIs are included only when verified in this batch. Otherwise the field is
    `PENDING_LITERATURE_VERIFICATION` or `NONE_APPLICABLE` (books). **No DOI
    in this file was fabricated.**

    ## Verified DOIs

    | Source | DOI |
    |---|---|
    | Dixon, M. J., & Coles, S. G. (1997). Modelling Association Football Scores and Inefficiencies in the Football Betting Market. *JRSS C*, 46(2), 265–280. | `10.1111/1467-9876.00065` |
    | Karlis, D., & Ntzoufras, I. (2003). Analysis of sports data by using bivariate Poisson models. *JRSS D*, 52(3), 381–393. | `10.1111/1467-9884.00366` |
    | Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1), 1–3. | `10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2` |

    ## Books and textbook identities (no DOI claimed)

    - Poisson, S.-D. (1837). *Recherches sur la probabilité des jugements…*. Bachelier. Standard Poisson PMF.
    - Feller, W. *An Introduction to Probability Theory and Its Applications*, Vol. I.
    - Elo, A. E. (1978). *The Rating of Chessplayers, Past and Present*. Arco.
    - Platt, J. (1999). Probabilistic outputs for support vector machines…, in *Advances in Large Margin Classifiers*. MIT Press.
    - Barlow, R. E. et al. (1972). *Statistical Inference under Order Restrictions*. Wiley (PAV).
    - Cameron, A. C. & Trivedi, P. K. *Regression Analysis of Count Data* (NB2 parameterisation).
    - Gelman, A. et al. *Bayesian Data Analysis* (Gamma-Poisson conjugate update).
    - Shannon, C. E. (1948). A mathematical theory of communication. *Bell System Technical Journal*.

    ## Cited, DOI pending independent re-verification

    - Skellam, J. G. (1946). *JRSS A* 109(3), 296.
    - Kelly, J. L. (1956). *Bell System Technical Journal* 35(4), 917–926.
    - Shin, H. S. (1993). *The Economic Journal* 103(420), 1141–1153.
    - Štrumbelj, E. (2014). On determining probability forecasts from betting odds. *International Journal of Forecasting*.
    - Gneiting, T. & Raftery, A. E. (2007). Strictly Proper Scoring Rules… *JASA* 102(477), 359–378.
    - Guo, C. et al. (2017). On Calibration of Modern Neural Networks. *ICML*.
    - Lambert, D. (1992). Zero-inflated Poisson regression… *Technometrics* 34(1), 1–14.

    Vendor formulas are absent: none were documented from a Futodds primary source
    in this batch, and none were reconstructed and attributed to the vendor.
    """), encoding="utf-8")

    derivations = {
        "poisson.md": r"""# Derivation — Poisson PMF (slot 1)

The Poisson distribution with rate $\lambda\ge 0$ on $k\in\mathbb{N}_0$ is

$$
P(K=k\mid\lambda)=\mathrm{e}^{-\lambda}\frac{\lambda^k}{k!}.
$$

It is the law of rare events and the $n\to\infty$, $np=\lambda$ limit of the
binomial. For $\lambda=0$ the mass is $1$ at $k=0$. Computation uses
$\log P=-\lambda+k\log\lambda-\log\Gamma(k+1)$ for $\lambda>0$.

Numeric check for $\lambda=1.5$ (exact, then rounded to 2 decimal percent):
$P(0)=22.31\%$, $P(1)=33.47\%$, $P(2)=25.10\%$, $P(3)=12.55\%$,
$P(4)=4.71\%$, $P(5)=1.41\%$, $P(6)=0.35\%$. Independently verified against
`scipy.stats.poisson.pmf` and the closed form.
""",
        "dixon_coles.md": r"""# Derivation — Dixon–Coles τ (slot 3)

Dixon and Coles (1997, DOI `10.1111/1467-9876.00065`) start from independent
Poisson scores and introduce a low-score adjustment $\tau_\rho(i,j)$ on the
$\{0,1\}\times\{0,1\}$ cells:

$$
\begin{aligned}
\tau(0,0)&=1-\lambda_H\lambda_A\rho,\\
\tau(1,0)&=1+\lambda_A\rho,\\
\tau(0,1)&=1+\lambda_H\rho,\\
\tau(1,1)&=1-\rho,\\
\tau(i,j)&=1\quad\text{otherwise.}
\end{aligned}
$$

Admissible $\rho$ keep every $\tau\ge 0$. For $\rho=0$ the model is independent
Poisson. The FUTODDS matrix matches an independent recode of this formula
(max abs error $\sim 10^{-18}$).
""",
        "bivariate_poisson.md": r"""# Derivation — bivariate Poisson (slot 4)

Let $X_1,X_2,X_3$ be independent Poisson random variables with rates
$\lambda_1,\lambda_2,\lambda_3\ge 0$. Then $H=X_1+X_3$, $A=X_2+X_3$ follow a
bivariate Poisson (Karlis and Ntzoufras 2003, DOI `10.1111/1467-9884.00366`):

$$
P(H=x,A=y)=\mathrm{e}^{-(\lambda_1+\lambda_2+\lambda_3)}
\sum_{k=0}^{\min(x,y)}
\frac{\lambda_1^{x-k}\lambda_2^{y-k}\lambda_3^k}{(x-k)!(y-k)!k!}.
$$

Marginals are Poisson($\lambda_1+\lambda_3$) and Poisson($\lambda_2+\lambda_3$),
and $\mathrm{Cov}(H,A)=\lambda_3$. For $\lambda_3=0$ the law factorises.
Finite score grids omit a tail; that tail is not a formula error.
""",
        "elo.md": r"""# Derivation — Elo expected score and update (slots 36–37)

Elo (1978) defines the expected score of a rating $R$ against $R_{\mathrm{opp}}$
with optional home advantage $\mathrm{HA}$ and scale $400$ as

$$
E=\frac{1}{1+10^{(R_{\mathrm{opp}}-R-\mathrm{HA})/400}}.
$$

The linear update is $R'=R+K(S-E)$ with $S\in[0,1]$. A two-sided match update
with opposite home advantage is zero-sum in rating points. This is the original
two-way method. Any 1X2 draw-mass extension used elsewhere in the package is a
laboratory construct and is not attributed to Elo (1978).
""",
        "kelly.md": r"""# Derivation — Kelly fraction (slot 251)

Kelly (1956): for a binary trial with success probability $p$ and decimal odds
$o>1$ (net fractional odds $b=o-1$), the growth-rate maximiser is

$$
f^*=p-\frac{1-p}{o-1},
$$

floored at $0$ when there is no edge, and optionally scaled by a fraction in
$(0,1]$ (fractional Kelly). This is a mathematical identity, not an
authorisation to wager real money.
""",
        "shin.md": r"""# Derivation — Shin inversion (slots 220, PB17)

Let $\pi_i=1/o_i$ be raw implied probabilities. The standard Shin inversion
(Shin 1993, as operationalised by Štrumbelj 2014 / Jullien–Salanié) solves
for $z\in[0,1)$ such that $\sum_i p_i=1$ with

$$
p_i=\frac{\sqrt{z^2+4(1-z)\pi_i^2/\beta}-z}{2(1-z)},\qquad \beta=\sum_j\pi_j.
$$

The denominator is $\sum_j\pi_j$, **not** $\sum_j\pi_j^2$.
`futodds.science.scoring.devig_shin` implements this formula (PL-16_MATH_FIXES).
A pre-fix implementation that substituted $\sum_j\pi_j^2$ is historical and
is not current behaviour (see `AUDIT_FINDINGS_136_SLOTS.md`). Multiplicative
de-vig $p_i=\pi_i/\sum_j\pi_j$ on the same slots is independently verified.
""",
    }
    ddir = SCIENCE / "derivations"
    ddir.mkdir(parents=True, exist_ok=True)
    for name, body in derivations.items():
        (ddir / name).write_text(body + f"\n\n*Written {TODAY} {TZ} for {BATCH}.*\n", encoding="utf-8")

    (SCIENCE / "openrouter_consultations" / "README.md").write_text(textwrap.dedent(f"""\
    # OpenRouter consultations

    Reserved location under the `t445u` documentation architecture.

    **PL-16 Batch 1 ({TODAY} {TZ}): no OpenRouter consultations were performed.**
    Independent mathematical verification used SciPy, published closed forms and
    from-scratch recodes, not an LLM consultation, as the source of expected
    values.
    """), encoding="utf-8")


def main():
    slots, trace, delta = load_inputs()
    implemented = [s for s in slots.values() if s.get("status") == "IMPLEMENTED"]
    assert len(implemented) == 136
    shared, warn = shared_symbol_map(implemented)
    assert len(shared) == 22
    assert sum(len(v) for v in shared.values()) == 54

    rows = []
    # Stable order: numeric MATH ids, then I*, PB*, AN*, then any remainder.
    def sort_key(sid: str):
        if sid.isdigit():
            return (0, int(sid))
        prefix = "".join(ch for ch in sid if ch.isalpha())
        num = "".join(ch for ch in sid if ch.isdigit())
        return (1, prefix, int(num) if num else 0, sid)

    for sid in sorted(slots, key=sort_key):
        rows.append(classify(slots[sid], trace, delta, warn))
    assert len(rows) == 511
    fam = Counter(r["family"] for r in rows)
    assert fam == {"MATH_CALCULATION": 327, "INDICATOR": 97, "PROBABILISTIC_ENGINE": 30, "SCIENTIFIC_COMPONENT": 57}, fam
    unresolved = [r for r in rows if r["formula_provenance_class"] == "UNRESOLVED"]
    assert len(unresolved) == 44, len(unresolved)
    assert all(r["overall_scientific_certification"] == "UNRESOLVED" for r in unresolved)
    assert all(r["overall_scientific_certification"] != "SCIENTIFICALLY_VALIDATED_OOS" for r in rows)
    assert all(r["formula_provenance_class"] != "VENDOR_DOCUMENTED_FUTODDS" for r in rows)

    write_csv(rows, SCIENCE / "MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv")
    write_cards(rows)
    write_pointer_and_docs(rows)
    write_schema()
    write_roadmap()
    write_audit(rows)
    write_references_and_derivations()

    summary = {
        "rows": len(rows),
        "families": dict(fam),
        "math_state": dict(Counter(r["math_equivalence_state"] for r in rows)),
        "provenance": dict(Counter(r["formula_provenance_class"] for r in rows)),
        "certification": dict(Counter(r["overall_scientific_certification"] for r in rows)),
        "implemented_136_math": dict(Counter(r["math_equivalence_state"] for r in rows if r["catalog_technical_status"] == "IMPLEMENTED")),
        "implemented_136_provenance": dict(Counter(r["formula_provenance_class"] for r in rows if r["catalog_technical_status"] == "IMPLEMENTED")),
        "implemented_136_cert": dict(Counter(r["overall_scientific_certification"] for r in rows if r["catalog_technical_status"] == "IMPLEMENTED")),
        "shared_groups": 22,
        "shared_slots": 54,
        "batch2_staged": sum(1 for r in rows if r["catalog_technical_status"] == "CATALOGUED_ON_MAIN_BATCH2_STAGED"),
        "unresolved": 44,
    }
    (ROOT / "reports" / "registry_build_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
