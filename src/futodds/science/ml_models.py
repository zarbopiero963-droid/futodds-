"""Batch 3 (t460u) machine-learning laboratory models, NumPy/SciPy only.

Catalog slots 151-166. Each routine is a faithful implementation of a
published algorithm *definition*; none is the named third-party library
(e.g. ``xgboost_fit`` implements the Chen & Guestrin (2016) second-order
regularised objective, it is not the XGBoost package). Not Futodds vendor
formulas. IMPLEMENTED is not TRAINED / CALIBRATED / SCIENTIFICALLY_VALIDATED.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Callable, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize

from futodds.science.b3_common import (
    ScienceBatch3Error,
    as_labels,
    as_matrix,
    as_vector,
    multiclass_log_loss,
    one_hot,
    require_int,
    require_positive,
    sigmoid,
    softmax,
)


def _weights(sample_weight: ArrayLike | None, n: int) -> NDArray[np.floating]:
    if sample_weight is None:
        return np.ones(n)
    w = as_vector(sample_weight, "sample_weight")
    if w.size != n or np.any(w < 0) or w.sum() <= 0:
        raise ScienceBatch3Error("sample_weight must be non-negative, length n, with positive sum")
    return w


# --------------------------------------------------------------------------- 151
def logistic_regression_fit(
    X: ArrayLike,
    y: ArrayLike,
    *,
    l2: float = 1e-6,
    sample_weight: ArrayLike | None = None,
    max_iter: int = 100,
    tol: float = 1e-10,
) -> dict[str, Any]:
    """Binary logistic regression by Newton-IRLS on the L2-penalised NLL.

    Minimises  -Σ w_i [y_i log p_i + (1-y_i) log(1-p_i)] + (l2/2)||β||²,
    p_i = σ(b + x_iᵀβ); the intercept b is not penalised (Cox 1958).
    """
    X = as_matrix(X)
    y = as_labels(y, 2)
    if y.size != X.shape[0]:
        raise ScienceBatch3Error("X and y length mismatch")
    l2 = require_positive("l2", l2, strict=False)
    w = _weights(sample_weight, y.size)
    n, d = X.shape
    Z = np.hstack([np.ones((n, 1)), X])
    beta = np.zeros(d + 1)
    pen = np.full(d + 1, l2)
    pen[0] = 0.0
    converged = False
    it = 0
    for it in range(1, max_iter + 1):
        p = sigmoid(Z @ beta)
        grad = Z.T @ (w * (p - y)) + pen * beta
        H = (Z * (w * p * (1 - p))[:, None]).T @ Z + np.diag(pen) + 1e-12 * np.eye(d + 1)
        step = np.linalg.solve(H, grad)
        beta = beta - step
        if float(np.max(np.abs(step))) < tol:
            converged = True
            break
    return {"intercept": float(beta[0]), "coef": beta[1:].copy(), "n_iter": it, "converged": converged, "l2": l2}


def logistic_regression_predict_proba(model: dict[str, Any], X: ArrayLike) -> NDArray[np.floating]:
    X = as_matrix(X)
    p1 = sigmoid(model["intercept"] + X @ np.asarray(model["coef"]))
    return np.column_stack([1 - p1, p1])


def logistic_penalised_nll(beta: ArrayLike, X: ArrayLike, y: ArrayLike, l2: float, sample_weight=None) -> float:
    """Objective minimised by :func:`logistic_regression_fit` (for audits)."""
    X = as_matrix(X)
    y = as_labels(y, 2)
    w = _weights(sample_weight, y.size)
    b = np.asarray(beta, dtype=float)
    z = b[0] + X @ b[1:]
    nll = np.sum(w * (np.logaddexp(0.0, z) - y * z))
    return float(nll + 0.5 * l2 * np.sum(b[1:] ** 2))


# --------------------------------------------------------------------------- 152
def _mn_unpack(theta: NDArray, K: int, d: int) -> NDArray:
    W = np.zeros((d + 1, K))
    W[:, : K - 1] = theta.reshape(d + 1, K - 1)
    return W


def multinomial_logistic_loss_grad(theta, Z, Y, w, l2, K):
    d = Z.shape[1] - 1
    W = _mn_unpack(np.asarray(theta, float), K, d)
    S = Z @ W
    S = S - S.max(axis=1, keepdims=True)
    logZ = np.log(np.exp(S).sum(axis=1))
    logP = S - logZ[:, None]
    loss = -np.sum(w * np.sum(Y * logP, axis=1)) + 0.5 * l2 * np.sum(W[1:, :] ** 2)
    P = np.exp(logP)
    G = Z.T @ ((P - Y) * w[:, None])
    G[1:, :] += l2 * W[1:, :]
    return float(loss), G[:, : K - 1].ravel()


def multinomial_logistic_fit(
    X: ArrayLike,
    y: ArrayLike,
    n_classes: int,
    *,
    l2: float = 1e-4,
    sample_weight: ArrayLike | None = None,
    max_iter: int = 500,
) -> dict[str, Any]:
    """Softmax regression with last class as reference (identifiable), L2 on slopes.

    P(Y=k|x) = exp(b_k + xᵀβ_k) / Σ_j exp(b_j + xᵀβ_j), β_K = 0, b_K = 0.
    Minimised with L-BFGS-B and the analytic gradient.
    """
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    if y.size != X.shape[0]:
        raise ScienceBatch3Error("X and y length mismatch")
    l2 = require_positive("l2", l2, strict=False)
    w = _weights(sample_weight, y.size)
    Z = np.hstack([np.ones((X.shape[0], 1)), X])
    Y = one_hot(y, K)
    theta0 = np.zeros((Z.shape[1]) * (K - 1))
    res = optimize.minimize(
        multinomial_logistic_loss_grad, theta0, args=(Z, Y, w, l2, K), jac=True,
        method="L-BFGS-B", options={"maxiter": max_iter, "gtol": 1e-9},
    )
    W = _mn_unpack(res.x, K, X.shape[1])
    return {"W": W, "n_classes": K, "converged": bool(res.success), "loss": float(res.fun), "l2": l2}


def multinomial_logistic_predict_proba(model: dict[str, Any], X: ArrayLike) -> NDArray[np.floating]:
    X = as_matrix(X)
    Z = np.hstack([np.ones((X.shape[0], 1)), X])
    return softmax(Z @ model["W"], axis=1)


# --------------------------------------------------------------------------- 153
def _ordinal_unpack(theta, K, d):
    th = np.asarray(theta, float)
    cuts = np.cumsum(np.concatenate([[th[0]], np.exp(th[1 : K - 1])]))
    beta = th[K - 1 :]
    return cuts, beta


def ordinal_logit_proba_from_params(cuts: ArrayLike, beta: ArrayLike, X: ArrayLike) -> NDArray[np.floating]:
    """Proportional-odds probabilities: P(Y≤k|x)=σ(θ_k − xᵀβ) (McCullagh 1980)."""
    X = as_matrix(X)
    cuts = as_vector(cuts, "cuts")
    if np.any(np.diff(cuts) <= 0):
        raise ScienceBatch3Error("cut-points must be strictly increasing")
    eta = X @ as_vector(beta, "beta")
    C = sigmoid(cuts[None, :] - eta[:, None])
    C = np.hstack([np.zeros((X.shape[0], 1)), C, np.ones((X.shape[0], 1))])
    return np.clip(np.diff(C, axis=1), 0.0, 1.0)


def ordinal_logit_fit(X: ArrayLike, y: ArrayLike, n_classes: int, *, l2: float = 1e-6, max_iter: int = 500) -> dict[str, Any]:
    """Maximum-likelihood proportional-odds (cumulative logit) model."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    d = X.shape[1]

    def nll(theta):
        cuts, beta = _ordinal_unpack(theta, K, d)
        P = ordinal_logit_proba_from_params(cuts, beta, X)
        return float(-np.sum(np.log(np.clip(P[np.arange(y.size), y], 1e-300, 1))) + 0.5 * l2 * beta @ beta)

    freq = np.bincount(y, minlength=K) + 0.5
    cum = np.cumsum(freq)[:-1] / freq.sum()
    logits = np.log(cum / (1 - cum))
    theta0 = np.concatenate([[logits[0]], np.log(np.maximum(np.diff(logits), 1e-3)), np.zeros(d)])
    res = optimize.minimize(nll, theta0, method="L-BFGS-B", options={"maxiter": max_iter})
    cuts, beta = _ordinal_unpack(res.x, K, d)
    return {"cuts": cuts, "beta": beta, "n_classes": K, "converged": bool(res.success), "nll": float(res.fun)}


