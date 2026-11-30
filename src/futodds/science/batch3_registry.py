"""Authoritative Batch 3 (t460u) slot registry.

Each record maps one CATALOGUED slot to a unique implementation symbol and
records, separately: provenance class, citation (DOIs only when verified
against Crossref), mathematical verification state, and LIVE scope.

Rules (t450u/t451u/t459u/t460u):
- OpenRouter lab cards are THEORY INPUT only; no AI formula is adopted
  automatically and multi-AI agreement is never treated as proof.
- VERIFIED_INDEPENDENT only when a test compares the code with an
  independent reference (SciPy/mpmath/closed form/brute force) in
  tests/scientific/test_batch3_independent_verification.py.
- LIVE_ONLY slots are pure mathematics, never wired into PRE-MATCH
  pipelines (enforced by tests/science/test_batch3_registry.py).
- The 44 UNRESOLVED slots are never touched.
- Nothing here is TRAINED, CALIBRATED, INTEGRATION_TESTED or
  SCIENTIFICALLY_VALIDATED.
"""

from __future__ import annotations

from typing import Any

from futodds.science.batch2_registry import UNRESOLVED_SLOT_IDS

VI = "VERIFIED_INDEPENDENT"
SD = "SPEC_DOCUMENTED"
STD = "STANDARD_SCIENTIFIC"
ALG = "ALGORITHM_ARCHITECTURE_COMPONENT"
LAB = "PROPRIETARY_LAB_METHOD"
NONE = "NONE_APPLICABLE"

PLAYER_GAP = ("DATA GAP: available historical CSVs contain no player/lineup/minutes/network data; "
              "REAL_DATA testing impossible until such data is licensed and ingested.")

