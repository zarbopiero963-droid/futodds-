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


# --------------------------------------------------------------------------- SD01 / SD02 input boundary
def _sd_regression_vector(value, name):
    raw = np.asarray(value)
    if raw.ndim != 1 or np.iscomplexobj(raw) or (
        raw.dtype.kind == "O" and any(np.iscomplexobj(item) for item in raw.flat)
    ):
        raise ScienceBatch3Error(f"{name} must be a one-dimensional real vector")
    return as_vector(raw, name)


def _sd_int_parameter(name, value, low, high):
    raw = np.asarray(value)
    if raw.ndim != 0 or raw.dtype.kind not in "iuf":
        raise ScienceBatch3Error(f"{name} must be a bounded integer")
    scalar = raw.item()
    if not math.isfinite(scalar) or not low <= scalar <= high or int(scalar) != scalar:
        raise ScienceBatch3Error(f"{name} must be a bounded integer")
    return int(scalar)


# --------------------------------------------------------------------------- SD01
def symbolic_regression_search(x: ArrayLike, y: ArrayLike, *, max_terms: int = 2) -> dict[str, Any]:
    """Exhaustively rank a fixed finite basis library by in-sample, floored BIC.

    Each candidate has an intercept; only numerically full-rank, finite,
    nonsaturated designs are ranked. No out-of-sample or causal claim.
    """
    xv, yv = _sd_regression_vector(x, "x"), _sd_regression_vector(y, "y")
    if xv.size != yv.size or not 5 <= xv.size <= 10_000:
        raise ScienceBatch3Error("x and y must align with 5–10000 points")
    n = yv.size
    names = list(_LIBRARY)
    terms = _sd_int_parameter("max_terms", max_terms, 0, len(names))
    with np.errstate(over="ignore", invalid="ignore", under="ignore", divide="ignore"):
        F = {k: _LIBRARY[k](xv) for k in names}
        results = []
        for m in range(0, min(terms, n - 2) + 1):
            for S in itertools.combinations(names, m):
                D = np.column_stack([np.ones(n)] + [F[k] for k in S])
                if not np.all(np.isfinite(D)):
                    continue
                try:
                    coef, _, rank, _ = np.linalg.lstsq(D, yv, rcond=None)
                except np.linalg.LinAlgError:
                    continue
                if rank != D.shape[1] or not np.all(np.isfinite(coef)):
                    continue
                rss = float(np.sum((yv - D @ coef) ** 2))
                if not math.isfinite(rss):
                    continue
                bic = n * math.log(max(rss / n, 1e-300)) + D.shape[1] * math.log(n)
                results.append({"terms": S, "coef": coef, "rss": rss, "bic": bic})
    if not results:
        raise ScienceBatch3Error("no numerically admissible fixed-basis candidate")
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
    left, right = _gp_eval(a, x), _gp_eval(b, x)
    if not np.all(np.isfinite(left)) or not np.all(np.isfinite(right)):
        return np.full_like(x, np.nan)
    return _OPS[op](left, right)


def _gp_random(rng, depth):
    if depth == 0 or rng.random() < 0.3:
        return "x" if rng.random() < 0.6 else float(np.round(rng.uniform(-2, 2), 2))
    return (str(rng.choice(list(_OPS))), _gp_random(rng, depth - 1), _gp_random(rng, depth - 1))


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
    lst[path[0]] = _gp_set(lst[path[0]], path[1:], sub)
    return tuple(lst)


def _gp_size(tree):
    return 1 if not isinstance(tree, tuple) else 1 + _gp_size(tree[1]) + _gp_size(tree[2])


def _gp_depth(tree):
    return 0 if not isinstance(tree, tuple) else 1 + max(_gp_depth(tree[1]), _gp_depth(tree[2]))