def ordinal_logit_predict_proba(model: dict[str, Any], X: ArrayLike) -> NDArray[np.floating]:
    return ordinal_logit_proba_from_params(model["cuts"], model["beta"], X)


# --------------------------------------------------------------------------- trees
@dataclass
class _Node:
    feature: int = -1
    threshold: float = 0.0
    left: int = -1
    right: int = -1
    value: Any = None
    depth: int = 0


@dataclass
class TreeModel:
    nodes: list[_Node] = field(default_factory=list)
    importances: NDArray | None = None

    def apply(self, X: NDArray) -> NDArray[np.integer]:
        feat = np.array([nd.feature for nd in self.nodes])
        thr = np.array([nd.threshold for nd in self.nodes])
        left = np.array([nd.left for nd in self.nodes])
        right = np.array([nd.right for nd in self.nodes])
        idx = np.zeros(X.shape[0], dtype=int)
        rows = np.arange(X.shape[0])
        while True:
            f = feat[idx]
            inner = f >= 0
            if not np.any(inner):
                return idx
            r = rows[inner]
            go_left = X[r, f[inner]] <= thr[idx[inner]]
            idx[r] = np.where(go_left, left[idx[inner]], right[idx[inner]])

    def predict_value(self, X: NDArray) -> NDArray:
        leaves = self.apply(X)
        return np.array([self.nodes[l].value for l in leaves])


def _candidate_features(d: int, max_features: int | None, rng) -> NDArray:
    if max_features is None or max_features >= d:
        return np.arange(d)
    return np.sort(rng.choice(d, size=max_features, replace=False))


