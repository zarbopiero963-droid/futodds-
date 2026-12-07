"""Batch 3 (t460u) ensemble, model-selection and validation laboratory.

Slots 171, 172, 175, 178, 179, 180, 301, 303, 304, 306, 317, 318, 319.
Every routine works on *out-of-sample* probability matrices supplied by
the caller; none of them trains on, or peeks at, the evaluation rows.
Not Futodds vendor formulas; not SCIENTIFICALLY_VALIDATED.
"""

from __future__ import annotations

import itertools
import math
from typing import Any, Callable, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize, stats

from futodds.science.b3_common import (
    ScienceBatch3Error,
    as_labels,
    as_matrix,
    as_prob_matrix,
    as_vector,
    multiclass_log_loss,
    per_row_log_loss,
    require_int,
    require_probability,
    softmax,
)
from futodds.science.ml_models import (
    chronological_folds,
    multinomial_logistic_fit,
    multinomial_logistic_predict_proba,
)


def _stack_probs(base_probs: Sequence[ArrayLike]) -> NDArray[np.floating]:
    if len(base_probs) == 0:
        raise ScienceBatch3Error("need at least one base model")
    mats = [as_prob_matrix(p, f"base_probs[{i}]") for i, p in enumerate(base_probs)]
    shape = mats[0].shape
    if any(m.shape != shape for m in mats):
        raise ScienceBatch3Error("base probability matrices must share a shape")
    return np.stack(mats, axis=0)  # (M, n, K)


# --------------------------------------------------------------------------- 172
def linear_pool(base_probs: Sequence[ArrayLike], weights: ArrayLike) -> NDArray[np.floating]:
    B = _stack_probs(base_probs)
    w = as_vector(weights, "weights")
    if w.size != B.shape[0] or np.any(w < -1e-12) or abs(w.sum() - 1) > 1e-9:
        raise ScienceBatch3Error("weights must be a probability vector over models")
    return np.tensordot(np.clip(w, 0, None), B, axes=1)


def meta_learner_weights(base_probs: Sequence[ArrayLike], y: ArrayLike) -> dict[str, Any]:
    """Log-loss-optimal convex weights of a linear opinion pool
    (min_w −Σ log Σ_m w_m p_{m,i,y_i}, w ∈ simplex), softmax-parametrised."""
    B = _stack_probs(base_probs)
    y = as_labels(y, B.shape[2])
    py = np.clip(B[:, np.arange(y.size), y], 1e-15, 1)  # (M, n)
    M = B.shape[0]

    def f(z):
        w = softmax(z)
        mix = w @ py
        val = -np.sum(np.log(mix))
        g_w = -(py / mix).sum(axis=1)
        g_z = w * (g_w - w @ g_w)
        return float(val), g_z

    res = optimize.minimize(f, np.zeros(M), jac=True, method="L-BFGS-B",
                           options={"maxiter": 5000, "gtol": 1e-12, "ftol": 1e-15})
    w = softmax(res.x)
    return {"weights": w, "log_loss": float(res.fun) / y.size}


# --------------------------------------------------------------------------- 171
def chronological_stacking(base_probs: Sequence[ArrayLike], y: ArrayLike, *, n_folds: int = 4, l2: float = 1e-2) -> dict[str, Any]:
    """Stacked generalisation (Wolpert 1992) with a time-respecting meta-learner.

    Rows must be in chronological order. For fold f the multinomial-logistic
    meta-model is trained only on rows strictly before the fold, using the
    base models' log-probabilities as features; rows before the first fold
    receive NaN (no prediction without past data)."""
    B = _stack_probs(base_probs)
    M, n, K = B.shape
    y = as_labels(y, K)
    feats = np.log(np.clip(B, 1e-15, 1)).transpose(1, 0, 2).reshape(n, M * K)
    out = np.full((n, K), np.nan)
    for tr, te in chronological_folds(n, n_folds):
        if np.unique(y[tr]).size < 2:
            continue
        m = multinomial_logistic_fit(feats[tr], y[tr], K, l2=l2)
        out[te] = multinomial_logistic_predict_proba(m, feats[te])
    return {"oos_probs": out, "first_scored_row": int(np.argmax(~np.isnan(out[:, 0])))}