# (slot_id, batch, module, symbol, provenance, verification, formula/spec, citation, doi, reference_method, limitations, live_only)
_ROWS: list[tuple] = [
    # ---------------- Batch 3A: machine learning (151-166)
    ("151", "3A", "ml_models", "logistic_regression_fit", STD, VI,
     "min_β −Σw_i[y_i log σ(b+x_iᵀβ) + (1−y_i) log(1−σ(·))] + (λ/2)||β||², Newton-IRLS; intercept unpenalised.",
     "Cox, D. R. (1958). The Regression Analysis of Binary Sequences. JRSS B 20(2), 215–242.",
     "10.1111/j.2517-6161.1958.tb00292.x",
     "Optimum compared with scipy.optimize.minimize (BFGS) on the same penalised NLL; gradient = 0 at the solution.",
     "Linear decision boundary; requires pre-kickoff features only.", False),
    ("152", "3A", "ml_models", "multinomial_logistic_fit", STD, VI,
     "P(Y=k|x)=exp(b_k+xᵀβ_k)/Σ_j exp(b_j+xᵀβ_j), reference class K (β_K=b_K=0), L2 on slopes, L-BFGS with analytic gradient.",
     "Cox, D. R. (1958) and McCullagh & Nelder (1989), Generalized Linear Models, 2nd ed., Chapman & Hall (multinomial logit).",
     "10.1111/j.2517-6161.1958.tb00292.x",
     "Analytic gradient compared with central finite differences; predicted probabilities compared with an independent softmax recode.",
     "Reference-class parametrisation; L2 shrinks slopes only.", False),
    ("153", "3A", "ml_models", "ordinal_logit_fit", STD, VI,
     "Proportional odds: P(Y≤k|x)=σ(θ_k−xᵀβ), θ_1<…<θ_{K−1}; P(Y=k)=P(Y≤k)−P(Y≤k−1).",
     "McCullagh, P. (1980). Regression Models for Ordinal Data. JRSS B 42(2), 109–142.",
     "10.1111/j.2517-6161.1980.tb01109.x",
     "Category probabilities recoded independently from the cumulative-logit definition and compared to machine precision; fitted β sign recovery on synthetic data.",
     "Assumes proportional odds (parallel lines) across cut-points.", False),
    ("154", "3A", "ml_models", "random_forest_fit", ALG, SD,
     "Bootstrap-aggregated CART trees (Gini), √d random features per split; probabilities = mean leaf class frequencies.",
     "Breiman, L. (2001). Random Forests. Machine Learning 45, 5–32.", "10.1023/A:1010933404324",
     "Algorithmic component: property tests (simplex outputs, determinism under seed, separable-data recovery). Not compared to scikit-learn.",
     "Pure NumPy reference implementation; slower than production libraries; no out-of-bag scoring.", False),
    ("155", "3A", "ml_models", "gradient_boosting_fit", ALG, SD,
     "Friedman LK_TreeBoost: least-squares trees on r_k=y_k−p_k, leaf γ=(K−1)/K·Σr/Σ|r|(1−|r|), F_k += ν·γ.",
     "Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. Ann. Statist. 29(5), 1189–1232.",
     "10.1214/aos/1013203451",
     "Algorithmic component: training log-loss decreases monotonically on synthetic data; outputs on simplex.",
     "Pure NumPy reference implementation; no subsampling.", False),
    ("156", "3A", "ml_models", "xgboost_fit", STD, VI,
     "Second-order regularised boosting: leaf w*=−G/(H+λ); split gain ½[G_L²/(H_L+λ)+G_R²/(H_R+λ)−(G_L+G_R)²/(H_L+H_R+λ)]−γ; softmax g=p−y, h=p(1−p).",
     "Chen, T. & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. KDD '16, 785–794.",
     "10.1145/2939672.2939785",
     "Leaf weight and gain closed forms recoded and checked against brute-force minimisation of the second-order objective; not the xgboost package.",
     "Implements the published objective, not the xgboost library (no sparsity-aware split, no column blocks).", False),
    ("157", "3A", "ml_models", "lightgbm_fit", ALG, SD,
     "Histogram (quantile-binned) GBDT with best-first leaf-wise growth limited by num_leaves; second-order gain/leaf weights.",
     "Ke, G. et al. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. NeurIPS 30.", NONE,
     "Algorithmic component: leaf count ≤ num_leaves, binning monotone, loss decreases. Not the lightgbm package.",
     "GOSS and EFB are not implemented; not the lightgbm library.", False),
    ("158", "3A", "ml_models", "catboost_fit", ALG, VI,
     "Ordered target statistic x̂_i=(Σ_{j≺i,c_j=c_i} y_j + a·p)/(#{j≺i,c_j=c_i}+a); symmetric (oblivious) trees with Newton leaves.",
     "Prokhorenkova, L. et al. (2018). CatBoost: unbiased boosting with categorical features. NeurIPS 31.", NONE,
     "Ordered target statistic compared with an independent O(n²) loop over the permutation; oblivious-tree depth/leaf structure checked.",
     "Ordered boosting of gradients not implemented; not the catboost library.", False),
    ("159", "3A", "ml_models", "gaussian_naive_bayes_fit", STD, VI,
     "P(y=k|x) ∝ π_k Π_j N(x_j; μ_kj, σ²_kj), variances + ε·max_j Var(x_j).",
     "Hastie, Tibshirani & Friedman (2009). The Elements of Statistical Learning, 2nd ed., §6.6.3. Springer.",
     "10.1007/978-0-387-84858-7",
     "Posterior recomputed independently with scipy.stats.norm.logpdf and Bayes' rule.",
     "Conditional-independence assumption rarely holds for football features.", False),
    ("160", "3A", "ml_models", "sgd_logistic_fit", ALG, SD,
     "SGD on logistic loss + (α/2)||w||², η_t=η0/(1+η0·α·t), Polyak–Ruppert averaging.",
     "Bottou, L. (2010). Large-Scale Machine Learning with Stochastic Gradient Descent. COMPSTAT 2010, 177–186.",
     "10.1007/978-3-7908-2604-3_16",
     "Algorithmic component: averaged iterate approaches the IRLS optimum (slot 151) on synthetic data.",
     "Stochastic; results depend on seed, schedule and epochs.", False),
    ("161", "3A", "ml_models", "mlp_fit", STD, VI,
     "One hidden tanh layer, softmax output, mean cross-entropy + (λ/2)(||W1||²+||W2||²), backprop gradient, L-BFGS.",
     "Rumelhart, D. E., Hinton, G. E. & Williams, R. J. (1986). Learning representations by back-propagating errors. Nature 323, 533–536.",
     "10.1038/323533a0",
     "Backprop gradient compared with central finite differences of the loss (independent numerical reference).",
     "Non-convex; local optima; small network only.", False),
    ("162", "3A", "ml_models", "ward_hierarchical_clustering", STD, VI,
     "Agglomerative Ward linkage via Lance–Williams: d(k,i∪j)=√[((n_i+n_k)d²_ik+(n_j+n_k)d²_jk−n_k d²_ij)/(n_i+n_j+n_k)].",
     "Ward, J. H. (1963). Hierarchical Grouping to Optimize an Objective Function. JASA 58(301), 236–244.",
     "10.1080/01621459.1963.10500845",
     "Merge heights compared with scipy.cluster.hierarchy.linkage(method='ward').",
     "O(n³) reference implementation; intended for team/league profiles (n ≤ few hundred).", False),
    ("163", "3A", "ml_models", "kmeans_fit", STD, VI,
     "Lloyd iterations c_j = mean{x : argmin_l ||x−c_l||² = j} from k-means++ seeding.",
     "Lloyd, S. (1982). Least squares quantization in PCM. IEEE Trans. Inf. Theory 28(2), 129–137; Arthur & Vassilvitskii (2007) SODA.",
     "10.1109/TIT.1982.1056489",
     "Given identical initial centroids, labels/centres compared with scipy.cluster.vq.kmeans2(minit='matrix').",
     "Local optimum depending on seeding.", False),
    ("164", "3A", "ml_models", "automl_select", ALG, SD,
     "Candidate (fit, predict) pairs scored by mean log-loss over chronological expanding folds; argmin selected.",
     "Hutter, Kotthoff & Vanschoren (eds.) (2019). Automated Machine Learning. Springer.", "10.1007/978-3-030-05318-5",
     "Algorithmic component: folds strictly chronological (train max index < test min index); deterministic leaderboard.",
     "Search space limited to supplied candidates; selection bias from multiple comparisons is not corrected here (see slot 178).", False),
    ("165", "3A", "ml_models", "tpe_minimize", ALG, SD,
     "TPE: split history at γ-quantile into good/bad sets, Parzen densities l(x), g(x); next x maximises l(x)/g(x).",
     "Bergstra, J., Bardenet, R., Bengio, Y. & Kégl, B. (2011). Algorithms for Hyper-Parameter Optimization. NeurIPS 24.", NONE,
     "Algorithmic component: finds near-optimum of convex test functions; respects bounds. Not the Optuna library.",
     "Independent per-dimension Parzen estimators; no conditional search spaces.", False),
    ("166", "3A", "ml_models", "time_decay_logistic_fit", STD, VI,
     "Sample weights φ(t)=exp(−ξ·age), age ≥ 0 (future rows rejected), applied to the weighted logistic NLL.",
     "Dixon, M. J. & Coles, S. G. (1997). Modelling Association Football Scores and Inefficiencies in the Football Betting Market. JRSS C 46(2), 265–280.",
     "10.1111/1467-9876.00065",
     "Weights compared with closed-form exp(−ξ·age); ξ=0 reproduces unweighted fit; weighted fit equals fit on replicated rows for integer weights.",
     "ξ must be chosen out of sample.", False),
    # ---------------- ensembles / selection
    ("171", "3A", "model_selection", "chronological_stacking", ALG, SD,
     "Stacked generalisation: meta multinomial logit on base log-probabilities, trained only on rows before each fold.",
     "Wolpert, D. H. (1992). Stacked generalization. Neural Networks 5(2), 241–259.", "10.1016/S0893-6080(05)80023-1",
     "Algorithmic component: leak test (perturbing future labels leaves earlier predictions unchanged).",
     "Requires base predictions that are themselves out-of-sample.", False),
    ("172", "3A", "model_selection", "meta_learner_weights", STD, VI,
     "min_{w∈Δ} −Σ_i log Σ_m w_m p_{m,i,y_i} (log-score-optimal linear pool).",
     "Gneiting, T. & Raftery, A. E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. JASA 102(477), 359–378.",
     "10.1198/016214506000001437",
     "Optimum compared with scipy.optimize.minimize(SLSQP) on the simplex.",
     "Linear pools are under-dispersed-prone; weights must be fitted out of sample.", False),
    ("175", "3A", "model_selection", "league_specific_ensemble_weights", LAB, SD,
     "w_l = α_l ŵ_l + (1−α_l) ŵ_global, α_l = n_l/(n_l+k).",
     "PROPRIETARY_LAB_METHOD (empirical-Bayes style shrinkage of per-league pool weights). Not a Futodds vendor formula.", NONE,
     "Documented arithmetic: k=0 ⇒ league weights; k→∞ ⇒ global weights; weights remain on the simplex.",
     "k is a hyperparameter to be chosen out of sample.", False),
    ("178", "3A", "model_selection", "automatic_model_selection", ALG, SD,
     "argmin mean OOS loss; models retained if Holm-adjusted DM p ≥ α versus the best.",
     "Diebold & Mariano (1995) JBES 13(3), 253–263; Holm, S. (1979) Scand. J. Statist. 6(2), 65–70 (JSTOR 4615733).",
     "10.1080/07350015.1995.10524599",
     "Algorithmic component built on slot 179 and Holm adjustment (Holm adjustment verified by brute-force recode).",
     "Simplified model-confidence-set; not Hansen–Lunde–Nason MCS.", False),
    ("179", "3A", "model_selection", "diebold_mariano_test", STD, VI,
     "DM = d̄/√(V̂/T), V̂ = γ̂_0 + 2Σ_{k<h} γ̂_k; HLN factor √[(T+1−2h+h(h−1)/T)/T], t_{T−1} reference.",
     "Diebold, F. X. & Mariano, R. S. (1995). Comparing Predictive Accuracy. JBES 13(3), 253–263; Harvey, Leybourne & Newbold (1997) IJF 13(2), 281–291.",
     "10.1080/07350015.1995.10524599",
     "For h=1 without HLN the statistic equals a one-sample z on d computed with numpy; for h=1 with HLN equals the scipy.stats.ttest_1samp statistic and p-value.",
     "Asymptotic test; serially dependent losses need h>1 or block bootstrap.", False),
    ("180", "3A", "model_selection", "model_promotion_gate", LAB, SD,
     "promote ⇔ n ≥ n_min ∧ DM(challenger<champion) p<α ∧ ECE_ch ≤ ECE_champ + tol.",
     "PROPRIETARY_LAB_METHOD governance rule. Not a Futodds vendor formula.", NONE,
     "Documented rule: each failing condition yields an explicit reason.",
     "Thresholds are policy choices, not statistical facts.", False),
    ("182", "3A", "monte_carlo_ext", "antithetic_control_variate_home_win", STD, VI,
     "Antithetic pairs (U,1−U) through Poisson inverse CDFs plus control variate H−A with known mean λ_H−λ_A.",
     "Glasserman, P. (2003). Monte Carlo Methods in Financial Engineering, ch. 4. Springer.", "10.1007/978-0-387-21617-1",
     "Estimate compared with the exact Σ_{i>j} Poi(i)Poi(j) (SciPy) within 4 MC standard errors; SE smaller than crude.",
     "Variance reduction depends on correlation with the control.", False),
    ("183", "3A", "monte_carlo_ext", "simulate_match_outcomes", STD, VI,
     "n i.i.d. draws (default 100 000) from the normalised joint score matrix; p̂ ± √(p̂(1−p̂)/n).",
     "Glasserman, P. (2003). Monte Carlo Methods in Financial Engineering, ch. 1. Springer.", "10.1007/978-0-387-21617-1",
     "Empirical 1X2/O2.5/BTTS frequencies compared with exact matrix sums within 4 MC standard errors.",
     "Monte Carlo error O(n^{-1/2}); exact sums are preferable when the matrix is available.", False),
    ("186", "3A", "monte_carlo_ext", "conditional_mc_home_win", STD, VI,
     "Rao–Blackwellised estimator mean_i[1 − F_Poi(A_i; λ_H)], A_i ~ Poi(λ_A).",
     "Glasserman, P. (2003). Monte Carlo Methods in Financial Engineering, §4.1. Springer.", "10.1007/978-0-387-21617-1",
     "Compared with the exact P(H>A) from SciPy within 4 standard errors; variance ≤ crude estimator.",
     "Requires a tractable conditional distribution.", False),
    ("204", "3A", "market_engines_b3", "clean_sheet_engine", STD, VI,
     "P(home CS)=Σ_i P(i,0); P(away CS)=Σ_j P(0,j); fair odds 1/p.",
     "Dixon & Coles (1997) JRSS C 46(2) score model; Maher (1982) independent Poisson.", "10.1111/1467-9876.00065",
     "Independent Poisson: P(home CS)=e^{−λ_A} closed form; Dixon–Coles: τ-adjusted closed form recomputed.",
     "Related to PB11 ScoreMatrix.clean_sheet; distinct engine symbol returning both sides and fair odds.", False),
    ("205", "3A", "market_engines_b3", "win_to_nil_engine", STD, VI,
     "P(home WTN)=Σ_{i≥1}P(i,0)=e^{−λ_A}(1−e^{−λ_H}) under independence.",
     "Maher, M. J. (1982). Modelling association football scores. Statistica Neerlandica 36(3), 109–118.", "10.1111/j.1467-9574.1982.tb00782.x",
     "Closed form e^{−λ_A}(1−e^{−λ_H}) under independent Poisson (truncation error < 1e-12).",
     "Distinct engine; related to ScoreMatrix.win_to_nil.", False),
    ("209", "3A", "market_engines_b3", "goal_threshold_engine", STD, VI,
     "P(X ≥ k) for home, away and total goals, k=1..K, from the joint matrix; fair odds.",
     "Maher, M. J. (1982). Modelling association football scores. Statistica Neerlandica 36(3), 109–118.", "10.1111/j.1467-9574.1982.tb00782.x",
     "Compared with scipy.stats.poisson.sf for marginals and total Poisson(λ_H+λ_A) under independence.",
     "Related to PB01/slot 28; distinct multi-threshold engine.", False),
    ("213", "3A", "market_engines_b3", "conditional_event_engine", STD, VI,
     "P(A|B)=P(A∩B)/P(B) over named score events; lift = P(A|B)/P(A); NaN if P(B)=0.",
     "Kolmogorov, A. N. (1933/1956). Foundations of the Theory of Probability. Chelsea.", NONE,
     "Brute-force enumeration over score cells in the test; P(home_win|btts) etc. compared.",
     "Related to PB14 conditional_probability; this engine adds the event algebra over a score matrix.", False),
    ("260", "3A", "market_engines_b3", "portfolio_standard_deviation", STD, VI,
     "σ_p = √(wᵀΣw), Σ symmetric PSD.",
     "Markowitz, H. (1952). Portfolio Selection. J. Finance 7(1), 77–91.", "10.1111/j.1540-6261.1952.tb01525.x",
     "Compared with numpy std of simulated portfolio returns (large sample) and √ of slot 259 portfolio_variance.",
     "√ of slot 259; adds PSD/symmetry validation.", False),
    ("301", "3A", "model_selection", "tree_feature_importance", STD, SD,
     "Mean decrease in Gini impurity, weighted by node sample share, averaged over trees, normalised to 1.",
     "Breiman, L. (2001). Random Forests. Machine Learning 45, 5–32.", "10.1023/A:1010933404324",
     "Property tests: non-negative, sums to 1, irrelevant noise feature ranked below the signal feature.",
     "MDI is biased toward high-cardinality features (Strobl et al. 2007).", False),
    ("303", "3A", "model_selection", "model_contribution_shapley", STD, VI,
     "φ_i = Σ_{S⊆N∖i} |S|!(M−|S|−1)!/M! [v(S∪i)−v(S)], v(S)=log K − LL(equal pool of S).",
     "Shapley, L. S. (1953). A Value for n-Person Games. Contributions to the Theory of Games II, 307–317.",
     "10.1515/9781400881970-018",
     "Efficiency Σφ=v(N) and comparison with an independent permutation-average Shapley recode.",
     "Exponential cost; M ≤ 12.", False),
    ("304", "3A", "model_selection", "permutation_feature_importance", STD, SD,
     "I_j = E_perm[LL(X with column j permuted)] − LL(X) on held-out rows.",
     "Breiman (2001); Fisher, A., Rudin, C. & Dominici, F. (2019). JMLR 20(177), 1–81.", "10.1023/A:1010933404324",
     "Property tests: irrelevant feature ≈ 0, signal feature > 0, determinism under seed.",
     "Correlated features share importance.", False),
    ("306", "3A", "model_selection", "market_predictability", STD, VI,
     "SS = 1 − LL_model/LL_climatology; normalised entropy H(clim)/log K.",
     "Gneiting & Raftery (2007) JASA 102(477), 359–378 (log score; skill scores).", "10.1198/016214506000001437",
     "Entropy compared with scipy.stats.entropy; log-losses with independent recode.",
     "Skill relative to climatology only; market baseline comparison is in the engine report.", False),
    ("317", "3A", "model_selection", "champion_challenger_backtest", STD, SD,
     "Paired per-row log-loss differences on identical OOS rows; DM/HLN test and moving-block bootstrap CI.",
     "Diebold & Mariano (1995); Künsch, H. R. (1989). Ann. Statist. 17(3), 1217–1241.", "10.1214/aos/1176347265",
     "Composed of verified slot 179 and a block bootstrap; CI covers the mean difference.",
     "Block length is a tuning parameter.", False),
    ("318", "3A", "model_selection", "model_version_comparison", STD, VI,
     "All pairwise DM tests between versions with Holm step-down adjustment.",
     "Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scand. J. Statist. 6(2), 65–70 (JSTOR 4615733).",
     NONE,
     "Holm adjustment compared with an independent brute-force implementation.",
     "Pairwise testing grows as M².", False),
    ("319", "3A", "model_selection", "probability_of_backtest_overfitting", STD, SD,
     "CSCV: for each half-split of S blocks, λ=logit(rank_OOS(n*)/(N+1)) of the IS-best configuration; PBO = P(λ ≤ 0).",
     "Bailey, D. H., Borwein, J., López de Prado, M. & Zhu, Q. J. (2016/2017). The probability of backtest overfitting. J. Computational Finance 20(4).",
     "10.21314/JCF.2016.322",
     "Property tests: pure-noise configurations give PBO near 0.5; one dominant configuration gives PBO ≈ 0.",
     "Requires a performance matrix over many configurations.", False),
    ("45", "3A", "player_models", "gaussian_process_team_strength", STD, VI,
     "GP posterior μ*=m+K*ᵀ(K+σ²I)⁻¹(y−m), Σ*=K**−K*ᵀ(K+σ²I)⁻¹K*, RBF kernel in time.",
     "Rasmussen, C. E. & Williams, C. K. I. (2006). Gaussian Processes for Machine Learning, Alg. 2.1. MIT Press.",
     "10.7551/mitpress/3206.001.0001",
     "Posterior mean/cov compared with direct matrix inversion; log marginal likelihood compared with scipy.stats.multivariate_normal.logpdf.",
     "Hyperparameters must be fitted on past data only.", False),
    ("117", "3A", "player_models", "suspension_impact", LAB, VI,
     "E[ΔS] = Σ_i q_i s_i (r'_i − r_i); λ multiplier exp(ε·E[ΔS]).",
     "PROPRIETARY_LAB_METHOD (expected value under independent absence). Not a Futodds vendor formula.", NONE,
     "Expectation verified by brute-force enumeration over all 2^n absence patterns.",
     PLAYER_GAP, False),
    ("118", "3A", "player_models", "lineup_strength", LAB, VI,
     "S = Σ r_i m_i / Σ m_i.", "PROPRIETARY_LAB_METHOD (minutes-weighted mean rating). Not a Futodds vendor formula.", NONE,
     "numpy.average with weights.", PLAYER_GAP, False),
    ("119", "3A", "player_models", "lineup_sniper_expected_strength", LAB, VI,
     "E[S] = Σ p_i r_i / n; Var = Σ p_i(1−p_i) r_i² / n² (independent Bernoulli starts).",
     "PROPRIETARY_LAB_METHOD. Not a Futodds vendor formula.", NONE,
     "Mean/variance compared with Monte Carlo of independent Bernoulli selections (4 SE).", PLAYER_GAP, False),
    ("120", "3A", "player_models", "expected_vs_official_lineup", LAB, SD,
     "ΔS = S_official − E[S]; z = ΔS/sd; surprise starters/absentees by p<0.5 / p≥0.5.",
     "PROPRIETARY_LAB_METHOD. Not a Futodds vendor formula.", NONE,
     "Documented arithmetic checked in unit tests.", PLAYER_GAP + " Official lineups are published ~60 min before kickoff.", False),
    ("121", "3A", "player_models", "player_xg_contribution", LAB, VI,
     "xG/90 = 90·xG/min; share = xG/team xG; shrunk share = w·share + (1−w)/n, w=min/(min+m0).",
     "PROPRIETARY_LAB_METHOD (credibility shrinkage, Bühlmann 1967 style). Not a Futodds vendor formula.", NONE,
     "Arithmetic recoded independently.", PLAYER_GAP, False),
    ("122", "3A", "player_models", "player_elo_contribution", STD, VI,
     "Ridge APM: ĉ = (XᵀX+λI)⁻¹Xᵀd on per-match team Elo changes.",
     "Hoerl, A. E. & Kennard, R. W. (1970). Ridge Regression. Technometrics 12(1), 55–67; Sill (2010) MIT SSAC (APM).",
     "10.1080/00401706.1970.10488634",
     "Compared with scipy.linalg.lstsq on the augmented system [X; √λI].", PLAYER_GAP, False),
    ("123", "3A", "player_models", "missing_player_impact", LAB, VI,
     "ΔS = Σ_{i∈missing} s_i(r'_i − r_i); λ multiplier exp(ε·ΔS).",
     "PROPRIETARY_LAB_METHOD. Not a Futodds vendor formula.", NONE,
     "Arithmetic recoded independently.", PLAYER_GAP, False),
    ("124", "3A", "player_models", "player_pair_synergy", STD, VI,
     "Interaction contrast (ȳ_AB − ȳ_A) − (ȳ_B − ȳ_∅) of a 2×2 factorial layout.",
     "Montgomery, D. C. (2017). Design and Analysis of Experiments, 9th ed., ch. 5 (two-factor interaction). Wiley.", NONE,
     "Equals the interaction coefficient of an OLS fit y ~ A + B + A·B (numpy lstsq).", PLAYER_GAP, False),
    ("125", "3A", "player_models", "network_synergy", STD, VI,
     "λ₂(L), L = D − W (algebraic connectivity); eigenvector centrality of W.",
     "Fiedler, M. (1973). Algebraic connectivity of graphs. Czech. Math. J. 23(2), 298–305.", "10.21136/CMJ.1973.101168",
     "λ₂ compared with scipy.sparse.csgraph.laplacian + scipy.linalg.eigh; path graph closed form 2−2cos(π/n).",
     PLAYER_GAP, False),
    ("126", "3A", "player_models", "graph_convolution_forward", STD, VI,
     "H^{l+1} = ReLU(D̃^{-1/2}(A+I)D̃^{-1/2} H^l W^l).",
     "Kipf, T. N. & Welling, M. (2017). Semi-Supervised Classification with Graph Convolutional Networks. ICLR (arXiv:1609.02907).", NONE,
     "Normalised adjacency compared with an element-wise recode Â_ij = Ã_ij/√(d_i d_j).",
     PLAYER_GAP + " Forward pass only; weights are not trained here.", False),
    ("127", "3A", "player_models", "player_embeddings_ppmi_svd", STD, VI,
     "PPMI_ij = max(0, log P(i,j)/(P(i)P(j))); E = U_d Σ_d^{1/2}.",
     "Levy, O. & Goldberg, Y. (2014). Neural Word Embedding as Implicit Matrix Factorization. NeurIPS 27.", NONE,
     "PPMI recoded element-wise; E Eᵀ equals the best rank-d approximation's U Σ Uᵀ (scipy.linalg.svd).",
     PLAYER_GAP, False),
]