def _best_gini_split(X, Yoh, idx, feats, min_leaf):
    best = (0.0, -1, 0.0)
    n = idx.size
    tot = Yoh[idx].sum(axis=0)
    parent = 1.0 - np.sum((tot / n) ** 2)
    for f in feats:
        order = idx[np.argsort(X[idx, f], kind="mergesort")]
        xs = X[order, f]
        cl = np.cumsum(Yoh[order], axis=0)[:-1]
        nl = np.arange(1, n)
        valid = (xs[1:] > xs[:-1]) & (nl >= min_leaf) & (n - nl >= min_leaf)
        if not np.any(valid):
            continue
        cr = tot - cl
        gl = 1.0 - np.sum((cl / nl[:, None]) ** 2, axis=1)
        gr = 1.0 - np.sum((cr / (n - nl)[:, None]) ** 2, axis=1)
        dec = parent - (nl * gl + (n - nl) * gr) / n
        dec[~valid] = -np.inf
        j = int(np.argmax(dec))
        if dec[j] > best[0] + 1e-15:
            best = (float(dec[j]), int(f), float(0.5 * (xs[j] + xs[j + 1])))
    return best


def cart_classifier_fit(
    X: ArrayLike, y: ArrayLike, n_classes: int, *, max_depth: int = 6, min_samples_leaf: int = 5,
    max_features: int | None = None, seed: int = 0, sample_index: ArrayLike | None = None,
) -> TreeModel:
    """CART classification tree with Gini impurity (Breiman et al. 1984)."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    rng = np.random.default_rng(seed)
    Yoh = one_hot(y, K)
    root_idx = np.arange(y.size) if sample_index is None else np.asarray(sample_index, int)
    tree = TreeModel(importances=np.zeros(X.shape[1]))
    stack = [(root_idx, 0, None, None)]
    tree.nodes.append(_Node())
    work = [(0, root_idx, 0)]
    N = root_idx.size
    while work:
        nid, idx, depth = work.pop()
        counts = Yoh[idx].sum(axis=0)
        node = tree.nodes[nid]
        node.depth = depth
        node.value = (counts + 1e-12) / (counts.sum() + K * 1e-12)
        if depth >= max_depth or idx.size < 2 * min_samples_leaf or counts.max() == idx.size:
            continue
        feats = _candidate_features(X.shape[1], max_features, rng)
        gain, f, thr = _best_gini_split(X, Yoh, idx, feats, min_samples_leaf)
        if f < 0:
            continue
        tree.importances[f] += gain * idx.size / N
        node.feature, node.threshold = f, thr
        left = idx[X[idx, f] <= thr]
        right = idx[X[idx, f] > thr]
        node.left = len(tree.nodes); tree.nodes.append(_Node())
        node.right = len(tree.nodes); tree.nodes.append(_Node())
        work.append((node.left, left, depth + 1))
        work.append((node.right, right, depth + 1))
    del stack
    return tree


# --------------------------------------------------------------------------- 154
def random_forest_fit(
    X: ArrayLike, y: ArrayLike, n_classes: int, *, n_trees: int = 50, max_depth: int = 6,
    min_samples_leaf: int = 5, max_features: int | str | None = "sqrt", seed: int = 0,
) -> dict[str, Any]:
    """Random forest (Breiman 2001): bootstrap samples + random feature subsets per split."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    require_int("n_trees", n_trees, 1)
    d = X.shape[1]
    mf = max(1, int(math.sqrt(d))) if max_features == "sqrt" else max_features
    rng = np.random.default_rng(seed)
    trees = []
    for t in range(n_trees):
        boot = rng.integers(0, y.size, size=y.size)
        trees.append(cart_classifier_fit(X, y, K, max_depth=max_depth, min_samples_leaf=min_samples_leaf,
                                         max_features=mf, seed=int(rng.integers(0, 2**31 - 1)), sample_index=boot))
    imp = np.mean([t.importances for t in trees], axis=0)
    s = imp.sum()
    return {"trees": trees, "n_classes": K, "feature_importances_mdi": imp / s if s > 0 else imp}


def random_forest_predict_proba(model: dict[str, Any], X: ArrayLike) -> NDArray[np.floating]:
    X = as_matrix(X)
    P = np.mean([np.vstack(t.predict_value(X)) for t in model["trees"]], axis=0)
    return P / P.sum(axis=1, keepdims=True)


# --------------------------------------------------------------------------- boosting core
def second_order_split_gain(G_L: float, H_L: float, G_R: float, H_R: float, lam: float, gamma: float = 0.0) -> float:
    """XGBoost structure-score gain (Chen & Guestrin 2016, eq. 7)."""
    def s(G, H):
        return G * G / (H + lam)
    return 0.5 * (s(G_L, H_L) + s(G_R, H_R) - s(G_L + G_R, H_L + H_R)) - gamma


def second_order_leaf_weight(G: float, H: float, lam: float) -> float:
    """Optimal leaf weight w* = −G/(H+λ) (Chen & Guestrin 2016, eq. 5)."""
    return -G / (H + lam)