# --------------------------------------------------------------------------- 175
def league_specific_ensemble_weights(base_probs: Sequence[ArrayLike], y: ArrayLike, leagues: Sequence[Any], *,
                                     shrinkage_k: float = 200.0) -> dict[str, Any]:
    """Per-league pool weights shrunk to global weights:
    w_l = α_l·ŵ_l + (1−α_l)·ŵ_global, α_l = n_l / (n_l + k)."""
    B = _stack_probs(base_probs)
    y = as_labels(y, B.shape[2])
    lg = np.asarray(list(leagues), dtype=object)
    if lg.size != y.size:
        raise ScienceBatch3Error("leagues length mismatch")
    if shrinkage_k < 0:
        raise ScienceBatch3Error("shrinkage_k must be >= 0")
    g = meta_learner_weights(list(B), y)["weights"]
    per = {}
    for L in dict.fromkeys(lg.tolist()):
        m = lg == L
        n_l = int(m.sum())
        wl = meta_learner_weights([b[m] for b in B], y[m])["weights"]
        a = n_l / (n_l + shrinkage_k) if (n_l + shrinkage_k) > 0 else 1.0
        per[L] = {"weights": a * wl + (1 - a) * g, "alpha": a, "n": n_l}
    return {"global_weights": g, "leagues": per}


# --------------------------------------------------------------------------- 179
def diebold_mariano_test(loss_a: ArrayLike, loss_b: ArrayLike, *, h: int = 1, hln_correction: bool = True) -> dict[str, float]:
    """Diebold–Mariano (1995) test of equal predictive accuracy on d_t = L_a − L_b,
    Newey–West HAC variance with lag h−1; optional Harvey–Leybourne–Newbold
    (1997) small-sample correction with Student-t reference. Negative statistic
    ⇒ model a has lower loss."""
    a = as_vector(loss_a, "loss_a")
    b = as_vector(loss_b, "loss_b")
    if a.size != b.size or a.size < 3:
        raise ScienceBatch3Error("loss vectors must have equal length >= 3")
    h = require_int("h", h)
    d = a - b
    T = d.size
    dbar = d.mean()
    dc = d - dbar
    gamma0 = float(dc @ dc / T)
    var = gamma0
    for k in range(1, h):
        var += 2 * float(dc[k:] @ dc[:-k] / T)
    if var <= 0:
        return {"statistic": 0.0 if dbar == 0 else math.copysign(math.inf, dbar), "p_value": 0.0 if dbar != 0 else 1.0,
                "mean_diff": float(dbar), "n": T}
    dm = dbar / math.sqrt(var / T)
    if hln_correction:
        dm *= math.sqrt((T + 1 - 2 * h + h * (h - 1) / T) / T)
        p = 2 * stats.t.sf(abs(dm), df=T - 1)
    else:
        p = 2 * stats.norm.sf(abs(dm))
    return {"statistic": float(dm), "p_value": float(p), "mean_diff": float(dbar), "n": T}


def champion_challenger_compare(loss_champion: ArrayLike, loss_challenger: ArrayLike, *, alpha: float = 0.05) -> dict[str, Any]:
    """Champion/challenger decision on paired OOS losses (lower is better)."""
    r = diebold_mariano_test(loss_challenger, loss_champion)
    better = r["mean_diff"] < 0 and r["p_value"] < require_probability("alpha", alpha)
    return {"challenger_wins": bool(better), **r}