def genetic_programming_regression(x: ArrayLike, y: ArrayLike, *, population: int = 200, generations: int = 30,
                                   max_depth: int = 4, parsimony: float = 1e-3, seed: int = 0) -> dict[str, Any]:
    """Bounded tournament genetic regression (Koza 1992), not an optimum claim.

    Protected division returns the numerator when |denominator| < 1e-9.
    Fitness is in-sample MSE plus nonnegative node-count penalty.
    """
    xv, yv = _sd_regression_vector(x, "x"), _sd_regression_vector(y, "y")
    if xv.size != yv.size or not 3 <= xv.size <= 10_000:
        raise ScienceBatch3Error("x and y must align with 3–10000 points")
    raw_penalty = np.asarray(parsimony)
    if raw_penalty.ndim != 0 or raw_penalty.dtype.kind not in "iuf":
        raise ScienceBatch3Error("parsimony must be a finite nonnegative real number")
    penalty = require_positive("parsimony", float(raw_penalty), strict=False)
    depth = _sd_int_parameter("max_depth", max_depth, 0, 7)
    P = _sd_int_parameter("population", population, 4, 512)
    G = _sd_int_parameter("generations", generations, 0, 120)
    rng = np.random.default_rng(_sd_int_parameter("seed", seed, 0, (1 << 64) - 1))
    if (G + 1) * P * xv.size * ((1 << (depth + 1)) - 1) > 40_000_000:
        raise ScienceBatch3Error("genetic-programming workload exceeds offline bound")

    def fit(t):
        with np.errstate(over="ignore", invalid="ignore", under="ignore", divide="ignore"):
            r = _gp_eval(t, xv)
            residual = r - yv
            if not np.all(np.isfinite(residual)):
                return math.inf
            scale = float(np.max(np.abs(residual)))
            mse = 0.0
            if scale:
                # The mean of finite squares can be representable even
                # when their sum (or the largest square) overflows.
                unit = residual / scale
                unit_mean_square = float(np.mean(unit * unit))
                mse = scale * (scale * unit_mean_square)
        value = mse + penalty * _gp_size(t)
        return value if math.isfinite(value) else math.inf

    pop = [_gp_random(rng, depth) for _ in range(P)]
    scores = [fit(t) for t in pop]
    if not any(map(math.isfinite, scores)):
        raise ScienceBatch3Error("no finite initial genetic-programming candidate")
    for _ in range(G):
        def tour():
            idx = rng.choice(P, 3, replace=False)
            return pop[min(idx, key=lambda i: scores[i])]
        elite = pop[int(np.argmin(scores))]
        new = [elite]
        # Bound failed crossover/mutation attempts; retain elite for any
        # unfilled slots. Depth is checked after every structural operation.
        for _attempt in range(4 * P):
            if len(new) >= P:
                break
            a = tour()
            if rng.random() < 0.8:
                b = tour()
                pa = list(_gp_nodes(a)); pb = list(_gp_nodes(b))
                child = _gp_set(a, pa[rng.integers(len(pa))], _gp_get(b, pb[rng.integers(len(pb))]))
            else:
                pa = list(_gp_nodes(a))
                child = _gp_set(a, pa[rng.integers(len(pa))], _gp_random(rng, min(depth, 2)))
            if _gp_depth(child) <= depth:
                new.append(child)
        new.extend([elite] * (P - len(new)))
        pop = new
        scores = [fit(t) for t in pop]
    i = int(np.argmin(scores))
    chosen, chosen_score = pop[i], scores[i]

    def predict(z):
        target = _sd_regression_vector(z, "prediction x")
        if target.size > 10_000:
            raise ScienceBatch3Error("prediction workload exceeds offline bound")
        with np.errstate(over="ignore", invalid="ignore", under="ignore", divide="ignore"):
            y_pred = _gp_eval(chosen, target)
        if not np.all(np.isfinite(y_pred)):
            raise ScienceBatch3Error("genetic-programming prediction not representable")
        return y_pred

    return {"best_tree": chosen, "fitness": chosen_score, "predict": predict}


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
_GRID_LIMIT = 4096
_GRID_BYTES = 16384
_GRID_DEPTH = 32