def _grow_gh_tree(X, g, h, idx, *, max_depth, min_leaf, lam, gamma, min_child_weight, leaf_fn,
                  leafwise_max_leaves=None, binned=None):
    """Grow a regression tree on gradient/hessian statistics.

    Depth-wise (exact greedy) by default; best-first leaf-wise growth when
    ``leafwise_max_leaves`` is set (LightGBM style). ``binned`` supplies
    integer histogram bins and their upper edges for histogram split search.
    """
    tree = TreeModel(importances=np.zeros(X.shape[1]))

    def best_split(idx_):
        G, H = g[idx_].sum(), h[idx_].sum()
        best = (0.0, -1, 0.0)
        for f in range(X.shape[1]):
            if binned is not None:
                codes, edges = binned
                c = codes[idx_, f]
                nb = len(edges[f])
                Gb = np.bincount(c, weights=g[idx_], minlength=nb)
                Hb = np.bincount(c, weights=h[idx_], minlength=nb)
                Nb = np.bincount(c, minlength=nb)
                GL, HL, NL = np.cumsum(Gb)[:-1], np.cumsum(Hb)[:-1], np.cumsum(Nb)[:-1]
                thr_all = np.asarray(edges[f])[:-1]
            else:
                order = idx_[np.argsort(X[idx_, f], kind="mergesort")]
                xs = X[order, f]
                GL, HL = np.cumsum(g[order])[:-1], np.cumsum(h[order])[:-1]
                NL = np.arange(1, order.size)
                distinct = xs[1:] > xs[:-1]
                thr_all = 0.5 * (xs[1:] + xs[:-1])
            n = idx_.size
            ok = (NL >= min_leaf) & (n - NL >= min_leaf) & (HL >= min_child_weight) & (H - HL >= min_child_weight)
            if binned is None:
                ok &= distinct
            if not np.any(ok):
                continue
            gain = 0.5 * (GL**2 / (HL + lam) + (G - GL) ** 2 / (H - HL + lam) - G**2 / (H + lam)) - gamma
            gain[~ok] = -np.inf
            j = int(np.argmax(gain))
            if gain[j] > best[0] + 1e-15:
                best = (float(gain[j]), f, float(thr_all[j]))
        return best

    tree.nodes.append(_Node(value=leaf_fn(idx)))
    if leafwise_max_leaves is None:
        work = [(0, idx, 0)]
        while work:
            nid, ii, depth = work.pop()
            nd = tree.nodes[nid]
            nd.depth = depth
            if depth >= max_depth or ii.size < 2 * min_leaf:
                continue
            gain, f, thr = best_split(ii)
            if f < 0:
                continue
            tree.importances[f] += gain
            li, ri = ii[X[ii, f] <= thr], ii[X[ii, f] > thr]
            nd.feature, nd.threshold = f, thr
            nd.left = len(tree.nodes); tree.nodes.append(_Node(value=leaf_fn(li)))
            nd.right = len(tree.nodes); tree.nodes.append(_Node(value=leaf_fn(ri)))
            work += [(nd.left, li, depth + 1), (nd.right, ri, depth + 1)]
    else:
        frontier = {0: (idx, 0, best_split(idx))}
        n_leaves = 1
        while frontier and n_leaves < leafwise_max_leaves:
            nid = max(frontier, key=lambda k: frontier[k][2][0])
            ii, depth, (gain, f, thr) = frontier.pop(nid)
            if f < 0 or gain <= 0 or depth >= max_depth:
                continue
            nd = tree.nodes[nid]
            tree.importances[f] += gain
            li, ri = ii[X[ii, f] <= thr], ii[X[ii, f] > thr]
            nd.feature, nd.threshold = f, thr
            nd.left = len(tree.nodes); tree.nodes.append(_Node(value=leaf_fn(li), depth=depth + 1))
            nd.right = len(tree.nodes); tree.nodes.append(_Node(value=leaf_fn(ri), depth=depth + 1))
            n_leaves += 1
            for cid, cii in ((nd.left, li), (nd.right, ri)):
                if cii.size >= 2 * min_leaf:
                    frontier[cid] = (cii, depth + 1, best_split(cii))
    return tree


def _boost_softmax(X, y, K, *, n_rounds, learning_rate, tree_kwargs, leaf_rule, second_order=True, binned=None):
    n = y.size
    Y = one_hot(y, K)
    prior = np.log(np.clip(Y.mean(axis=0), 1e-12, 1))
    F = np.tile(prior, (n, 1))
    rounds: list[list[TreeModel]] = []
    for _ in range(n_rounds):
        P = softmax(F, axis=1)
        round_trees = []
        for k in range(K):
            g = P[:, k] - Y[:, k]
            h = np.maximum(P[:, k] * (1 - P[:, k]), 1e-12)
            if not second_order:
                hh = np.ones(n)
            else:
                hh = h
            leaf_fn = leaf_rule(g, h, K)
            tr = _grow_gh_tree(X, g, hh, np.arange(n), leaf_fn=leaf_fn, binned=binned, **tree_kwargs)
            F[:, k] += learning_rate * tr.predict_value(X).astype(float)
            round_trees.append(tr)
        rounds.append(round_trees)
    return {"prior": prior, "rounds": rounds, "learning_rate": learning_rate, "n_classes": K}


def boosted_predict_proba(model: dict[str, Any], X: ArrayLike) -> NDArray[np.floating]:
    X = as_matrix(X)
    F = np.tile(model["prior"], (X.shape[0], 1))
    for rt in model["rounds"]:
        for k, tr in enumerate(rt):
            if model.get("oblivious"):
                F[:, k] += model["learning_rate"] * _oblivious_predict(tr, X)
            else:
                F[:, k] += model["learning_rate"] * tr.predict_value(X).astype(float)
    return softmax(F, axis=1)


