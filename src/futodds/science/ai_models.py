"""Batch 3C advanced-AI slots (AI01-AI10) implemented in NumPy/SciPy.

PRE-MATCH research components only. Small-scale reference implementations of
the published architectures (no deep-learning framework, no GPU, no paid API):
parameters are fitted by L-BFGS on the exact objective. Mathematical
verification is not predictive validation; nothing here is certified.
"""

from __future__ import annotations

import math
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


# --------------------------------------------------------------------------- helpers
def _as_sequences(S: ArrayLike) -> NDArray[np.floating]:
    A = np.asarray(S, dtype=float)
    if A.ndim != 3 or 0 in A.shape:
        raise ScienceBatch3Error("sequences must be a non-empty (n, T, d) array")
    if not np.all(np.isfinite(A)):
        raise ScienceBatch3Error("sequences must be finite")
    return A


class _Packer:
    """Flatten/unflatten named parameter blocks."""

    def __init__(self, shapes: dict[str, tuple[int, ...]]):
        self.shapes = shapes
        self.sizes = {k: int(np.prod(s)) for k, s in shapes.items()}
        self.size = sum(self.sizes.values())

    def unpack(self, theta: NDArray) -> dict[str, NDArray]:
        out, i = {}, 0
        for k, s in self.shapes.items():
            out[k] = theta[i : i + self.sizes[k]].reshape(s)
            i += self.sizes[k]
        return out

    def pack(self, params: dict[str, NDArray]) -> NDArray:
        return np.concatenate([np.asarray(params[k], float).ravel() for k in self.shapes])

    def init(self, rng: np.random.Generator, scale: float = 0.3) -> NDArray:
        return rng.normal(0, scale, self.size)


def _fit_classifier(forward: Callable[[dict, NDArray], NDArray], packer: _Packer, S: NDArray, y: NDArray, K: int, *,
                    l2: float, seed: int, max_iter: int) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    Y = one_hot(y, K)

    def obj(theta):
        P = forward(packer.unpack(theta), S)
        return -float(np.mean(np.sum(Y * np.log(np.clip(P, 1e-300, 1)), axis=1))) + 0.5 * l2 * float(theta @ theta)

    res = optimize.minimize(obj, packer.init(rng), method="L-BFGS-B", options={"maxiter": max_iter})
    return {"params": packer.unpack(res.x), "theta": res.x, "loss": float(res.fun), "converged": bool(res.success),
            "n_classes": K}