def _sd_json_string(value):
    return (type(value) is str and len(value) <= _GRID_BYTES
            and not any(0xD800 <= ord(c) <= 0xDFFF for c in value))


def _sd_json_minimum_bytes(value, budget, depth=0):
    """Debit a shared budget by a lower bound for each encoded occurrence.

    Counting visits (not identities) is intentional: JSON expands shared
    list/dict nodes. This must precede json.dumps so an input DAG cannot
    amplify into oversized bytes before the exact encoded byte check.
    """
    if depth > _GRID_DEPTH:
        raise ScienceBatch3Error("JSON fixture exceeds depth limit")

    def debit(n):
        nonlocal budget
        budget -= n
        if budget < 0:
            raise ScienceBatch3Error("configuration exceeds JSON byte limit before encoding")

    kind = type(value)
    if value is None:
        debit(4)
    elif kind is bool:
        debit(4 if value else 5)
    elif kind is int and value.bit_length() <= 4096:
        debit(len(str(value)))
    elif kind is float and math.isfinite(value):
        debit(len(repr(value)))
    elif _sd_json_string(value):
        # Escapes can only increase the encoded size beyond this bound.
        debit(len(value) + 2)
    elif kind is list and len(value) <= _GRID_LIMIT:
        debit(2 + max(0, len(value) - 1))
        for item in value:
            budget = _sd_json_minimum_bytes(item, budget, depth + 1)
    elif kind is dict and len(value) <= _GRID_LIMIT:
        debit(2 + max(0, len(value) - 1))
        for key, item in value.items():
            if not _sd_json_string(key):
                raise ScienceBatch3Error("experiment values must be finite unambiguous JSON")
            debit(len(key) + 3)
            budget = _sd_json_minimum_bytes(item, budget, depth + 1)
    else:
        raise ScienceBatch3Error("experiment values must be finite unambiguous JSON")
    return budget


def run_experiment_grid(fn: Callable[..., dict], grid: dict[str, Sequence[Any]], *, seed: int = 0) -> list[dict[str, Any]]:
    """Bounded Cartesian JSON grid with SHA-256-derived, collision-checked seeds.

    The hash binds canonical configuration and root seed only, not the
    callable, its inputs outside this configuration, or its code/data/results.
    """
    if type(grid) is not dict or not grid or len(grid) > 32:
        raise ScienceBatch3Error("grid must be a non-empty bounded dictionary")
    if not all(_sd_json_string(k) and k != "seed" for k in grid):
        raise ScienceBatch3Error("grid keys must be unambiguous strings; seed is reserved")
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ScienceBatch3Error("root seed must be an unsigned 64-bit integer")
    keys = sorted(grid)
    size, axes = 1, []
    for key in keys:
        values = grid[key]
        if not isinstance(values, (tuple, list, range, np.ndarray)):
            raise ScienceBatch3Error("grid axes must be bounded sequences of JSON values")
        if isinstance(values, np.ndarray) and values.ndim != 1:
            raise ScienceBatch3Error("array grid axes must be one-dimensional")
        if not 1 <= len(values) <= _GRID_LIMIT // size:
            raise ScienceBatch3Error("grid must have 1–4096 configurations")
        size *= len(values)
        axes.append(tuple(values.tolist() if isinstance(values, np.ndarray) else values))
    pending, hashes, seeds = [], set(), set()
    for vals in itertools.product(*axes):
        cfg = dict(zip(keys, vals, strict=True))
        _sd_json_minimum_bytes(cfg, _GRID_BYTES)
        # Keep the existing sort order, ASCII escaping and separators.
        raw = json.dumps({"cfg": cfg, "seed": seed}, sort_keys=True, allow_nan=False).encode("ascii")
        if len(raw) > _GRID_BYTES:
            raise ScienceBatch3Error("configuration exceeds JSON byte limit")
        h = hashlib.sha256(raw).hexdigest()
        child_seed = int(h[:8], 16)
        if h in hashes or child_seed in seeds:
            raise ScienceBatch3Error("duplicate configuration or derived-seed collision")
        hashes.add(h)
        seeds.add(child_seed)
        pending.append((raw, h, child_seed))
    # Preflight the entire grid before invoking any callback. Decode a fresh
    # copy for each invocation so mutation cannot alter the recorded config.
    return [{"config": json.loads(raw)["cfg"], "config_sha256": h,
             "result": fn(**json.loads(raw)["cfg"], seed=child_seed)}
            for raw, h, child_seed in pending]