_KEYS = ("slot_id", "batch", "module", "symbol", "provenance", "math_state", "formula", "citation", "doi",
         "reference_method", "limitations", "live_only")


def _expand(row: tuple) -> dict[str, Any]:
    d = dict(zip(_KEYS, row))
    d["implementation_module"] = "futodds.science." + d.pop("module")
    d["implementation_symbol"] = d.pop("symbol")
    d["formula_attribution"] = (
        ("Standard published method; technical laboratory implementation. " if d["provenance"] == STD else
         "Published algorithm architecture; reference implementation. " if d["provenance"] == ALG else
         "Laboratory definition by FUTODDS research. ")
        + "Not a Futodds vendor formula. OpenRouter lab cards used as theory input only. "
        "Not trained, calibrated or scientifically validated OOS."
    )
    d["technical_status"] = "IMPLEMENTED"
    d["training_status"] = "NOT_TRAINED"
    d["calibration_status"] = "NOT_CALIBRATED"
    d["validation_status"] = "NOT_VALIDATED"
    d["scientifically_validated_oos"] = False
    d["integration_tested"] = False
    d["scope"] = "LIVE_ONLY" if d["live_only"] else "PRE_MATCH"
    return d


SLOTS: list[dict[str, Any]] = [_expand(r) for r in _ROWS]


