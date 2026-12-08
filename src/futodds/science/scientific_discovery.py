"""Batch 3B scientific-discovery laboratory (SD01-SD10). PRE-MATCH research tooling.

Search, testing and sensitivity routines. Results are hypotheses to be
re-tested out of sample, never certified findings. Not vendor formulas.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
from fractions import Fraction
from typing import Any, Callable, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import integrate, stats

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, require_int, require_positive

_LIBRARY: dict[str, Callable[[NDArray], NDArray]] = {
    "x": lambda x: x, "x^2": lambda x: x**2, "x^3": lambda x: x**3, "sqrt(x)": lambda x: np.sqrt(np.abs(x)),
    "log(1+|x|)": lambda x: np.log1p(np.abs(x)), "exp(x)": lambda x: np.exp(np.clip(x, -50, 50)),
    "sin(x)": np.sin, "1/(1+x^2)": lambda x: 1 / (1 + x**2),
}


# --------------------------------------------------------------------------- SD01
def symbolic_regression_search(x: ArrayLike, y: ArrayLike, *, max_terms: int = 2) -> dict[str, Any]:
    """Exhaustive sparse symbolic regression over a fixed basis library:
    y ≈ b0 + Σ_{k∈S} b_k f_k(x), |S| ≤ max_terms, ranked by BIC (Schwarz 1978)."""
    xv, yv = as_vector(x), as_vector(y)
    if xv.size != yv.size or xv.size < 5:
        raise ScienceBatch3Error("x and y must align with >= 5 points")
    n = yv.size
    names = list(_LIBRARY)
    F = {k: _LIBRARY[k](xv) for k in names}
    results = []
    for m in range(0, require_int("max_terms", max_terms, 0) + 1):
        for S in itertools.combinations(names, m):
            D = np.column_stack([np.ones(n)] + [F[k] for k in S])
            if not np.all(np.isfinite(D)):
                continue
            coef, *_ = np.linalg.lstsq(D, yv, rcond=None)
            rss = float(np.sum((yv - D @ coef) ** 2))
            bic = n * math.log(max(rss / n, 1e-300)) + D.shape[1] * math.log(n)
            results.append({"terms": S, "coef": coef, "rss": rss, "bic": bic})
    results.sort(key=lambda r: r["bic"])
    return {"best": results[0], "ranking": results[:10]}


# --------------------------------------------------------------------------- SD02
_OPS = {"+": np.add, "-": np.subtract, "*": np.multiply, "/": lambda a, b: np.divide(a, np.where(np.abs(b) < 1e-9, 1.0, b))}


def _gp_eval(tree, x):
    if tree == "x":
        return x
    if isinstance(tree, float):
        return np.full_like(x, tree)
    op, a, b = tree
    return _OPS[op](_gp_eval(a, x), _gp_eval(b, x))


def _gp_random(rng, depth):
    if depth == 0 or rng.random() < 0.3:
        return "x" if rng.random() < 0.6 else float(np.round(rng.uniform(-2, 2), 2))
    return (rng.choice(list(_OPS)), _gp_random(rng, depth - 1), _gp_random(rng, depth - 1))


def _gp_nodes(tree, path=()):
    yield path
    if isinstance(tree, tuple):
        yield from _gp_nodes(tree[1], path + (1,))
        yield from _gp_nodes(tree[2], path + (2,))


def _gp_get(tree, path):
    for p in path:
        tree = tree[p]
    return tree


def _gp_set(tree, path, sub):
    if not path:
        return sub
    lst = list(tree)
    lst[path[0]] = _gp_set(tree[path[0]], path[1:], sub)
    return tuple(lst)


def _gp_size(tree):
    return 1 if not isinstance(tree, tuple) else 1 + _gp_size(tree[1]) + _gp_size(tree[2])


def genetic_programming_regression(x: ArrayLike, y: ArrayLike, *, population: int = 200, generations: int = 30,
                                   max_depth: int = 4, parsimony: float = 1e-3, seed: int = 0) -> dict[str, Any]:
    """Tree-based genetic programming (Koza 1992): ramped random init, tournament
    selection (k=3), subtree crossover and mutation, MSE + parsimony·size fitness."""
    xv, yv = as_vector(x), as_vector(y)
    if xv.size != yv.size or xv.size < 3:
        raise ScienceBatch3Error("x and y must align with >= 3 points")
    require_positive("parsimony", parsimony, strict=False)
    rng = np.random.default_rng(seed)
    P = require_int("population", population, 4)

    def fit(t):
        with np.errstate(all="ignore"):
            r = _gp_eval(t, xv)
        mse = float(np.mean((r - yv) ** 2))
        return (mse if np.isfinite(mse) else 1e300) + parsimony * _gp_size(t)

    pop = [_gp_random(rng, max_depth) for _ in range(P)]
    scores = [fit(t) for t in pop]
    for _ in range(require_int("generations", generations)):
        def tour():
            idx = rng.choice(P, 3, replace=False)
            return pop[min(idx, key=lambda i: scores[i])]
        new = [pop[int(np.argmin(scores))]]  # elitism
        while len(new) < P:
            a = tour()
            if rng.random() < 0.8:
                b = tour()
                pa = list(_gp_nodes(a)); pb = list(_gp_nodes(b))
                child = _gp_set(a, pa[rng.integers(len(pa))], _gp_get(b, pb[rng.integers(len(pb))]))
            else:
                pa = list(_gp_nodes(a))
                child = _gp_set(a, pa[rng.integers(len(pa))], _gp_random(rng, 2))
            if _gp_size(child) <= 2 ** (max_depth + 2):
                new.append(child)
        pop = new
        scores = [fit(t) for t in pop]
    i = int(np.argmin(scores))
    return {"best_tree": pop[i], "fitness": scores[i], "predict": lambda z: _gp_eval(pop[i], as_vector(z))}


# --------------------------------------------------------------------------- SD03
def benjamini_hochberg(p_values: ArrayLike, *, q: float = 0.05) -> dict[str, NDArray]:
    """Benjamini–Hochberg (1995) step-up FDR control: adjusted p-values and rejections at level q."""
    raw_p = np.asarray(p_values)
    if (np.iscomplexobj(raw_p) or np.iscomplexobj(q)
            or (raw_p.dtype.kind == "O" and any(np.iscomplexobj(x) for x in raw_p.flat))):
        raise ScienceBatch3Error("p-values and q must be real")
    p = as_vector(raw_p)
    if np.any((p < 0) | (p > 1)):
        raise ScienceBatch3Error("p-values must be in [0,1]")
    if not (0 < q <= 1):
        raise ScienceBatch3Error("q must lie in (0, 1]")
    m = p.size
    order = np.argsort(p)
    adj, reject = np.empty(m), np.empty(m, dtype=bool)
    running = Fraction(1)
    level = Fraction(float(q))
    for k in range(m, 0, -1):
        index = order[k - 1]
        running = min(running, Fraction(float(p[index])) * m / k)
        adj[index] = float(running)
        reject[index] = running <= level
    return {"p_adjusted": adj, "reject": reject}


# --------------------------------------------------------------------------- SD04
def run_experiment_grid(fn: Callable[..., dict], grid: dict[str, Sequence[Any]], *, seed: int = 0) -> list[dict[str, Any]]:
    """Reproducible experiment runner: Cartesian grid, per-config seed derived
    from SHA-256 of the canonical JSON config, results recorded with the hash."""
    if not grid or any(len(v) == 0 for v in grid.values()):
        raise ScienceBatch3Error("grid must be non-empty with non-empty value lists")
    keys = sorted(grid)
    out = []
    for vals in itertools.product(*(grid[k] for k in keys)):
        cfg = dict(zip(keys, vals))
        h = hashlib.sha256(json.dumps({"cfg": cfg, "seed": seed}, sort_keys=True, default=str).encode()).hexdigest()
        res = fn(**cfg, seed=int(h[:8], 16))
        out.append({"config": cfg, "config_sha256": h, "result": res})
    return out


# --------------------------------------------------------------------------- SD05
def local_elasticities(f: Callable[[NDArray], float], x0: ArrayLike, *, rel_step: float = 1e-5) -> dict[str, NDArray]:
    """One-at-a-time local sensitivity: gradients by central differences and
    elasticities ε_i = (∂f/∂x_i)·x_i/f(x)."""
    x = as_vector(x0)
    require_positive("rel_step", rel_step)
    f0 = float(f(x))
    if not math.isfinite(f0):
        raise ScienceBatch3Error("f(x0) must be finite")
    g = np.zeros(x.size)
    for i in range(x.size):
        h = rel_step * max(abs(x[i]), 1.0)
        e = np.zeros(x.size); e[i] = h
        g[i] = (f(x + e) - f(x - e)) / (2 * h)
    return {"gradient": g, "elasticity": g * x / f0 if f0 != 0 else np.full(x.size, np.nan), "f": f0}


# --------------------------------------------------------------------------- SD06
def sobol_indices(f: Callable[[NDArray], NDArray], bounds: ArrayLike, *, n: int = 20000, seed: int = 0) -> dict[str, NDArray]:
    """Saltelli/Jansen Monte Carlo estimators of first-order S_i and total S_Ti
    Sobol indices for independent uniform inputs (Saltelli et al. 2010):
    S_i = mean(f_B (f_{A_B^i} − f_A))/V, S_Ti = mean((f_A − f_{A_B^i})²)/(2V)."""
    B_ = as_matrix(bounds, "bounds")
    if B_.shape[1] != 2 or np.any(B_[:, 1] <= B_[:, 0]):
        raise ScienceBatch3Error("bounds must be rows [low, high] with low < high")
    d = B_.shape[0]
    rng = np.random.default_rng(seed)
    N = require_int("n", n, 10)
    A = B_[:, 0] + (B_[:, 1] - B_[:, 0]) * rng.random((N, d))
    B = B_[:, 0] + (B_[:, 1] - B_[:, 0]) * rng.random((N, d))
    fA, fB = np.asarray(f(A), float), np.asarray(f(B), float)
    f0 = float(np.mean(np.r_[fA, fB]))  # centring leaves the estimators' expectation unchanged, lowers variance
    fA, fB = fA - f0, fB - f0
    V = np.var(np.r_[fA, fB])
    if not V > 0:
        raise ScienceBatch3Error("model output has zero variance")
    S, ST = np.zeros(d), np.zeros(d)
    for i in range(d):
        ABi = A.copy(); ABi[:, i] = B[:, i]
        fAB = np.asarray(f(ABi), float) - f0
        S[i] = np.mean(fB * (fAB - fA)) / V
        ST[i] = 0.5 * np.mean((fA - fAB) ** 2) / V
    return {"first_order": S, "total": ST, "variance": float(V)}


# --------------------------------------------------------------------------- SD07
def expected_improvement(mu: ArrayLike, sigma: ArrayLike, best: float, *, xi: float = 0.0) -> NDArray[np.floating]:
    """EI for minimisation (Jones, Schonlau & Welch 1998):
    EI = (f* − μ − ξ)Φ(z) + σφ(z), z = (f* − μ − ξ)/σ; EI = max(f*−μ−ξ, 0) if σ = 0."""
    m, s = as_vector(mu), as_vector(sigma)
    if m.size != s.size or np.any(s < 0):
        raise ScienceBatch3Error("mu and sigma must align; sigma >= 0")
    imp = best - m - xi
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(s > 0, imp / np.where(s > 0, s, 1), 0.0)
    return np.where(s > 0, imp * stats.norm.cdf(z) + s * stats.norm.pdf(z), np.maximum(imp, 0.0))


def bayesian_optimization_1d(f: Callable[[float], float], lo: float, hi: float, *, n_init: int = 4, n_iter: int = 12,
                             length_scale: float | None = None, noise: float = 1e-6, seed: int = 0) -> dict[str, Any]:
    """GP-EI Bayesian optimisation on an interval (candidate grid of 512 points)."""
    from futodds.science.player_models import gaussian_process_team_strength
    rng = np.random.default_rng(seed)
    X = list(rng.uniform(lo, hi, require_int("n_init", n_init)))
    Y = [float(f(x)) for x in X]
    grid = np.linspace(lo, hi, 512)
    ls = length_scale or (hi - lo) / 5
    for _ in range(require_int("n_iter", n_iter, 0)):
        yv = np.array(Y)
        sd = yv.std() or 1.0
        post = gaussian_process_team_strength(np.array(X), (yv - yv.mean()) / sd, grid, variance=1.0, length_scale=ls, noise=max(noise, 1e-6))
        ei = expected_improvement(post["mean"], post["std"], float(((yv - yv.mean()) / sd).min()))
        x = float(grid[int(np.argmax(ei))])
        X.append(x); Y.append(float(f(x)))
    i = int(np.argmin(Y))
    return {"x_best": X[i], "y_best": Y[i], "X": np.array(X), "Y": np.array(Y)}


# --------------------------------------------------------------------------- SD08
def poisson_glm_identifiability(X: ArrayLike, beta: ArrayLike) -> dict[str, Any]:
    """Fisher information of a log-link Poisson GLM, I(β) = Xᵀ diag(μ) X with
    μ = exp(Xβ); rank, condition number and asymptotic SEs (identifiable ⇔ full rank)."""
    D = as_matrix(X, "X")
    b = as_vector(beta, "beta")
    if D.shape[1] != b.size:
        raise ScienceBatch3Error("X columns must match beta")
    mu = np.exp(D @ b)
    I = (D * mu[:, None]).T @ D
    ev = np.linalg.eigvalsh(I)
    rank = int(np.sum(ev > ev.max() * 1e-10))
    full = rank == b.size
    return {"fisher_information": I, "rank": rank, "identifiable": full,
            "condition_number": float(ev.max() / ev.min()) if full else float("inf"),
            "se": np.sqrt(np.diag(np.linalg.inv(I))) if full else np.full(b.size, np.nan)}


# --------------------------------------------------------------------------- SD09
def robustness_lab(predict_proba: Callable[[NDArray], NDArray], X: ArrayLike, y: ArrayLike, *, noise_levels: Sequence[float] = (0.0, 0.1, 0.25, 0.5),
                   n_repeats: int = 3, seed: int = 0) -> dict[str, Any]:
    """Held-out log-loss under Gaussian feature noise scaled by each column's SD
    (stress test of input perturbations)."""
    from futodds.science.b3_common import multiclass_log_loss
    D = as_matrix(X)
    yy = np.asarray(y, int)
    sd = D.std(axis=0)
    rng = np.random.default_rng(seed)
    table = {}
    for s in noise_levels:
        if s < 0:
            raise ScienceBatch3Error("noise levels must be >= 0")
        ll = [multiclass_log_loss(predict_proba(D + rng.normal(size=D.shape) * sd * s), yy) for _ in range(require_int("n_repeats", n_repeats))]
        table[float(s)] = float(np.mean(ll))
    base = table.get(0.0, next(iter(table.values())))
    return {"log_loss": table, "degradation": {k: v - base for k, v in table.items()}}


# --------------------------------------------------------------------------- SD10
def score_distribution_gof(observed_counts: ArrayLike, expected_probs: ArrayLike, *, min_expected: float = 5.0, n_fitted_params: int = 0) -> dict[str, float]:
    """Pearson χ² goodness-of-fit of observed score-cell counts vs model
    probabilities (Pearson 1900), pooling cells with expected < min_expected
    into one tail cell; df = cells − 1 − fitted parameters."""
    o = as_vector(observed_counts)
    p = as_vector(expected_probs)
    if o.size != p.size or np.any(o < 0) or np.any(p < 0) or p.sum() <= 0:
        raise ScienceBatch3Error("observed/expected must align and be non-negative")
    if abs(p.sum() - 1) > 1e-6:
        raise ScienceBatch3Error("expected_probs must sum to 1 (add the tail mass as a cell)")
    p = p / p.sum()
    e = o.sum() * p
    order = np.argsort(-e)
    o, e = o[order], e[order]
    keep = e >= min_expected
    if keep.sum() < 2:
        raise ScienceBatch3Error("too few cells with sufficient expected counts")
    oo = np.r_[o[keep], o[~keep].sum()] if (~keep).any() else o[keep]
    ee = np.r_[e[keep], e[~keep].sum()] if (~keep).any() else e[keep]
    if ee[-1] == 0:
        oo, ee = oo[:-1], ee[:-1]
    chi2 = float(np.sum((oo - ee) ** 2 / ee))
    df = int(oo.size - 1 - n_fitted_params)
    if df < 1:
        raise ScienceBatch3Error("non-positive degrees of freedom")
    return {"chi2": chi2, "df": df, "p_value": float(stats.chi2.sf(chi2, df)), "cells": int(oo.size)}