# --------------------------------------------------------------------------- SD05
def _sd_real_scalar(value, name):
    raw = np.asarray(value)
    if raw.ndim != 0 or (raw.dtype.kind not in "iuf" and type(value) is not Fraction):
        raise ScienceBatch3Error(f"{name} must be a finite real scalar")
    try:
        out = float(raw)
    except OverflowError as exc:
        raise ScienceBatch3Error(f"{name} must be a finite real scalar") from exc
    if not math.isfinite(out):
        raise ScienceBatch3Error(f"{name} must be a finite real scalar")
    return out


def _sd_finite_fraction(value, name):
    try:
        out = float(value)
    except OverflowError as exc:
        raise ScienceBatch3Error(f"{name} not representable") from exc
    if not math.isfinite(out):
        raise ScienceBatch3Error(f"{name} not representable")
    return out


def local_elasticities(f: Callable[[NDArray], float], x0: ArrayLike, *, rel_step: float = 1e-5) -> dict[str, Any]:
    """Local finite-difference gradient and dimensionless elasticity.

    Evaluate three representable points per axis. Use the actual unequal
    spacings if rounding is asymmetric. Zero baseline means undefined
    elasticity (NaN); nonfinite callbacks or coordinates fail closed.
    """
    raw = np.asarray(x0)
    if (np.iscomplexobj(raw) or
            (raw.dtype.kind == "O" and any(np.iscomplexobj(v) for v in raw.flat))):
        raise ScienceBatch3Error("x0 must be real")
    x = as_vector(raw, "x0")
    rel_step = require_positive("rel_step", _sd_real_scalar(rel_step, "rel_step"))
    f0 = _sd_real_scalar(f(x.copy()), "f(x0)")
    baseline = Fraction(f0)
    gradient = np.empty(x.size)
    elasticity = np.full(x.size, np.nan)
    for i, x_i in enumerate(x):
        center = float(x_i)
        h = rel_step * max(abs(center), 1.0)
        lower, upper = center - h, center + h
        if lower == center:
            lower = math.nextafter(center, -math.inf)
        if upper == center:
            upper = math.nextafter(center, math.inf)
        if not math.isfinite(lower) or not math.isfinite(upper):
            raise ScienceBatch3Error("finite perturbations not representable")
        xm, xp = x.copy(), x.copy()
        xm[i], xp[i] = lower, upper
        fm = Fraction(_sd_real_scalar(f(xm), "f(lower perturbation)"))
        fp = Fraction(_sd_real_scalar(f(xp), "f(upper perturbation)"))
        c = Fraction(center)
        l, r = c - Fraction(lower), Fraction(upper) - c
        # Derivative at the middle node of the quadratic interpolant.
        exact = (r * (baseline - fm) / l + l * (fp - baseline) / r) / (l + r)
        gradient[i] = _sd_finite_fraction(exact, "gradient")
        if baseline:
            elasticity[i] = _sd_finite_fraction(exact * c / baseline, "elasticity")
    return {"gradient": gradient, "elasticity": elasticity, "f": f0}