# --------------------------------------------------------------------------- 178
def holm_adjust(p_values: ArrayLike) -> NDArray[np.floating]:
    """Holm (1979) step-down family-wise adjusted p-values."""
    p = as_vector(p_values, "p_values")
    if np.any((p < 0) | (p > 1)):
        raise ScienceBatch3Error("p-values must lie in [0, 1]")
    m = p.size
    order = np.argsort(p, kind="mergesort")
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def automatic_model_selection(loss_matrix: ArrayLike, names: Sequence[str], *, alpha: float = 0.05) -> dict[str, Any]:
    """Pick the model with the lowest mean OOS loss and report the set of models
    not significantly worse than it (DM vs best, Holm-adjusted)."""
    L = as_matrix(loss_matrix, "loss_matrix")
    names = list(names)
    if L.shape[1] != len(names) or len(set(names)) != len(names):
        raise ScienceBatch3Error("names must be unique and match loss_matrix columns")
    means = L.mean(axis=0)
    best = int(np.argmin(means))
    others = [j for j in range(L.shape[1]) if j != best]
    pv = [diebold_mariano_test(L[:, j], L[:, best])["p_value"] for j in others]
    adj = holm_adjust(pv) if pv else np.array([])
    keep = [names[best]] + [names[j] for j, pa in zip(others, adj) if pa >= alpha]
    return {"best": names[best], "mean_loss": dict(zip(names, means.tolist())), "not_significantly_worse": keep,
            "holm_p_vs_best": {names[j]: float(pa) for j, pa in zip(others, adj)}}


# --------------------------------------------------------------------------- 180
def model_promotion_gate(loss_champion: ArrayLike, loss_challenger: ArrayLike, *, ece_champion: float, ece_challenger: float,
                         alpha: float = 0.05, ece_tolerance: float = 0.005, min_n: int = 500) -> dict[str, Any]:
    """Deterministic promotion rule: promote iff n ≥ min_n, the challenger has
    significantly lower OOS loss (DM/HLN, α) and its ECE is not worse than the
    champion's by more than ``ece_tolerance``. Reasons are always returned."""
    ece_champion = require_probability("ece_champion", ece_champion)
    ece_challenger = require_probability("ece_challenger", ece_challenger)
    ece_tolerance = require_probability("ece_tolerance", ece_tolerance)
    min_n = require_int("min_n", min_n)
    cmp_ = champion_challenger_compare(loss_champion, loss_challenger, alpha=alpha)
    reasons = []
    if cmp_["n"] < min_n:
        reasons.append(f"n={cmp_['n']} < min_n={min_n}")
    if not cmp_["challenger_wins"]:
        reasons.append("no significant loss improvement")
    if ece_challenger > ece_champion + ece_tolerance:
        reasons.append("calibration (ECE) degraded beyond tolerance")
    return {"promote": not reasons, "reasons": reasons, **cmp_}


# --------------------------------------------------------------------------- 301
def tree_feature_importance(forest_model: dict[str, Any]) -> NDArray[np.floating]:
    """Mean decrease in Gini impurity (Breiman 2001), normalised to sum 1."""
    trees = forest_model.get("trees")
    if not trees:
        raise ScienceBatch3Error("forest has no trees")
    imp = np.mean([t.importances for t in trees], axis=0)
    s = imp.sum()
    return imp / s if s > 0 else imp


# --------------------------------------------------------------------------- 304
def permutation_feature_importance(predict_proba: Callable[[NDArray], NDArray], X: ArrayLike, y: ArrayLike, *,
                                   n_repeats: int = 5, seed: int = 0) -> dict[str, NDArray]:
    """Permutation importance (Breiman 2001; Fisher, Rudin & Dominici 2019):
    mean increase in held-out log-loss when one feature column is permuted."""
    X = as_matrix(X)
    base_P = np.asarray(predict_proba(X), float)
    y = as_labels(y, base_P.shape[1])
    base = multiclass_log_loss(base_P, y)
    rng = np.random.default_rng(seed)
    deltas = np.zeros((X.shape[1], require_int("n_repeats", n_repeats)))
    for f in range(X.shape[1]):
        for r in range(n_repeats):
            Xp = X.copy()
            Xp[:, f] = Xp[rng.permutation(X.shape[0]), f]
            deltas[f, r] = multiclass_log_loss(predict_proba(Xp), y) - base
    return {"mean": deltas.mean(axis=1), "std": deltas.std(axis=1, ddof=1) if n_repeats > 1 else np.zeros(X.shape[1]),
            "baseline_log_loss": base}