# --------------------------------------------------------------------------- 155
def gradient_boosting_fit(X, y, n_classes, *, n_rounds=50, learning_rate=0.1, max_depth=3, min_samples_leaf=5):
    """Friedman (2001) multiclass LK_TreeBoost: least-squares trees on residuals
    r = y_k − p_k, leaf value γ = (K−1)/K · Σr / Σ|r|(1−|r|)."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)

    def leaf_rule(g, h, K_):
        def fn(ii):
            r = -g[ii]
            den = np.sum(np.abs(r) * (1 - np.abs(r)))
            return float((K_ - 1) / K_ * r.sum() / den) if den > 1e-12 else 0.0
        return fn

    kw = dict(max_depth=max_depth, min_leaf=min_samples_leaf, lam=0.0, gamma=0.0, min_child_weight=0.0)
    return _boost_softmax(X, y, K, n_rounds=n_rounds, learning_rate=learning_rate, tree_kwargs=kw,
                          leaf_rule=leaf_rule, second_order=False)


# --------------------------------------------------------------------------- 156
def xgboost_fit(X, y, n_classes, *, n_rounds=50, learning_rate=0.3, max_depth=3, reg_lambda=1.0, gamma=0.0,
                min_child_weight=1e-3, min_samples_leaf=1):
    """Second-order regularised tree boosting (Chen & Guestrin 2016), softmax objective,
    g=p−y, h=p(1−p), exact greedy split search, leaf weight −G/(H+λ)."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)

    def leaf_rule(g, h, K_):
        return lambda ii: second_order_leaf_weight(g[ii].sum(), h[ii].sum(), reg_lambda)

    kw = dict(max_depth=max_depth, min_leaf=min_samples_leaf, lam=reg_lambda, gamma=gamma, min_child_weight=min_child_weight)
    return _boost_softmax(X, y, K, n_rounds=n_rounds, learning_rate=learning_rate, tree_kwargs=kw, leaf_rule=leaf_rule)


# --------------------------------------------------------------------------- 157
def quantile_bin(X: ArrayLike, max_bin: int = 32) -> tuple[NDArray[np.integer], list[NDArray]]:
    """Histogram binning by empirical quantiles; returns codes and per-feature upper edges."""
    X = as_matrix(X)
    require_int("max_bin", max_bin, 2)
    codes = np.zeros(X.shape, dtype=int)
    edges = []
    for f in range(X.shape[1]):
        qs = np.unique(np.quantile(X[:, f], np.linspace(0, 1, max_bin + 1)[1:]))
        qs[-1] = np.inf
        codes[:, f] = np.searchsorted(qs, X[:, f], side="left")
        edges.append(qs)
    return codes, edges