# --------------------------------------------------------------------------- SD06
def sobol_indices(f: Callable[[NDArray], NDArray], bounds: ArrayLike, *, n: int = 20000, seed: int = 0) -> dict[str, NDArray]:
    """Saltelli/Jansen pick-freeze estimators for independent uniforms.

    Finite Monte Carlo estimates can lie outside [0, 1]; they are not clipped.
    """
    raw_bounds = np.asarray(bounds)
    if raw_bounds.dtype.kind not in "iuf":
        raise ScienceBatch3Error("Sobol bounds must be real")
    B_ = as_matrix(raw_bounds, "bounds")
    if B_.shape[1] != 2 or np.any(B_[:, 1] <= B_[:, 0]):
        raise ScienceBatch3Error("bounds must be rows [low, high] with low < high")
    d = B_.shape[0]
    if any(np.ndim(v) != 0 or np.iscomplexobj(v) for v in (n, seed)):
        raise ScienceBatch3Error("Sobol n and seed must be real scalars")
    N = require_int("n", n, 10)
    rng = np.random.default_rng(seed)
    with np.errstate(over="ignore", invalid="ignore"):
        widths = B_[:, 1] - B_[:, 0]
        if not np.all(np.isfinite(widths)):
            raise ScienceBatch3Error("Sobol bound width is not representable")
        A = B_[:, 0] + widths * rng.random((N, d))
        B = B_[:, 0] + widths * rng.random((N, d))
    if not (np.all(np.isfinite(A)) and np.all(np.isfinite(B))):
        raise ScienceBatch3Error("Sobol samples must be finite")

    def evaluate(samples):
        values = np.asarray(f(samples.copy()))
        if values.shape != (N,) or values.dtype.kind not in "iuf":
            raise ScienceBatch3Error("Sobol callback must return shape (n,) with finite real values")
        with np.errstate(over="ignore", invalid="ignore"):
            values = values.astype(float)
        if not np.all(np.isfinite(values)):
            raise ScienceBatch3Error("Sobol callback must return shape (n,) with finite values")
        return values.copy()

    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        fA, fB = evaluate(A), evaluate(B)
        output_scale = float(max(np.max(np.abs(fA)), np.max(np.abs(fB))))
        if output_scale <= 0.0:
            raise ScienceBatch3Error("Sobol output variance must be finite and positive")
        # Work in common units for all ratios. Squaring unscaled values can
        # quantize the numerator and denominator independently at subnormal
        # scales, or overflow at large scales.
        fA, fB = fA / output_scale, fB / output_scale
        f0 = float(np.mean(np.r_[fA, fB]))
        fA, fB = fA - f0, fB - f0
        V = float(np.var(np.r_[fA, fB]))
        if not math.isfinite(V) or V <= 0.0:
            raise ScienceBatch3Error("Sobol output variance must be finite and positive")
        mantissa, power = math.frexp(output_scale)
        try:
            variance = math.ldexp(V * mantissa * mantissa, 2 * power)
        except OverflowError as exc:
            raise ScienceBatch3Error("Sobol output variance not representable") from exc
        if not math.isfinite(variance) or variance <= 0.0:
            raise ScienceBatch3Error("Sobol output variance not representable")
        S, ST = np.zeros(d), np.zeros(d)
        for i in range(d):
            ABi = A.copy()
            ABi[:, i] = B[:, i]
            delta = evaluate(ABi) / output_scale - f0 - fA
            S[i] = np.mean(fB * delta) / V
            ST[i] = 0.5 * np.mean(delta ** 2) / V
    if not (np.all(np.isfinite(S)) and np.all(np.isfinite(ST))):
        raise ScienceBatch3Error("Sobol index estimate is not representable")
    return {"first_order": S, "total": ST, "variance": variance}