# --------------------------------------------------------------------------- 303
def model_contribution_shapley(base_probs: Sequence[ArrayLike], y: ArrayLike) -> dict[str, Any]:
    """Exact Shapley values of models in an equal-weight linear pool, with
    value v(S) = −log-loss(pool_S) − (−log-loss(uniform)), v(∅)=0.
    Exponential in M; M ≤ 12 enforced."""
    B = _stack_probs(base_probs)
    M, n, K = B.shape
    if M > 12:
        raise ScienceBatch3Error("exact Shapley limited to 12 models")
    y = as_labels(y, K)
    ref = math.log(K)

    def v(S):
        if not S:
            return 0.0
        return ref - multiclass_log_loss(B[list(S)].mean(axis=0), y)

    cache = {}
    phi = np.zeros(M)
    for i in range(M):
        others = [j for j in range(M) if j != i]
        for r in range(M):
            wgt = math.factorial(r) * math.factorial(M - r - 1) / math.factorial(M)
            for S in itertools.combinations(others, r):
                key = frozenset(S)
                if key not in cache:
                    cache[key] = v(S)
                key2 = key | {i}
                if key2 not in cache:
                    cache[key2] = v(tuple(key2))
                phi[i] += wgt * (cache[key2] - cache[key])
    return {"shapley": phi, "grand_value": v(tuple(range(M)))}


# --------------------------------------------------------------------------- 306
def market_predictability(probs: ArrayLike, y: ArrayLike, *, climatology: ArrayLike | None = None) -> dict[str, float]:
    """Log-loss skill score vs climatology, SS = 1 − LL_model / LL_clim, plus the
    normalised Shannon entropy of the climatological outcome distribution."""
    P = as_prob_matrix(probs)
    y = as_labels(y, P.shape[1])
    K = P.shape[1]
    if climatology is None:
        clim = (np.bincount(y, minlength=K) + 0.5) / (y.size + 0.5 * K)
    else:
        clim = as_vector(climatology, "climatology")
        if clim.size != K or abs(clim.sum() - 1) > 1e-9 or np.any(clim < 0):
            raise ScienceBatch3Error("climatology must be a probability vector")
    ll = multiclass_log_loss(P, y)
    llc = multiclass_log_loss(np.tile(clim, (y.size, 1)), y)
    nz = clim[clim > 0]
    H = float(-(nz * np.log(nz)).sum() / math.log(K))
    return {"log_loss": ll, "log_loss_climatology": llc, "skill_score": 1 - ll / llc if llc > 0 else float("nan"),
            "normalised_entropy": H}