def slot_ids() -> list[str]:
    return [s["slot_id"] for s in SLOTS]


def symbols() -> dict[str, str]:
    return {s["slot_id"]: s["implementation_module"] + ":" + s["implementation_symbol"] for s in SLOTS}


def verified_independent_ids() -> set[str]:
    return {s["slot_id"] for s in SLOTS if s["math_state"] == VI}


def live_only_ids() -> set[str]:
    return {s["slot_id"] for s in SLOTS if s["live_only"]}


def assert_registry_integrity() -> None:
    ids = slot_ids()
    if len(ids) != len(set(ids)):
        raise AssertionError("duplicate slot ids in Batch 3 registry")
    syms = list(symbols().values())
    if len(syms) != len(set(syms)):
        raise AssertionError("duplicate implementation symbols in Batch 3 registry")
    if set(ids) & UNRESOLVED_SLOT_IDS:
        raise AssertionError("Batch 3 must not touch UNRESOLVED slots")
    for s in SLOTS:
        if s["math_state"] not in {VI, SD}:
            raise AssertionError(f"{s['slot_id']}: invalid math state")
        if s["doi"] != NONE and not s["doi"].startswith("10."):
            raise AssertionError(f"{s['slot_id']}: malformed DOI")


# Slots actually executed on real historical CSV rows in
# tests/real_data/test_batch3_real_data.py (honest coverage list).
REAL_DATA_TESTED_IDS: set[str] = {"151", "152", "153", "159", "166", "172", "179", "204", "205", "209", "213", "306", "317"}