# --------------------------------------------------------------------------- SD07
def expected_improvement(mu: ArrayLike, sigma: ArrayLike, best: float, *, xi: float = 0.0) -> NDArray[np.floating]:
    """Minimisation EI under a Normal predictive marginal; not an optimizer audit."""
    from scipy.special import erfcx

    m, s = as_vector(mu), as_vector(sigma)
    if m.size != s.size or np.any(s < 0):
        raise ScienceBatch3Error("mu and sigma must align; sigma >= 0")
    try:
        if np.ndim(best) or np.ndim(xi):
            raise ValueError
        incumbent, offset = float(best), float(xi)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ScienceBatch3Error("best and xi must be finite scalars") from exc
    if not (math.isfinite(incumbent) and math.isfinite(offset)):
        raise ScienceBatch3Error("best and xi must be finite scalars")
    # Binary64 inputs are exact rationals. Preserve the affine cancellation
    # before rounding the deterministic hinge or the standardized argument.
    fixed = Fraction.from_float(incumbent) - Fraction.from_float(offset)
    exact = [fixed - Fraction.from_float(float(value)) for value in m]
    try:
        imp = np.asarray([float(value) for value in exact])
    except OverflowError as exc:
        raise ScienceBatch3Error("improvement margin not representable") from exc
    out = np.maximum(imp, 0.0)  # sigma == 0: exact deterministic hinge
    stochastic = s > 0

    def standardize(margin, stdev):
        try:
            return float(margin / Fraction.from_float(float(stdev)))
        except OverflowError:
            return float("-inf") if margin < 0 else float("inf")

    with np.errstate(over="ignore", under="ignore"):
        z = np.asarray([standardize(value, spread) for value, spread in zip(exact, s)
                        if spread > 0], dtype=float)
        scale = s[stochastic]
        margin = imp[stochastic]
        normal = z >= 0
        values = np.zeros_like(z)
        values[normal] = margin[normal] * stats.norm.cdf(z[normal]) + scale[normal] * stats.norm.pdf(z[normal])
        # For t = -z > 0, phi(t) - t*Phi(-t) = phi(t) * (1 - t*sqrt(pi/2)*erfcx(t/sqrt(2))).
        # Combine sigma and phi on the log scale so a tiny phi can still leave
        # a representable product. For t >= 60 even the maximum binary64 sigma
        # cannot produce a representable nonzero result.
        tail = (z < 0) & (z > -60)
        t = -z[tail]
        gap = 1.0 - t * math.sqrt(math.pi / 2.0) * erfcx(t / math.sqrt(2.0))
        values[tail] = np.exp(np.log(scale[tail]) - t*t/2.0 - math.log(2.0*math.pi)/2.0 + np.log(gap))
    out[stochastic] = values
    if not np.all(np.isfinite(out)):
        raise ScienceBatch3Error("expected improvement not representable")
    return out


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
    """Local Poisson log-link Fisher diagnostic; full *numerical* rank only.

    The square-root weight and weighted Gram must be representable. The
    unweighted marginal mean need not itself be representable in binary64.
    """
    D = as_matrix(X, "X")
    b = as_vector(beta, "beta")
    if D.shape[1] != b.size:
        raise ScienceBatch3Error("X columns must match beta")
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        eta = D @ b
        weight = np.exp(eta / 2.0)
    if not np.all(np.isfinite(eta)) or not np.all(np.isfinite(weight)) or np.any(weight <= 0):
        raise ScienceBatch3Error("Poisson linear predictor/Fisher square-root weight not representable")
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        A = D * weight[:, None]
        I = A.T @ A
    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(I)):
        raise ScienceBatch3Error("Poisson Fisher information not representable")
    scale = float(np.max(np.abs(I)))
    if scale == 0.0:
        if np.any(D != 0.0):
            raise ScienceBatch3Error("Poisson Fisher information underflow")
        return {"fisher_information": I, "rank": 0, "identifiable": False,
                "condition_number": float("inf"), "se": np.full(b.size, np.nan)}
    scaled = I / scale
    try:
        ev = np.linalg.eigvalsh(scaled)
        rank = int(np.sum(ev > ev[-1] * 1e-10))
        full = rank == b.size
        se = np.sqrt(np.diag(np.linalg.inv(scaled))) / math.sqrt(scale) if full else np.full(b.size, np.nan)
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch3Error("Poisson Fisher decomposition failed") from exc
    if not np.all(np.isfinite(ev)) or (full and not np.all(np.isfinite(se))):
        raise ScienceBatch3Error("Poisson Fisher diagnostics not representable")
    return {"fisher_information": I, "rank": rank, "identifiable": full,
            "condition_number": float(ev[-1] / ev[0]) if full else float("inf"), "se": se}