def lightgbm_fit(X, y, n_classes, *, n_rounds=50, learning_rate=0.1, num_leaves=8, max_depth=8, max_bin=32,
                 reg_lambda=1.0, min_samples_leaf=5, min_child_weight=1e-3):
    """Histogram-based GBDT with best-first (leaf-wise) growth (Ke et al. 2017).
    GOSS/EFB are not implemented (documented limitation)."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    binned = quantile_bin(X, max_bin)

    def leaf_rule(g, h, K_):
        return lambda ii: second_order_leaf_weight(g[ii].sum(), h[ii].sum(), reg_lambda)

    kw = dict(max_depth=max_depth, min_leaf=min_samples_leaf, lam=reg_lambda, gamma=0.0,
              min_child_weight=min_child_weight, leafwise_max_leaves=num_leaves)
    return _boost_softmax(X, y, K, n_rounds=n_rounds, learning_rate=learning_rate, tree_kwargs=kw,
                          leaf_rule=leaf_rule, binned=binned)


# --------------------------------------------------------------------------- 158
def catboost_ordered_target_statistic(categories: Sequence[Any], target: ArrayLike, *, prior: float, a: float = 1.0,
                                      permutation: ArrayLike | None = None) -> NDArray[np.floating]:
    """Ordered target statistic (Prokhorenkova et al. 2018):
    x̂_σ(i) = (Σ_{j: σ(j)<σ(i), c_j=c_i} y_j + a·prior) / (#{j: σ(j)<σ(i), c_j=c_i} + a)."""
    y = as_vector(target, "target")
    cats = list(categories)
    if len(cats) != y.size:
        raise ScienceBatch3Error("categories and target length mismatch")
    require_positive("a", a)
    perm = np.arange(y.size) if permutation is None else np.asarray(permutation, int)
    if sorted(perm.tolist()) != list(range(y.size)):
        raise ScienceBatch3Error("permutation must be a permutation of range(n)")
    sums: dict[Any, float] = {}
    cnts: dict[Any, int] = {}
    out = np.empty(y.size)
    for i in perm:
        c = cats[i]
        out[i] = (sums.get(c, 0.0) + a * prior) / (cnts.get(c, 0) + a)
        sums[c] = sums.get(c, 0.0) + y[i]
        cnts[c] = cnts.get(c, 0) + 1
    return out


def _fit_oblivious(X, g, h, depth, lam, binned):
    codes, edges = binned
    n = X.shape[0]
    leaf = np.zeros(n, dtype=int)
    splits = []
    for _ in range(depth):
        best = (-np.inf, -1, 0.0)
        for f in range(X.shape[1]):
            for b, thr in enumerate(edges[f][:-1]):
                right = (codes[:, f] > b).astype(int)
                code = leaf * 2 + right
                G = np.bincount(code, weights=g, minlength=2 ** (len(splits) + 1))
                H = np.bincount(code, weights=h, minlength=2 ** (len(splits) + 1))
                score = float(np.sum(G**2 / (H + lam)))
                if score > best[0] + 1e-15:
                    best = (score, f, float(thr), b)
        if best[1] < 0:
            break
        _, f, thr, b = best
        splits.append((f, thr))
        leaf = leaf * 2 + (codes[:, f] > b).astype(int)
    m = 2 ** len(splits)
    G = np.bincount(leaf, weights=g, minlength=m)
    H = np.bincount(leaf, weights=h, minlength=m)
    return {"splits": splits, "values": -G / (H + lam)}


def _oblivious_predict(tree, X):
    leaf = np.zeros(X.shape[0], dtype=int)
    for f, thr in tree["splits"]:
        leaf = leaf * 2 + (X[:, f] > thr).astype(int)
    return tree["values"][leaf]


def catboost_fit(X, y, n_classes, *, n_rounds=30, learning_rate=0.2, depth=3, reg_lambda=3.0, max_bin=16):
    """Symmetric (oblivious) trees with Newton leaf values (Prokhorenkova et al. 2018).
    Categorical features must first be encoded with
    :func:`catboost_ordered_target_statistic`. Ordered boosting of the
    gradients is not implemented (documented limitation)."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    binned = quantile_bin(X, max_bin)
    Y = one_hot(y, K)
    prior = np.log(np.clip(Y.mean(axis=0), 1e-12, 1))
    F = np.tile(prior, (y.size, 1))
    rounds = []
    for _ in range(n_rounds):
        P = softmax(F, axis=1)
        rt = []
        for k in range(K):
            g = P[:, k] - Y[:, k]
            h = np.maximum(P[:, k] * (1 - P[:, k]), 1e-12)
            tr = _fit_oblivious(X, g, h, depth, reg_lambda, binned)
            F[:, k] += learning_rate * _oblivious_predict(tr, X)
            rt.append(tr)
        rounds.append(rt)
    return {"prior": prior, "rounds": rounds, "learning_rate": learning_rate, "n_classes": K, "oblivious": True}


# --------------------------------------------------------------------------- 159
def gaussian_naive_bayes_fit(X: ArrayLike, y: ArrayLike, n_classes: int, *, var_smoothing: float = 1e-9) -> dict[str, Any]:
    """Gaussian naive Bayes: class priors, per-class feature means and variances
    (+ var_smoothing·max feature variance)."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    eps = var_smoothing * float(np.var(X, axis=0).max())
    mu = np.zeros((K, X.shape[1]))
    var = np.ones((K, X.shape[1]))
    prior = np.zeros(K)
    for k in range(K):
        Xk = X[y == k]
        if Xk.shape[0] == 0:
            raise ScienceBatch3Error(f"class {k} has no samples")
        mu[k], var[k], prior[k] = Xk.mean(axis=0), Xk.var(axis=0) + eps, Xk.shape[0] / y.size
    return {"mu": mu, "var": np.maximum(var, 1e-300), "prior": prior}


def gaussian_naive_bayes_predict_proba(model: dict[str, Any], X: ArrayLike) -> NDArray[np.floating]:
    X = as_matrix(X)
    mu, var, prior = model["mu"], model["var"], model["prior"]
    ll = -0.5 * np.sum(np.log(2 * np.pi * var)[None, :, :] + (X[:, None, :] - mu[None]) ** 2 / var[None], axis=2)
    return softmax(ll + np.log(prior)[None, :], axis=1)


# --------------------------------------------------------------------------- 160
def sgd_logistic_fit(X, y, *, alpha=1e-4, eta0=0.1, n_epochs=20, seed=0, average=True) -> dict[str, Any]:
    """Binary logistic regression by SGD with Bottou's schedule η_t = η0/(1+η0·α·t)
    and optional Polyak–Ruppert averaging."""
    X = as_matrix(X)
    y = as_labels(y, 2)
    require_positive("eta0", eta0)
    require_positive("alpha", alpha, strict=False)
    rng = np.random.default_rng(seed)
    n, d = X.shape
    w, b = np.zeros(d), 0.0
    wa, ba, t = np.zeros(d), 0.0, 0
    for _ in range(require_int("n_epochs", n_epochs)):
        for i in rng.permutation(n):
            eta = eta0 / (1.0 + eta0 * alpha * t)
            p = float(sigmoid(np.array([b + X[i] @ w]))[0])
            gr = p - y[i]
            w -= eta * (gr * X[i] + alpha * w)
            b -= eta * gr
            t += 1
            wa += (w - wa) / t
            ba += (b - ba) / t
    if average:
        w, b = wa, ba
    return {"intercept": float(b), "coef": w, "n_updates": t}


# --------------------------------------------------------------------------- 161
def _mlp_unpack(theta, d, H, K):
    i = 0
    W1 = theta[i : i + d * H].reshape(d, H); i += d * H
    b1 = theta[i : i + H]; i += H
    W2 = theta[i : i + H * K].reshape(H, K); i += H * K
    b2 = theta[i : i + K]
    return W1, b1, W2, b2


def mlp_loss_and_grad(theta, X, Y, hidden, l2):
    """Mean cross-entropy + (l2/2)||W||² of a 1-hidden-layer tanh/softmax MLP and its backprop gradient."""
    n, d = X.shape
    K = Y.shape[1]
    W1, b1, W2, b2 = _mlp_unpack(np.asarray(theta, float), d, hidden, K)
    A = np.tanh(X @ W1 + b1)
    S = A @ W2 + b2
    S = S - S.max(axis=1, keepdims=True)
    logP = S - np.log(np.exp(S).sum(axis=1, keepdims=True))
    loss = -np.sum(Y * logP) / n + 0.5 * l2 * (np.sum(W1**2) + np.sum(W2**2))
    dS = (np.exp(logP) - Y) / n
    gW2 = A.T @ dS + l2 * W2
    gb2 = dS.sum(axis=0)
    dA = dS @ W2.T * (1 - A**2)
    gW1 = X.T @ dA + l2 * W1
    gb1 = dA.sum(axis=0)
    return float(loss), np.concatenate([gW1.ravel(), gb1, gW2.ravel(), gb2])


def mlp_fit(X, y, n_classes, *, hidden=8, l2=1e-3, seed=0, max_iter=500) -> dict[str, Any]:
    """Multilayer perceptron (Rumelhart, Hinton & Williams 1986) trained full-batch with L-BFGS."""
    X = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    y = as_labels(y, K)
    H = require_int("hidden", hidden)
    d = X.shape[1]
    rng = np.random.default_rng(seed)
    theta0 = np.concatenate([rng.normal(0, 1 / math.sqrt(d), d * H), np.zeros(H),
                             rng.normal(0, 1 / math.sqrt(H), H * K), np.zeros(K)])
    res = optimize.minimize(mlp_loss_and_grad, theta0, args=(X, one_hot(y, K), H, l2), jac=True,
                            method="L-BFGS-B", options={"maxiter": max_iter})
    return {"theta": res.x, "d": d, "hidden": H, "n_classes": K, "loss": float(res.fun)}


def mlp_predict_proba(model: dict[str, Any], X: ArrayLike) -> NDArray[np.floating]:
    X = as_matrix(X)
    W1, b1, W2, b2 = _mlp_unpack(model["theta"], model["d"], model["hidden"], model["n_classes"])
    return softmax(np.tanh(X @ W1 + b1) @ W2 + b2, axis=1)


# --------------------------------------------------------------------------- 162
def ward_hierarchical_clustering(X: ArrayLike) -> NDArray[np.floating]:
    """Agglomerative Ward clustering via the Lance–Williams recurrence.

    Returns a SciPy-style linkage matrix (n−1)×4: [i, j, distance, size], where
    the distance is the Ward merge height sqrt(2·ΔSSE)."""
    X = as_matrix(X)
    n = X.shape[0]
    if n < 2:
        raise ScienceBatch3Error("need at least 2 observations")
    D = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(axis=2))
    active = {i: 1 for i in range(n)}
    ids = list(range(n))
    dist = {}
    for i in range(n):
        for j in range(i + 1, n):
            dist[(i, j)] = D[i, j]
    Z = np.zeros((n - 1, 4))
    nxt = n
    for step in range(n - 1):
        (a, b), dmin = min(dist.items(), key=lambda kv: (kv[1], kv[0]))
        na, nb = active[a], active[b]
        Z[step] = [min(a, b), max(a, b), dmin, na + nb]
        del active[a], active[b]
        new = {}
        for c, nc in active.items():
            dac = dist[(min(a, c), max(a, c))]
            dbc = dist[(min(b, c), max(b, c))]
            tot = na + nb + nc
            new[c] = math.sqrt(max(((na + nc) * dac**2 + (nb + nc) * dbc**2 - nc * dmin**2) / tot, 0.0))
        dist = {k: v for k, v in dist.items() if a not in k and b not in k}
        for c, v in new.items():
            dist[(c, nxt)] = v
        active[nxt] = na + nb
        nxt += 1
    del ids
    return Z