# --------------------------------------------------------------------------- AI01
def sinusoidal_positional_encoding(T: int, d: int) -> NDArray[np.floating]:
    """PE[t, 2i] = sin(t/10000^{2i/d}), PE[t, 2i+1] = cos(t/10000^{2i/d}) (Vaswani et al. 2017)."""
    T, d = require_int("T", T), require_int("d", d)
    pos = np.arange(T)[:, None]
    i = np.arange(d)[None, :]
    ang = pos / np.power(10000.0, (2 * (i // 2)) / d)
    return np.where(i % 2 == 0, np.sin(ang), np.cos(ang))


def causal_self_attention(X: ArrayLike, Wq: ArrayLike, Wk: ArrayLike, Wv: ArrayLike) -> dict[str, NDArray]:
    """Single-head scaled dot-product attention with a causal mask:
    A = softmax(QKᵀ/√d_k + M), M_ij = −∞ for j > i; output A V (Vaswani et al. 2017)."""
    Xm = as_matrix(X)
    Q, Kx, V = Xm @ as_matrix(Wq, "Wq"), Xm @ as_matrix(Wk, "Wk"), Xm @ as_matrix(Wv, "Wv")
    dk = Q.shape[1]
    S = Q @ Kx.T / math.sqrt(dk)
    S = np.where(np.triu(np.ones_like(S, dtype=bool), 1), -np.inf, S)
    A = softmax(S, axis=1)
    return {"output": A @ V, "weights": A}


def _transformer_forward(p: dict, S: NDArray) -> NDArray:
    n, T, _ = S.shape
    dm = p["We"].shape[1]
    H = S @ p["We"] + sinusoidal_positional_encoding(T, dm)[None]
    Q, Kx, V = H @ p["Wq"], H @ p["Wk"], H @ p["Wv"]
    sc = np.einsum("ntd,nsd->nts", Q, Kx) / math.sqrt(dm)
    sc = np.where(np.triu(np.ones((T, T), bool), 1)[None], -np.inf, sc)
    A = softmax(sc, axis=2)
    Z = H + np.einsum("nts,nsd->ntd", A, V)  # residual connection
    return softmax(Z[:, -1, :] @ p["Wo"] + p["bo"], axis=1)


def temporal_transformer_fit(sequences: ArrayLike, y: ArrayLike, n_classes: int = 3, *, d_model: int = 4, l2: float = 1e-2,
                             seed: int = 0, max_iter: int = 300) -> dict[str, Any]:
    """One-layer causal Transformer encoder over each team-form sequence; the last
    position feeds a softmax head. Fitted by L-BFGS on mean log-loss + L2."""
    S = _as_sequences(sequences)
    K = require_int("n_classes", n_classes, 2)
    yy = as_labels(y, K)
    if yy.size != S.shape[0]:
        raise ScienceBatch3Error("y length must equal number of sequences")
    dm = require_int("d_model", d_model)
    pk = _Packer({"We": (S.shape[2], dm), "Wq": (dm, dm), "Wk": (dm, dm), "Wv": (dm, dm), "Wo": (dm, K), "bo": (K,)})
    m = _fit_classifier(_transformer_forward, pk, S, yy, K, l2=l2, seed=seed, max_iter=max_iter)
    m["arch"] = "transformer"
    return m


def temporal_transformer_predict_proba(model: dict, sequences: ArrayLike) -> NDArray[np.floating]:
    return _transformer_forward(model["params"], _as_sequences(sequences))


# --------------------------------------------------------------------------- AI02
def lstm_forward(X: ArrayLike, params: dict[str, ArrayLike]) -> dict[str, NDArray]:
    """LSTM with forget gate (Hochreiter & Schmidhuber 1997; Gers et al. 2000):
    f,i,o = σ(W·[h,x]+b), g = tanh(W_g·[h,x]+b_g), c_t = f⊙c_{t−1} + i⊙g, h_t = o⊙tanh(c_t).
    X may be (T, d) or batched (n, T, d)."""
    A = np.asarray(X, float)
    single = A.ndim == 2
    S = A[None] if single else A
    S = _as_sequences(S)
    W = {k: np.asarray(v, float) for k, v in params.items()}
    H = W["W"].shape[1] // 4
    n, T, _ = S.shape
    h, c = np.zeros((n, H)), np.zeros((n, H))
    hs = np.zeros((n, T, H))
    for t in range(T):
        z = np.concatenate([h, S[:, t, :]], axis=1) @ W["W"] + W["b"]
        f, i, o, g = sigmoid(z[:, :H]), sigmoid(z[:, H:2 * H]), sigmoid(z[:, 2 * H:3 * H]), np.tanh(z[:, 3 * H:])
        c = f * c + i * g
        h = o * np.tanh(c)
        hs[:, t] = h
    return {"h": hs[0] if single else hs, "c_last": c[0] if single else c}


def _lstm_forward_cls(p: dict, S: NDArray) -> NDArray:
    h = lstm_forward(S, {"W": p["W"], "b": p["b"]})["h"][:, -1, :]
    return softmax(h @ p["Wo"] + p["bo"], axis=1)


def lstm_classifier_fit(sequences: ArrayLike, y: ArrayLike, n_classes: int = 3, *, hidden: int = 3, l2: float = 1e-2,
                        seed: int = 0, max_iter: int = 300) -> dict[str, Any]:
    """LSTM over team-form sequences, softmax head on the last hidden state."""
    S = _as_sequences(sequences)
    K = require_int("n_classes", n_classes, 2)
    yy = as_labels(y, K)
    if yy.size != S.shape[0]:
        raise ScienceBatch3Error("y length must equal number of sequences")
    H = require_int("hidden", hidden)
    pk = _Packer({"W": (H + S.shape[2], 4 * H), "b": (4 * H,), "Wo": (H, K), "bo": (K,)})
    m = _fit_classifier(_lstm_forward_cls, pk, S, yy, K, l2=l2, seed=seed, max_iter=max_iter)
    m["arch"] = "lstm"
    return m


def lstm_predict_proba(model: dict, sequences: ArrayLike) -> NDArray[np.floating]:
    return _lstm_forward_cls(model["params"], _as_sequences(sequences))


# --------------------------------------------------------------------------- AI03
def dilated_causal_conv1d(x: ArrayLike, w: ArrayLike, dilation: int = 1, bias: float = 0.0) -> NDArray[np.floating]:
    """y_t = b + Σ_{k=0}^{K−1} w_k x_{t − d·k} with zero left-padding (Bai, Kolter & Koltun 2018).
    Output at t depends only on x_{≤t}."""
    xv, wv = as_vector(x), as_vector(w, "w")
    d = require_int("dilation", dilation)
    y = np.full(xv.size, float(bias))
    for k, wk in enumerate(wv):
        s = d * k
        if s < xv.size:
            y[s:] += wk * xv[: xv.size - s]
    return y


def _tcn_forward(p: dict, S: NDArray) -> NDArray:
    n, T, dch = S.shape
    feats = []
    for j in range(dch):
        x = S[:, :, j]
        h = np.zeros_like(x)
        for k in range(p["w1"].shape[1]):
            s = k
            h[:, s:] += p["w1"][j, k] * x[:, : T - s]
        h = np.maximum(h + p["b1"][j], 0.0)
        h2 = np.zeros_like(h)
        for k in range(p["w2"].shape[1]):
            s = 2 * k
            if s < T:
                h2[:, s:] += p["w2"][j, k] * h[:, : T - s]
        h2 = np.maximum(h2 + p["b2"][j], 0.0) + x  # residual block
        feats.append(h2[:, -1])
    F = np.column_stack(feats)
    return softmax(F @ p["Wo"] + p["bo"], axis=1)


def tcn_classifier_fit(sequences: ArrayLike, y: ArrayLike, n_classes: int = 3, *, kernel: int = 2, l2: float = 1e-2,
                       seed: int = 0, max_iter: int = 300) -> dict[str, Any]:
    """Two-layer depthwise TCN (dilations 1, 2, ReLU, residual) over each feature
    channel; the causal output at the last step feeds a softmax head."""
    S = _as_sequences(sequences)
    K = require_int("n_classes", n_classes, 2)
    yy = as_labels(y, K)
    if yy.size != S.shape[0]:
        raise ScienceBatch3Error("y length must equal number of sequences")
    kz = require_int("kernel", kernel)
    d = S.shape[2]
    pk = _Packer({"w1": (d, kz), "b1": (d,), "w2": (d, kz), "b2": (d,), "Wo": (d, K), "bo": (K,)})
    m = _fit_classifier(_tcn_forward, pk, S, yy, K, l2=l2, seed=seed, max_iter=max_iter)
    m["arch"] = "tcn"
    return m


def tcn_predict_proba(model: dict, sequences: ArrayLike) -> NDArray[np.floating]:
    return _tcn_forward(model["params"], _as_sequences(sequences))


# --------------------------------------------------------------------------- AI04
def bayesian_nn_laplace_fit(X: ArrayLike, y: ArrayLike, *, hidden: int = 20, prior_precision: float = 1.0, seed: int = 0,
                            max_iter: int = 100) -> dict[str, Any]:
    """Bayesian neural network with a fixed random tanh hidden layer and a Bayesian
    logistic output layer: Gaussian prior N(0, α⁻¹I), MAP by Newton, Laplace
    posterior N(w_MAP, H⁻¹) (MacKay 1992). Binary target."""
    Xm = as_matrix(X)
    yy = as_labels(y, 2)
    if yy.size != Xm.shape[0]:
        raise ScienceBatch3Error("X and y must align")
    a = require_positive("prior_precision", prior_precision)
    rng = np.random.default_rng(seed)
    mu, sd = Xm.mean(0), Xm.std(0)
    sd[sd == 0] = 1.0
    W1 = rng.normal(0, 1 / math.sqrt(Xm.shape[1]), (Xm.shape[1], require_int("hidden", hidden)))
    b1 = rng.normal(0, 0.5, W1.shape[1])
    Phi = np.column_stack([np.ones(Xm.shape[0]), np.tanh(((Xm - mu) / sd) @ W1 + b1)])
    w = np.zeros(Phi.shape[1])
    for _ in range(require_int("max_iter", max_iter)):
        p = sigmoid(Phi @ w)
        g = Phi.T @ (p - yy) + a * w
        Hm = (Phi * (p * (1 - p))[:, None]).T @ Phi + a * np.eye(w.size)
        step = np.linalg.solve(Hm, g)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    p = sigmoid(Phi @ w)
    Hm = (Phi * (p * (1 - p))[:, None]).T @ Phi + a * np.eye(w.size)
    return {"w_map": w, "posterior_cov": np.linalg.inv(Hm), "hessian": Hm, "W1": W1, "b1": b1, "mu": mu, "sd": sd,
            "prior_precision": a}


def bayesian_nn_features(model: dict, X: ArrayLike) -> NDArray[np.floating]:
    Xm = as_matrix(X)
    return np.column_stack([np.ones(Xm.shape[0]), np.tanh(((Xm - model["mu"]) / model["sd"]) @ model["W1"] + model["b1"])])


def bayesian_nn_predictive(model: dict, X: ArrayLike) -> dict[str, NDArray]:
    """Posterior predictive P(y=1|x) ≈ σ(κ(σ²) μ_a), κ = (1 + πσ²/8)^{−1/2},
    μ_a = φᵀw_MAP, σ² = φᵀΣφ (MacKay 1992 probit approximation)."""
    Phi = bayesian_nn_features(model, X)
    m = Phi @ model["w_map"]
    v = np.einsum("ij,jk,ik->i", Phi, model["posterior_cov"], Phi)
    return {"p": sigmoid(m / np.sqrt(1 + math.pi * v / 8)), "p_map": sigmoid(m), "activation_mean": m, "activation_var": v}


# --------------------------------------------------------------------------- AI05
def _moe_unpack(theta, d, K, E):
    G = theta[: (d + 1) * E].reshape(d + 1, E)
    Wx = theta[(d + 1) * E :].reshape(E, d + 1, K)
    return G, Wx


def mixture_of_experts_proba(theta: ArrayLike, X: ArrayLike, n_classes: int, n_experts: int) -> dict[str, NDArray]:
    """p(y|x) = Σ_e g_e(x) softmax(x̃ W_e)_y, g = softmax(x̃ G) (Jacobs et al. 1991)."""
    Xm = as_matrix(X)
    d, K, E = Xm.shape[1], require_int("n_classes", n_classes, 2), require_int("n_experts", n_experts)
    th = as_vector(theta, "theta")
    if th.size != (d + 1) * E + E * (d + 1) * K:
        raise ScienceBatch3Error("theta has the wrong size")
    G, Wx = _moe_unpack(th, d, K, E)
    Xt = np.column_stack([np.ones(Xm.shape[0]), Xm])
    g = softmax(Xt @ G, axis=1)
    Pe = softmax(np.einsum("nd,edk->nek", Xt, Wx), axis=2)
    return {"p": np.einsum("ne,nek->nk", g, Pe), "gates": g, "expert_probs": Pe}


def mixture_of_experts_fit(X: ArrayLike, y: ArrayLike, n_classes: int = 3, n_experts: int = 2, *, l2: float = 1e-3,
                           seed: int = 0, max_iter: int = 500) -> dict[str, Any]:
    """Maximum-likelihood mixture of multinomial-logistic experts with a softmax gate."""
    Xm = as_matrix(X)
    K, E = require_int("n_classes", n_classes, 2), require_int("n_experts", n_experts)
    yy = as_labels(y, K)
    if yy.size != Xm.shape[0]:
        raise ScienceBatch3Error("X and y must align")
    mu, sd = Xm.mean(0), Xm.std(0)
    sd[sd == 0] = 1.0
    Z = (Xm - mu) / sd
    n_par = (Z.shape[1] + 1) * E + E * (Z.shape[1] + 1) * K
    rng = np.random.default_rng(seed)

    def obj(th):
        P = mixture_of_experts_proba(th, Z, K, E)["p"]
        return multiclass_log_loss(P, yy) + 0.5 * l2 * float(th @ th)

    res = optimize.minimize(obj, rng.normal(0, 0.1, n_par), method="L-BFGS-B", options={"maxiter": max_iter})
    return {"theta": res.x, "loss": float(res.fun), "mu": mu, "sd": sd, "n_classes": K, "n_experts": E,
            "converged": bool(res.success)}


def mixture_of_experts_predict_proba(model: dict, X: ArrayLike) -> NDArray[np.floating]:
    Z = (as_matrix(X) - model["mu"]) / model["sd"]
    return mixture_of_experts_proba(model["theta"], Z, model["n_classes"], model["n_experts"])["p"]


# --------------------------------------------------------------------------- AI06
def neural_point_process_intensity(t: ArrayLike, times: ArrayLike, params: Sequence[float]) -> NDArray[np.floating]:
    """λ(t) = softplus(a + b·h(t)), h(t) = Σ_{t_i<t} e^{−β(t−t_i)} (a one-unit neural
    Hawkes-type intensity; Mei & Eisner 2017 use an LSTM state in place of h)."""
    a, b, beta = (float(v) for v in params)
    require_positive("beta", beta)
    tv = np.atleast_1d(np.asarray(t, float))
    ev = as_vector(times, "times", allow_empty=True)
    dt = tv[:, None] - ev[None, :]
    h = np.where(dt > 0, np.exp(-beta * np.where(dt > 0, dt, 0.0)), 0.0).sum(axis=1)
    return np.logaddexp(0.0, a + b * h)


def neural_point_process_loglik(times: ArrayLike, horizon: float, params: Sequence[float], *, n_quad: int = 32) -> float:
    """ℓ = Σ log λ(t_i) − ∫_0^T λ(s) ds; the compensator uses Gauss–Legendre
    quadrature on each inter-event interval (λ is smooth there)."""
    ev = as_vector(times, "times", allow_empty=True)
    T = require_positive("horizon", horizon)
    if ev.size and (np.any(np.diff(ev) <= 0) or ev[0] < 0 or ev[-1] > T):
        raise ScienceBatch3Error("times must be strictly increasing within [0, horizon]")
    xg, wg = np.polynomial.legendre.leggauss(require_int("n_quad", n_quad, 2))
    pts = np.r_[0.0, ev, T]
    comp = 0.0
    for lo, hi in zip(pts[:-1], pts[1:]):
        if hi > lo:
            s = 0.5 * (hi - lo) * xg + 0.5 * (hi + lo)
            comp += 0.5 * (hi - lo) * float(wg @ neural_point_process_intensity(s, ev, params))
    lam_ev = neural_point_process_intensity(ev, ev, params) if ev.size else np.array([])
    return float(np.sum(np.log(lam_ev)) - comp)


def neural_point_process_fit(times: ArrayLike, horizon: float) -> dict[str, float]:
    """MLE of (a, b, log β) by Nelder–Mead. DATA GAP: needs event times (goal minutes)."""
    ev = as_vector(times, "times")
    if ev.size < 3:
        raise ScienceBatch3Error("need at least 3 events")

    def nll(z):
        try:
            return -neural_point_process_loglik(ev, horizon, (z[0], z[1], math.exp(z[2])))
        except (ScienceBatch3Error, OverflowError):
            return 1e12

    a0 = math.log(math.expm1(ev.size / float(horizon)))
    bounds = [(-20.0, 10.0), (-20.0, 20.0), (-6.0, 4.0)]  # keeps λ finite and β identifiable
    res = optimize.minimize(nll, [a0, 0.0, 0.0], method="L-BFGS-B", bounds=bounds)
    res2 = optimize.minimize(nll, res.x, method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-11, "maxiter": 4000})
    if res2.fun < res.fun and all(lo <= v <= hi for v, (lo, hi) in zip(res2.x, bounds)):
        res = res2
    return {"a": float(res.x[0]), "b": float(res.x[1]), "beta": float(math.exp(res.x[2])), "loglik": float(-res.fun)}


# --------------------------------------------------------------------------- AI07
def neural_ode_forward(h0: ArrayLike, W: ArrayLike, b: ArrayLike, t_grid: ArrayLike, *, substeps: int = 10) -> NDArray[np.floating]:
    """Integrate dh/dt = tanh(W h + b) with classical RK4 (Chen et al. 2018 Neural ODE
    with a one-layer vector field). Returns h at each t in t_grid."""
    h = as_vector(h0, "h0").copy()
    Wm, bv, tg = as_matrix(W, "W"), as_vector(b, "b"), as_vector(t_grid, "t_grid")
    if Wm.shape != (h.size, h.size) or bv.size != h.size or np.any(np.diff(tg) <= 0):
        raise ScienceBatch3Error("W must be square, b match h0, t_grid increasing")
    f = lambda v: np.tanh(Wm @ v + bv)  # noqa: E731
    out = [h.copy()]
    m = require_int("substeps", substeps)
    for t0, t1 in zip(tg[:-1], tg[1:]):
        dt = (t1 - t0) / m
        for _ in range(m):
            k1 = f(h); k2 = f(h + dt / 2 * k1); k3 = f(h + dt / 2 * k2); k4 = f(h + dt * k3)
            h = h + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append(h.copy())
    return np.array(out)


def neural_ode_classifier_fit(X: ArrayLike, y: ArrayLike, n_classes: int = 3, *, l2: float = 1e-3, seed: int = 0,
                              max_iter: int = 200) -> dict[str, Any]:
    """h(0) = standardised x, h(1) from the Neural ODE, softmax head on h(1)."""
    Xm = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    yy = as_labels(y, K)
    mu, sd = Xm.mean(0), Xm.std(0)
    sd[sd == 0] = 1.0
    Z = (Xm - mu) / sd
    d = Z.shape[1]
    pk = _Packer({"W": (d, d), "b": (d,), "Wo": (d, K), "bo": (K,)})

    def fwd(p, Zs):
        H = Zs.copy()
        f = lambda V: np.tanh(V @ p["W"].T + p["b"])  # noqa: E731
        dt = 0.25
        for _ in range(4):
            k1 = f(H); k2 = f(H + dt / 2 * k1); k3 = f(H + dt / 2 * k2); k4 = f(H + dt * k3)
            H = H + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        return softmax(H @ p["Wo"] + p["bo"], axis=1)

    m = _fit_classifier(lambda p, S: fwd(p, S), pk, Z, yy, K, l2=l2, seed=seed, max_iter=max_iter)
    m.update({"mu": mu, "sd": sd, "_fwd": fwd})
    return m


def neural_ode_predict_proba(model: dict, X: ArrayLike) -> NDArray[np.floating]:
    return model["_fwd"](model["params"], (as_matrix(X) - model["mu"]) / model["sd"])


# --------------------------------------------------------------------------- AI08
def nt_xent_loss(Z1: ArrayLike, Z2: ArrayLike, temperature: float = 0.5) -> float:
    """SimCLR NT-Xent loss (Chen et al. 2020): for 2N L2-normalised views,
    ℓ_{i,j} = −log exp(sim(z_i,z_j)/τ) / Σ_{k≠i} exp(sim(z_i,z_k)/τ), averaged over all positive pairs."""
    A, B = as_matrix(Z1, "Z1"), as_matrix(Z2, "Z2")
    if A.shape != B.shape or A.shape[0] < 2:
        raise ScienceBatch3Error("Z1 and Z2 must share shape with >= 2 rows")
    tau = require_positive("temperature", temperature)
    Z = np.vstack([A, B])
    nrm = np.linalg.norm(Z, axis=1, keepdims=True)
    if np.any(nrm == 0):
        raise ScienceBatch3Error("zero embedding vector")
    Z = Z / nrm
    S = Z @ Z.T / tau
    np.fill_diagonal(S, -np.inf)
    N = A.shape[0]
    pos = np.r_[np.arange(N, 2 * N), np.arange(N)]
    lse = np.log(np.sum(np.exp(S - S.max(axis=1, keepdims=True)), axis=1)) + S.max(axis=1)
    return float(np.mean(lse - S[np.arange(2 * N), pos]))


def contrastive_linear_encoder_fit(X: ArrayLike, *, dim: int = 2, noise: float = 0.1, temperature: float = 0.5,
                                   seed: int = 0, max_iter: int = 200) -> dict[str, Any]:
    """Self-supervised linear encoder z = W x trained with NT-Xent on two Gaussian-noise
    augmentations of each row (fixed augmentation draws for a deterministic objective)."""
    Xm = as_matrix(X)
    rng = np.random.default_rng(seed)
    mu, sd = Xm.mean(0), Xm.std(0)
    sd[sd == 0] = 1.0
    Z = (Xm - mu) / sd
    V1 = Z + rng.normal(0, require_positive("noise", noise), Z.shape)
    V2 = Z + rng.normal(0, noise, Z.shape)
    k = require_int("dim", dim)

    def obj(w):
        Wm = w.reshape(Z.shape[1], k)
        return nt_xent_loss(V1 @ Wm, V2 @ Wm, temperature)

    w0 = rng.normal(0, 0.5, Z.shape[1] * k)
    res = optimize.minimize(obj, w0, method="L-BFGS-B", options={"maxiter": max_iter})
    return {"W": res.x.reshape(Z.shape[1], k), "loss": float(res.fun), "initial_loss": float(obj(w0)), "mu": mu, "sd": sd}


# --------------------------------------------------------------------------- AI09
def _mlogit_obj(w, X, Y, K, lam, w_ref):
    Wm = w.reshape(X.shape[1], K)
    Z = X @ Wm
    Z = Z - Z.max(axis=1, keepdims=True)
    logP = Z - np.log(np.exp(Z).sum(axis=1, keepdims=True))
    n = X.shape[0]
    diff = w - w_ref
    f = -float(np.sum(Y * logP)) / n + 0.5 * lam * float(diff @ diff)
    g = (X.T @ (np.exp(logP) - Y)).ravel() / n + lam * diff
    return f, g


def l2sp_finetune(X: ArrayLike, y: ArrayLike, source_weights: ArrayLike, n_classes: int = 3, *, lam: float = 0.1) -> dict[str, Any]:
    """Transfer learning by L2-SP fine-tuning (Li, Grandvalet & Davoine 2018):
    min_W  mean log-loss on the target data + (λ/2)||W − W_src||² for a multinomial
    logistic model with intercept column. λ → ∞ returns the source model; λ → 0 the target-only MLE."""
    Xm = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    yy = as_labels(y, K)
    Xt = np.column_stack([np.ones(Xm.shape[0]), Xm])
    w_src = as_vector(source_weights, "source_weights")
    if w_src.size != Xt.shape[1] * K:
        raise ScienceBatch3Error("source_weights must have (d+1)*K entries")
    lam = require_positive("lam", lam, strict=False)
    Y = one_hot(yy, K)
    res = optimize.minimize(_mlogit_obj, w_src.copy(), args=(Xt, Y, K, lam, w_src), jac=True, method="L-BFGS-B",
                            options={"maxiter": 2000, "gtol": 1e-10, "ftol": 1e-14})
    return {"weights": res.x, "loss": float(res.fun), "converged": bool(res.success), "n_classes": K}


def mlogit_weights_fit(X: ArrayLike, y: ArrayLike, n_classes: int = 3, *, l2: float = 1e-4) -> NDArray[np.floating]:
    """Source-domain multinomial logistic weights (intercept + slopes), used as W_src."""
    Xm = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    return l2sp_finetune(Xm, y, np.zeros((Xm.shape[1] + 1) * K), K, lam=l2)["weights"]


def mlogit_weights_predict_proba(weights: ArrayLike, X: ArrayLike, n_classes: int = 3) -> NDArray[np.floating]:
    Xm = as_matrix(X)
    Xt = np.column_stack([np.ones(Xm.shape[0]), Xm])
    return softmax(Xt @ as_vector(weights).reshape(Xt.shape[1], n_classes), axis=1)


# --------------------------------------------------------------------------- AI10
def reptile_meta_learn(tasks: Sequence[tuple[ArrayLike, ArrayLike]], n_classes: int = 3, *, inner_steps: int = 20,
                       inner_lr: float = 0.5, meta_lr: float = 0.5, meta_iters: int = 50, seed: int = 0) -> dict[str, Any]:
    """Reptile first-order meta-learning (Nichol, Achiam & Schulman 2018) of a
    multinomial-logistic initialisation across tasks (e.g. leagues):
    φ ← φ + ε (U_τ^k(φ) − φ), U^k = k steps of gradient descent on task τ."""
    if len(tasks) < 2:
        raise ScienceBatch3Error("need at least 2 tasks")
    K = require_int("n_classes", n_classes, 2)
    prepared = []
    d = None
    for Xa, ya in tasks:
        Xm = as_matrix(Xa)
        yy = as_labels(ya, K)
        if yy.size != Xm.shape[0]:
            raise ScienceBatch3Error("task X and y must align")
        d = Xm.shape[1] if d is None else d
        if Xm.shape[1] != d:
            raise ScienceBatch3Error("all tasks must share the feature dimension")
        prepared.append((np.column_stack([np.ones(Xm.shape[0]), Xm]), one_hot(yy, K)))
    rng = np.random.default_rng(seed)
    phi = np.zeros((d + 1) * K)
    zero = np.zeros_like(phi)
    for _ in range(require_int("meta_iters", meta_iters)):
        Xt, Y = prepared[int(rng.integers(len(prepared)))]
        w = phi.copy()
        for _ in range(require_int("inner_steps", inner_steps)):
            w -= inner_lr * _mlogit_obj(w, Xt, Y, K, 0.0, zero)[1]
        phi += meta_lr * (w - phi)
    return {"init": phi, "n_classes": K}


def adapt_from_init(init: ArrayLike, X: ArrayLike, y: ArrayLike, n_classes: int = 3, *, steps: int = 20, lr: float = 0.5) -> NDArray:
    """k gradient steps from an initialisation (few-shot adaptation)."""
    Xm = as_matrix(X)
    K = require_int("n_classes", n_classes, 2)
    Xt = np.column_stack([np.ones(Xm.shape[0]), Xm])
    Y = one_hot(as_labels(y, K), K)
    w = as_vector(init).copy()
    for _ in range(require_int("steps", steps, 0)):
        w -= lr * _mlogit_obj(w, Xt, Y, K, 0.0, np.zeros_like(w))[1]
    return w