# --------------------------------------------------------------------------- 317
def moving_block_bootstrap_mean_ci(x: ArrayLike, *, block: int = 20, n_boot: int = 2000, level: float = 0.95, seed: int = 0):
    """Percentile CI for the mean under serial dependence (Künsch 1989 moving blocks)."""
    x = as_vector(x)
    n = x.size
    block = min(require_int("block", block), n)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=(n_boot, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n_boot, -1)[:, :n]
    means = x[idx].mean(axis=1)
    lo, hi = np.quantile(means, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(lo), float(hi)


def champion_challenger_backtest(probs_champion: ArrayLike, probs_challenger: ArrayLike, y: ArrayLike, *,
                                 block: int = 20, seed: int = 0) -> dict[str, Any]:
    """Paired walk-forward comparison on the same chronologically ordered OOS rows."""
    Pc, Pd = as_prob_matrix(probs_champion), as_prob_matrix(probs_challenger)
    if Pc.shape != Pd.shape:
        raise ScienceBatch3Error("probability matrices must share a shape")
    y = as_labels(y, Pc.shape[1])
    lc, ld = per_row_log_loss(Pc, y), per_row_log_loss(Pd, y)
    dm = diebold_mariano_test(ld, lc)
    lo, hi = moving_block_bootstrap_mean_ci(ld - lc, block=block, seed=seed)
    return {"log_loss_champion": float(lc.mean()), "log_loss_challenger": float(ld.mean()), "dm": dm,
            "mean_diff_ci95": (lo, hi), "n": int(y.size)}


# --------------------------------------------------------------------------- 318
def model_version_comparison(loss_matrix: ArrayLike, versions: Sequence[str]) -> dict[str, Any]:
    """All pairwise DM tests between model versions on identical rows, Holm-adjusted."""
    L = as_matrix(loss_matrix, "loss_matrix")
    versions = list(versions)
    if L.shape[1] != len(versions):
        raise ScienceBatch3Error("versions must match loss_matrix columns")
    pairs = list(itertools.combinations(range(L.shape[1]), 2))
    raw = [diebold_mariano_test(L[:, i], L[:, j]) for i, j in pairs]
    adj = holm_adjust([r["p_value"] for r in raw]) if raw else []
    return {"pairs": [{"a": versions[i], "b": versions[j], "statistic": r["statistic"], "p_value": r["p_value"],
                        "p_holm": float(pa)} for (i, j), r, pa in zip(pairs, raw, adj)],
            "mean_loss": dict(zip(versions, L.mean(axis=0).tolist()))}


# --------------------------------------------------------------------------- 319
def probability_of_backtest_overfitting(perf_matrix: ArrayLike, *, n_splits: int = 8) -> dict[str, Any]:
    """CSCV probability of backtest overfitting (Bailey, Borwein, López de Prado &
    Zhu 2017). ``perf_matrix`` is T×N (rows = time, cols = configurations,
    higher = better). PBO = share of combinatorial splits where the in-sample
    best configuration ranks below the out-of-sample median (logit λ ≤ 0)."""
    Pm = as_matrix(perf_matrix, "perf_matrix")
    T, N = Pm.shape
    S = require_int("n_splits", n_splits, 2)
    if S % 2 or T < S or N < 2:
        raise ScienceBatch3Error("n_splits must be even, <= T, and N >= 2")
    blocks = np.array_split(np.arange(T), S)
    lambdas = []
    for comb in itertools.combinations(range(S), S // 2):
        is_idx = np.concatenate([blocks[i] for i in comb])
        oos_idx = np.concatenate([blocks[i] for i in range(S) if i not in comb])
        n_star = int(np.argmax(Pm[is_idx].mean(axis=0)))
        oos = Pm[oos_idx].mean(axis=0)
        rank = stats.rankdata(oos)[n_star]
        w = rank / (N + 1)
        lambdas.append(math.log(w / (1 - w)))
    lam = np.array(lambdas)
    return {"pbo": float(np.mean(lam <= 0)), "logits": lam, "n_combinations": lam.size}


def overfit_rejection(train_loss: float, oos_loss: float, *, pbo: float | None = None, max_gap: float = 0.05,
                      max_pbo: float = 0.5) -> dict[str, Any]:
    """Reject a model when relative train→OOS loss degradation exceeds ``max_gap``
    or CSCV PBO exceeds ``max_pbo``."""
    if not (math.isfinite(train_loss) and math.isfinite(oos_loss)) or train_loss <= 0:
        raise ScienceBatch3Error("losses must be finite and train_loss > 0")
    gap = (oos_loss - train_loss) / train_loss
    reasons = []
    if gap > max_gap:
        reasons.append(f"relative OOS degradation {gap:.4f} > {max_gap}")
    if pbo is not None and require_probability("pbo", pbo) > max_pbo:
        reasons.append(f"PBO {pbo:.3f} > {max_pbo}")
    return {"reject": bool(reasons), "relative_gap": gap, "reasons": reasons}