# --------------------------------------------------------------------------- SD09
def robustness_lab(predict_proba: Callable[[NDArray], NDArray], X: ArrayLike, y: ArrayLike, *, noise_levels: Sequence[float] = (0.0, 0.1, 0.25, 0.5),
                   n_repeats: int = 3, seed: int = 0) -> dict[str, Any]:
    """Fixed-cohort Gaussian perturbation stress with unconditional clean reference."""
    raw_X = np.asarray(X)
    if raw_X.dtype.kind not in "iuf":
        raise ScienceBatch3Error("robustness features must be real")
    D = as_matrix(raw_X)
    labels = np.asarray(y)
    if (labels.shape != (D.shape[0],) or labels.dtype.kind not in "iuf"
        or not np.all(np.isfinite(labels)) or np.any(labels < 0) or np.any(labels != np.floor(labels))):
        raise ScienceBatch3Error("robustness labels must be aligned nonnegative integers")
    if any(np.ndim(v) != 0 or np.iscomplexobj(v) for v in (n_repeats, seed)):
        raise ScienceBatch3Error("robustness n_repeats and seed must be real scalars")
    repeats = require_int("n_repeats", n_repeats)
    try:
        raw_levels = tuple(np.asarray(s) for s in noise_levels)
        if any(s.ndim != 0 or s.dtype.kind not in "iuf" for s in raw_levels):
            raise ValueError("non-real noise level")
        levels = tuple(require_positive("noise level", s, strict=False) for s in raw_levels)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ScienceBatch3Error("noise levels must be finite and nonnegative") from exc
    if not levels or len(set(levels)) != len(levels):
        raise ScienceBatch3Error("noise levels must be nonempty and unique")
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        magnitudes = np.max(np.abs(D), axis=0)
        divisor = np.where(magnitudes > 0.0, magnitudes, 1.0)
        scale = (D / divisor).std(axis=0) * divisor
    if not np.all(np.isfinite(scale)):
        raise ScienceBatch3Error("feature perturbation scale is not representable")

    def evaluate(values, expected_k=None):
        P = np.asarray(predict_proba(values.copy()))
        if P.dtype.kind not in "iuf":
            raise ScienceBatch3Error("invalid robustness probability matrix")
        with np.errstate(over="ignore", invalid="ignore"):
            P = P.astype(float)
        if (P.ndim != 2 or P.shape[0] != D.shape[0] or P.shape[1] < 2
            or (expected_k is not None and P.shape[1] != expected_k)
            or not np.all(np.isfinite(P)) or np.any((P < 0) | (P > 1))
            or not np.all(np.abs(P.sum(axis=1)-1.0) <= 1e-6)):
            raise ScienceBatch3Error("invalid robustness probability matrix")
        if np.any(labels >= P.shape[1]):
            raise ScienceBatch3Error("label outside robustness probability columns")
        assigned = P[np.arange(D.shape[0]), labels.astype(int)]
        return float(-np.mean(np.log(np.clip(assigned, 1e-15, 1.0)))), P.shape[1]

    base, K = evaluate(D)
    rng = np.random.default_rng(seed)
    table = {}
    for level in levels:
        ll = []
        for _ in range(repeats):
            noise = rng.normal(size=D.shape)
            if level == 0.0:
                # Preserve the seeded perturbation sequence of the existing
                # API, but the explicit baseline is always the unperturbed X.
                continue
            with np.errstate(over="ignore", invalid="ignore", under="ignore"):
                perturbed = D + noise * (scale * level)
            if not np.all(np.isfinite(perturbed)):
                raise ScienceBatch3Error("feature perturbation is not representable")
            ll.append(evaluate(perturbed, K)[0])
        table[level] = float(np.mean(ll)) if level else base
    return {"log_loss": table, "degradation": {k: v - base for k, v in table.items()},
            "zero_noise_log_loss": base}