def cut_linkage(Z: ArrayLike, n_clusters: int) -> NDArray[np.integer]:
    Z = np.asarray(Z, float)
    n = Z.shape[0] + 1
    require_int("n_clusters", n_clusters, 1)
    parent = list(range(2 * n - 1))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for s in range(n - n_clusters):
        a, b = int(Z[s, 0]), int(Z[s, 1])
        parent[find(a)] = n + s
        parent[find(b)] = n + s
    roots = [find(i) for i in range(n)]
    uniq = {r: k for k, r in enumerate(dict.fromkeys(roots))}
    return np.array([uniq[r] for r in roots])


# --------------------------------------------------------------------------- 163
def kmeans_fit(X: ArrayLike, k: int, *, init: ArrayLike | None = None, seed: int = 0, max_iter: int = 300) -> dict[str, Any]:
    """Lloyd's algorithm with k-means++ seeding (Arthur & Vassilvitskii 2007)."""
    X = as_matrix(X)
    k = require_int("k", k)
    if k > X.shape[0]:
        raise ScienceBatch3Error("k exceeds number of points")
    rng = np.random.default_rng(seed)
    if init is None:
        C = [X[rng.integers(X.shape[0])]]
        for _ in range(1, k):
            d2 = np.min(((X[:, None, :] - np.array(C)[None]) ** 2).sum(axis=2), axis=1)
            C.append(X[rng.choice(X.shape[0], p=d2 / d2.sum())] if d2.sum() > 0 else X[rng.integers(X.shape[0])])
        C = np.array(C)
    else:
        C = as_matrix(init, "init").copy()
    labels = np.zeros(X.shape[0], dtype=int)
    for it in range(max_iter):
        d2 = ((X[:, None, :] - C[None]) ** 2).sum(axis=2)
        new = np.argmin(d2, axis=1)
        Cn = np.array([X[new == j].mean(axis=0) if np.any(new == j) else C[j] for j in range(k)])
        if it > 0 and np.array_equal(new, labels) and np.allclose(Cn, C):
            break
        labels, C = new, Cn
    inertia = float(((X - C[labels]) ** 2).sum())
    return {"centers": C, "labels": labels, "inertia": inertia}


# --------------------------------------------------------------------------- 164
def chronological_folds(n: int, n_splits: int, min_train: int | None = None) -> list[tuple[NDArray, NDArray]]:
    """Expanding-window folds on time-ordered rows: train = [0, t), test = [t, t+h)."""
    require_int("n_splits", n_splits)
    min_train = min_train or max(1, n // (n_splits + 1))
    h = (n - min_train) // n_splits
    if h < 1:
        raise ScienceBatch3Error("not enough rows for the requested folds")
    out = []
    for s in range(n_splits):
        t = min_train + s * h
        out.append((np.arange(0, t), np.arange(t, min(t + h, n) if s < n_splits - 1 else n)))
    return out


def automl_select(X, y, n_classes, candidates: dict[str, tuple[Callable, Callable]], *, n_splits=3) -> dict[str, Any]:
    """Automatic model search: each candidate (fit, predict_proba) is scored by
    mean out-of-sample log-loss on chronological expanding folds; argmin wins."""
    X = as_matrix(X)
    y = as_labels(y, n_classes)
    if not candidates:
        raise ScienceBatch3Error("no candidates")
    board = {}
    for name, (fit, pred) in candidates.items():
        losses = []
        for tr, te in chronological_folds(y.size, n_splits):
            m = fit(X[tr], y[tr], n_classes)
            losses.append(multiclass_log_loss(pred(m, X[te]), y[te]))
        board[name] = float(np.mean(losses))
    best = min(board, key=lambda k: (board[k], k))
    return {"best": best, "leaderboard": dict(sorted(board.items(), key=lambda kv: kv[1]))}


# --------------------------------------------------------------------------- 165
def tpe_minimize(f: Callable[[NDArray], float], bounds: Sequence[tuple[float, float]], *, n_trials=40, n_startup=10,
                 gamma=0.25, n_candidates=24, seed=0) -> dict[str, Any]:
    """Tree-structured Parzen Estimator (Bergstra et al. 2011), independent
    Gaussian Parzen densities per dimension, candidates ranked by l(x)/g(x)."""
    B = np.asarray(bounds, float)
    if B.ndim != 2 or B.shape[1] != 2 or np.any(B[:, 1] <= B[:, 0]):
        raise ScienceBatch3Error("bounds must be [(lo, hi), ...] with hi > lo")
    rng = np.random.default_rng(seed)
    d = B.shape[0]
    xs, ys = [], []

    def parzen_logpdf(x, pts):
        width = (B[:, 1] - B[:, 0]) / max(len(pts), 1) ** (1 / (d + 4))
        z = (x[None, :] - pts) / width
        lp = -0.5 * np.sum(z**2, axis=1) - np.sum(np.log(width * math.sqrt(2 * math.pi)))
        return float(np.logaddexp.reduce(lp) - math.log(len(pts)))

    for t in range(require_int("n_trials", n_trials)):
        if t < n_startup:
            x = rng.uniform(B[:, 0], B[:, 1])
        else:
            order = np.argsort(ys)
            n_good = max(1, int(math.ceil(gamma * len(ys))))
            good = np.array(xs)[order[:n_good]]
            bad = np.array(xs)[order[n_good:]] if len(ys) > n_good else np.array(xs)
            width = (B[:, 1] - B[:, 0]) / max(len(good), 1) ** (1 / (d + 4))
            cands = good[rng.integers(len(good), size=n_candidates)] + rng.normal(0, 1, (n_candidates, d)) * width
            cands = np.clip(cands, B[:, 0], B[:, 1])
            score = [parzen_logpdf(c, good) - parzen_logpdf(c, bad) for c in cands]
            x = cands[int(np.argmax(score))]
        xs.append(x)
        ys.append(float(f(x)))
    i = int(np.argmin(ys))
    return {"best_x": xs[i], "best_value": ys[i], "history_x": np.array(xs), "history_y": np.array(ys)}


# --------------------------------------------------------------------------- 166
def time_decay_weights(ages: ArrayLike, xi: float) -> NDArray[np.floating]:
    """Exponential time-decay weights φ(t)=exp(−ξ·age) (Dixon & Coles 1997, §4.5).
    Negative ages (future information) are rejected as leakage."""
    a = as_vector(ages, "ages")
    if np.any(a < 0):
        raise ScienceBatch3Error("negative age = future information (leakage)")
    return np.exp(-require_positive("xi", xi, strict=False) * a)


def time_decay_logistic_fit(X, y, ages, *, xi: float, l2: float = 1e-6) -> dict[str, Any]:
    """Logistic regression weighted by :func:`time_decay_weights`."""
    m = logistic_regression_fit(X, y, l2=l2, sample_weight=time_decay_weights(ages, xi))
    m["xi"] = xi
    return m