# --------------------------------------------------------------------------- SD10
def score_distribution_gof(observed_counts: ArrayLike, expected_probs: ArrayLike, *, min_expected: float = 5.0, n_fitted_params: int = 0) -> dict[str, float]:
    """Pearson asymptotic score-cell test with one prespecified sparse pool."""
    raw_o, raw_p = np.asarray(observed_counts), np.asarray(expected_probs)
    if raw_o.dtype.kind not in "iuf" or raw_p.dtype.kind not in "iuf":
        raise ScienceBatch3Error("observed counts and expected probabilities must be real")
    # Check represented counts and their sum in the integer domain before
    # constructing binary64 expected counts. np.sum(float_counts) can round
    # an unsupported 2**53+1 total down to a supported 2**53.
    exact_total = 0
    for value in raw_o.flat:
        if not np.isfinite(value) or value < 0:
            raise ScienceBatch3Error("observed counts must be nonnegative integers")
        count = int(value)
        if count != value or count > 2**53:
            raise ScienceBatch3Error("observed counts must be representable integers")
        exact_total += count
        if exact_total > 2**53:
            raise ScienceBatch3Error("observed count total must be positive and representable")
    o = as_vector(raw_o)
    p = as_vector(raw_p)
    if any(np.ndim(v) != 0 or np.iscomplexobj(v) for v in (min_expected, n_fitted_params)):
        raise ScienceBatch3Error("chi-square min_expected and n_fitted_params must be real scalars")
    threshold = require_positive("min_expected", min_expected)
    if threshold < 5:
        raise ScienceBatch3Error("min_expected below the supported chi-square threshold of five")
    fitted = require_int("n_fitted_params", n_fitted_params, 0)
    if (o.size != p.size or np.any(o < 0) or np.any(o != np.floor(o))
        or np.any(o > 2**53) or np.any(p < 0) or not abs(float(p.sum()) - 1.0) <= 1e-6):
        raise ScienceBatch3Error("observed counts and expected probabilities must be valid and aligned")
    n = float(exact_total)
    if not 0 < n <= 2**53:
        raise ScienceBatch3Error("observed count total must be positive and representable")
    if np.any((p == 0) & (o > 0)):
        raise ScienceBatch3Error("structurally impossible positive observation under zero probability")
    support = p > 0
    o, p = o[support], p[support]
    e = n * (p / p.sum())
    if not np.all(np.isfinite(e)) or np.any(e <= 0):
        raise ScienceBatch3Error("positive expected counts must be representable")
    keep = e >= threshold
    if keep.sum() < 2:
        raise ScienceBatch3Error("too few cells with sufficient expected counts")
    oo, ee = o[keep], e[keep]
    if np.any(~keep):
        pooled = float(e[~keep].sum())
        if pooled < threshold:
            raise ScienceBatch3Error("pooled expected count below supported chi-square threshold")
        oo = np.r_[oo, o[~keep].sum()]
        ee = np.r_[ee, pooled]
    chi2 = float(np.sum((oo - ee) ** 2 / ee))
    df = int(oo.size - 1 - fitted)
    if df < 1:
        raise ScienceBatch3Error("non-positive degrees of freedom")
    return {"chi2": chi2, "df": df, "p_value": float(stats.chi2.sf(chi2, df)), "cells": int(oo.size)}
