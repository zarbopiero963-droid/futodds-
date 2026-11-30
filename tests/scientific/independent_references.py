"""Independent mathematical references for FUTODDS formula verification.

These implementations are written from textbook / published formulas and
from SciPy / NumPy primitives. They MUST NOT import futodds.science (or any
other module under test) so they cannot act as a circular oracle.
"""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import gammaln, ive, logsumexp
from scipy.stats import gamma as scipy_gamma
from scipy.stats import nbinom as scipy_nbinom
from scipy.stats import poisson as scipy_poisson
from scipy.stats import skellam as scipy_skellam


# ---------------------------------------------------------------------------
# Count distributions
# ---------------------------------------------------------------------------

def poisson_pmf(k: ArrayLike, lam: ArrayLike) -> NDArray[np.floating]:
    """P(K=k|λ) via scipy.stats.poisson (λ=0 => 1 at k=0)."""
    k_arr = np.asarray(k, dtype=float)
    lam_arr = np.asarray(lam, dtype=float)
    k_arr, lam_arr = np.broadcast_arrays(k_arr, lam_arr)
    out = np.full(k_arr.shape, np.nan, dtype=float)
    valid = np.isfinite(k_arr) & np.isfinite(lam_arr)
    if not np.any(valid):
        return out
    out[valid] = scipy_poisson.pmf(k_arr[valid], lam_arr[valid])
    return out


def poisson_pmf_manual(k: int, lam: float) -> float:
    """Closed-form Poisson PMF in log space: exp(-λ + k log λ - log Γ(k+1))."""
    if lam < 0 or k < 0:
        raise ValueError("k, λ must be >= 0")
    if lam == 0:
        return 1.0 if k == 0 else 0.0
    return float(math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1)))


def independent_poisson_matrix(lambda_home: float, lambda_away: float, max_goals: int, *, renormalize: bool = True):
    ks = np.arange(max_goals + 1)
    home = scipy_poisson.pmf(ks, lambda_home)
    away = scipy_poisson.pmf(ks, lambda_away)
    matrix = np.outer(home, away)
    tail = max(0.0, 1.0 - float(matrix.sum()))
    if renormalize:
        total = float(matrix.sum())
        matrix = matrix / total
    return matrix, tail


def dixon_coles_tau(i: int, j: int, lambda_home: float, lambda_away: float, rho: float) -> float:
    """Dixon & Coles (1997) low-score adjustment τ_ρ(i,j)."""
    if i == 0 and j == 0:
        return 1.0 - lambda_home * lambda_away * rho
    if i == 1 and j == 0:
        return 1.0 + lambda_away * rho
    if i == 0 and j == 1:
        return 1.0 + lambda_home * rho
    if i == 1 and j == 1:
        return 1.0 - rho
    return 1.0


def dixon_coles_matrix(lambda_home: float, lambda_away: float, rho: float, max_goals: int, *, renormalize: bool = True):
    base, _ = independent_poisson_matrix(lambda_home, lambda_away, max_goals, renormalize=False)
    matrix = np.empty_like(base)
    for i in range(max_goals + 1):
        for j in range(max_goals + 1):
            matrix[i, j] = base[i, j] * dixon_coles_tau(i, j, lambda_home, lambda_away, rho)
    tail = max(0.0, 1.0 - float(matrix.sum()))
    if renormalize:
        total = float(matrix.sum())
        matrix = matrix / total
    return matrix, tail


def bivariate_poisson_matrix(lambda_1: float, lambda_2: float, lambda_3: float, max_goals: int, *, renormalize: bool = True):
    """Karlis–Ntzoufras / standard trivariate-reduction bivariate Poisson.

    P(X=x, Y=y) = e^{-(λ1+λ2+λ3)} Σ_{k=0}^{min(x,y)} λ1^{x-k} λ2^{y-k} λ3^k / ((x-k)! (y-k)! k!)
    """
    n = max_goals + 1
    matrix = np.zeros((n, n), dtype=float)
    log_norm = -(lambda_1 + lambda_2 + lambda_3)
    for x in range(n):
        for y in range(n):
            terms = []
            for k in range(min(x, y) + 1):
                if lambda_1 == 0 and (x - k) > 0:
                    continue
                if lambda_2 == 0 and (y - k) > 0:
                    continue
                if lambda_3 == 0 and k > 0:
                    continue
                log_term = 0.0
                if (x - k) > 0:
                    log_term += (x - k) * math.log(lambda_1)
                if (y - k) > 0:
                    log_term += (y - k) * math.log(lambda_2)
                if k > 0:
                    log_term += k * math.log(lambda_3)
                log_term -= math.lgamma(x - k + 1) + math.lgamma(y - k + 1) + math.lgamma(k + 1)
                terms.append(log_term)
            if terms:
                matrix[x, y] = math.exp(log_norm + float(logsumexp(terms)))
    tail = max(0.0, 1.0 - float(matrix.sum()))
    if renormalize:
        total = float(matrix.sum())
        matrix = matrix / total
    return matrix, tail


def negative_binomial_pmf(k: ArrayLike, mu: ArrayLike, alpha: ArrayLike) -> NDArray[np.floating]:
    """NB2 / Gamma-Poisson mixture: Var = μ + α μ², r = 1/α.

    scipy.stats.nbinom(n=r, p=r/(r+μ)).
    α=0 reduces to Poisson(μ).
    """
    k_arr = np.asarray(k, dtype=float)
    mu_arr = np.asarray(mu, dtype=float)
    alpha_arr = np.asarray(alpha, dtype=float)
    k_arr, mu_arr, alpha_arr = np.broadcast_arrays(k_arr, mu_arr, alpha_arr)
    out = np.full(k_arr.shape, np.nan, dtype=float)
    poisson_mask = np.isfinite(alpha_arr) & (alpha_arr == 0) & np.isfinite(k_arr) & np.isfinite(mu_arr)
    nb_mask = np.isfinite(alpha_arr) & (alpha_arr > 0) & np.isfinite(k_arr) & np.isfinite(mu_arr)
    if np.any(poisson_mask):
        out[poisson_mask] = scipy_poisson.pmf(k_arr[poisson_mask], mu_arr[poisson_mask])
    if np.any(nb_mask):
        r = 1.0 / alpha_arr[nb_mask]
        mu_nb = mu_arr[nb_mask]
        p = r / (r + mu_nb)
        out[nb_mask] = scipy_nbinom.pmf(k_arr[nb_mask], r, p)
    return out


def zero_inflated_poisson_pmf(k: ArrayLike, lam: ArrayLike, pi: ArrayLike) -> NDArray[np.floating]:
    k_arr = np.asarray(k, dtype=float)
    lam_arr = np.asarray(lam, dtype=float)
    pi_arr = np.asarray(pi, dtype=float)
    k_arr, lam_arr, pi_arr = np.broadcast_arrays(k_arr, lam_arr, pi_arr)
    poiss = scipy_poisson.pmf(k_arr, lam_arr)
    is_zero = np.isclose(k_arr, 0.0, atol=1e-12)
    out = (1.0 - pi_arr) * poiss
    return np.where(is_zero, pi_arr + out, out)


def skellam_pmf(k: ArrayLike, mu1: ArrayLike, mu2: ArrayLike) -> NDArray[np.floating]:
    """Independent Skellam PMF. scipy.stats.skellam returns NaN when μ1=0 or μ2=0,
    so the reference uses the Poisson-edge / Bessel formula instead of SciPy there.
    """
    k_arr = np.asarray(k, dtype=float)
    mu1_arr = np.asarray(mu1, dtype=float)
    mu2_arr = np.asarray(mu2, dtype=float)
    k_arr, mu1_arr, mu2_arr = np.broadcast_arrays(k_arr, mu1_arr, mu2_arr)
    out = np.full(k_arr.shape, np.nan, dtype=float)
    it = np.nditer([k_arr, mu1_arr, mu2_arr, out], op_flags=[["readonly"], ["readonly"], ["readonly"], ["writeonly"]])
    for kk, a, b, o in it:
        if not (np.isfinite(kk) and np.isfinite(a) and np.isfinite(b)):
            o[...] = np.nan
            continue
        o[...] = skellam_pmf_bessel(int(np.round(kk)), float(a), float(b))
    return out


def skellam_pmf_bessel(k: int, mu1: float, mu2: float) -> float:
    """P(K=k)=e^{-(μ1+μ2)} (μ1/μ2)^{k/2} I_|k|(2√(μ1 μ2)) for μ1,μ2>0."""
    if mu1 == 0 and mu2 == 0:
        return 1.0 if k == 0 else 0.0
    if mu1 == 0:
        return float(scipy_poisson.pmf(-k, mu2)) if k <= 0 else 0.0
    if mu2 == 0:
        return float(scipy_poisson.pmf(k, mu1)) if k >= 0 else 0.0
    arg = 2.0 * math.sqrt(mu1 * mu2)
    # ive is the exponentially scaled Bessel I to improve stability
    bess = float(ive(abs(k), arg)) * math.exp(arg)
    ratio = math.exp(0.5 * k * (math.log(mu1) - math.log(mu2)))
    return bess * math.exp(-(mu1 + mu2)) * ratio


# ---------------------------------------------------------------------------
# Ratings, shrinkage, scoring, markets
# ---------------------------------------------------------------------------

def elo_expected(rating: float, opponent: float, home_advantage: float = 0.0, scale: float = 400.0) -> float:
    """Standard Elo: E = 1 / (1 + 10^{(R_opp - R - HA)/scale})."""
    return 1.0 / (1.0 + 10.0 ** ((opponent - rating - home_advantage) / scale))


def elo_update(rating: float, opponent: float, score: float, k: float, home_advantage: float = 0.0, scale: float = 400.0) -> float:
    expected = elo_expected(rating, opponent, home_advantage, scale)
    return rating + k * (score - expected)


def time_decay_weight(age: float, half_life: float) -> float:
    return math.exp(-math.log(2.0) * age / half_life)


def shrink_toward_prior(observed: float, n: float, prior: float, strength: float) -> float:
    """(n x + k μ) / (n + k); if n+k=0 return μ."""
    den = n + strength
    return prior if den <= 0 else (n * observed + strength * prior) / den


def gamma_poisson_posterior(goals: float, exposure: float, prior_shape: float, prior_rate: float) -> dict[str, float]:
    post_shape = prior_shape + goals
    post_rate = prior_rate + exposure
    mean = post_shape / post_rate
    var = post_shape / (post_rate ** 2)
    lo = float(scipy_gamma.ppf(0.025, a=post_shape, scale=1.0 / post_rate))
    hi = float(scipy_gamma.ppf(0.975, a=post_shape, scale=1.0 / post_rate))
    pred_var = mean + (mean * mean) / post_shape
    return {
        "posterior_shape": post_shape,
        "posterior_rate": post_rate,
        "posterior_mean": mean,
        "posterior_variance": var,
        "credible_low": lo,
        "credible_high": hi,
        "predictive_mean": mean,
        "predictive_variance": pred_var,
        "predictive_alpha": 1.0 / post_shape,
    }


def brier_binary(p: float, y: float) -> float:
    """Modern binary Brier (p-y)^2. Original Brier 1950 two-class score is 2(p-y)^2."""
    return (p - y) ** 2


def brier_multiclass(p: ArrayLike, outcome: int) -> float:
    p_arr = np.asarray(p, dtype=float)
    y = np.zeros_like(p_arr)
    y[outcome] = 1.0
    return float(np.sum((p_arr - y) ** 2))


def log_loss_binary(p: float, y: int, eps: float = 1e-15) -> float:
    p_true = p if y == 1 else 1.0 - p
    p_true = min(1.0, max(eps, p_true))
    return -math.log(p_true)


def log_loss_multiclass(p: ArrayLike, outcome: int, eps: float = 1e-15) -> float:
    p_arr = np.asarray(p, dtype=float)
    return -math.log(min(1.0, max(eps, float(p_arr[outcome]))))


def ranked_probability_score(p: ArrayLike, outcome: int) -> float:
    q = np.asarray(p, dtype=float)
    q = q / q.sum()
    y = np.zeros_like(q)
    y[outcome] = 1.0
    fp = np.cumsum(q)[:-1]
    fy = np.cumsum(y)[:-1]
    return float(np.sum((fp - fy) ** 2) / (q.size - 1))


def crps_integer(p: ArrayLike, outcome: int) -> float:
    """Σ_x (F(x) − 1{y ≤ x})² for support 0..K."""
    p_arr = np.asarray(p, dtype=float)
    cdf = np.cumsum(p_arr)
    xs = np.arange(p_arr.size)
    h = (xs >= outcome).astype(float)
    return float(np.sum((cdf - h) ** 2))


def expected_calibration_error(p: ArrayLike, y: ArrayLike, n_bins: int = 10) -> float:
    p_arr = np.asarray(p, dtype=float).ravel()
    y_arr = np.asarray(y, dtype=float).ravel()
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    n = p_arr.size
    ece = 0.0
    for i in range(n_bins):
        left, right = edges[i], edges[i + 1]
        if i == n_bins - 1:
            sel = (p_arr >= left) & (p_arr <= right)
        else:
            sel = (p_arr >= left) & (p_arr < right)
        if not np.any(sel):
            continue
        ece += (int(sel.sum()) / n) * abs(float(y_arr[sel].mean()) - float(p_arr[sel].mean()))
    return float(ece)


def overround(odds: ArrayLike) -> float:
    o = np.asarray(odds, dtype=float)
    return float((1.0 / o).sum() - 1.0)


def implied_probabilities(odds: ArrayLike) -> NDArray[np.floating]:
    return 1.0 / np.asarray(odds, dtype=float)


def devig_multiplicative(odds: ArrayLike) -> NDArray[np.floating]:
    raw = implied_probabilities(odds)
    return raw / raw.sum()


def fair_odds(probability: float) -> float:
    return 1.0 / probability


def kelly_fraction(probability: float, decimal_odds: float, fraction: float = 1.0) -> float:
    b = decimal_odds - 1.0
    edge = probability - (1.0 - probability) / b
    return max(0.0, fraction * edge)


def expected_points(p_home: float, p_draw: float, p_away: float) -> tuple[float, float]:
    s = p_home + p_draw + p_away
    ph, pd, pa = p_home / s, p_draw / s, p_away / s
    return 3.0 * ph + pd, 3.0 * pa + pd


def shannon_entropy(probabilities: ArrayLike, base: float = math.e) -> float:
    p = np.asarray(probabilities, dtype=float)
    p = np.clip(p, 0.0, None)
    total = float(p[np.isfinite(p)].sum())
    q = p[np.isfinite(p)] / total
    q = q[q > 0]
    return float(-np.sum(q * (np.log(q) / math.log(base))))


def normalize_distribution(mass: ArrayLike) -> tuple[NDArray[np.floating], float]:
    arr = np.asarray(mass, dtype=float)
    discarded = float(np.abs(arr[arr < 0].sum())) if np.any(arr < 0) else 0.0
    arr = np.clip(arr, 0.0, None)
    return arr / float(np.nansum(arr)), discarded


def conditional_probability(prob_a_and_b: float, prob_b: float) -> float:
    return prob_a_and_b / prob_b


def expected_goals(attack_home, defence_away, attack_away, defence_home, home_advantage):
    return attack_home * defence_away * home_advantage, attack_away * defence_home


def platt_sigmoid(scores: ArrayLike, intercept: float, slope: float) -> NDArray[np.floating]:
    s = np.asarray(scores, dtype=float)
    eta = np.clip(intercept + slope * s, -30, 30)
    return 1.0 / (1.0 + np.exp(-eta))


def softmax_temperature(logits: ArrayLike, temperature: float) -> NDArray[np.floating]:
    z = np.asarray(logits, dtype=float) / temperature
    if z.ndim == 1:
        z = z.reshape(1, -1)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def fisher_pearson_g1_biased(x: ArrayLike) -> float:
    """Moment coefficient of skewness m3 / m2^{3/2} with 1/n central moments."""
    arr = np.asarray(x, dtype=float)
    arr = arr[np.isfinite(arr)]
    m = arr.mean()
    m2 = np.mean((arr - m) ** 2)
    m3 = np.mean((arr - m) ** 3)
    return float(m3 / (m2 ** 1.5))


def fisher_pearson_g1_bias_corrected(x: ArrayLike) -> float:
    """Bias-corrected Fisher-Pearson G1 = [√(n(n-1))/(n-2)] * g1."""
    arr = np.asarray(x, dtype=float)
    arr = arr[np.isfinite(arr)]
    n = arr.size
    g1 = fisher_pearson_g1_biased(arr)
    return float((math.sqrt(n * (n - 1)) / (n - 2)) * g1)


def excess_kurtosis_biased(x: ArrayLike) -> float:
    """m4 / m2² - 3 with 1/n central moments (Fisher excess, biased)."""
    arr = np.asarray(x, dtype=float)
    arr = arr[np.isfinite(arr)]
    m = arr.mean()
    m2 = np.mean((arr - m) ** 2)
    m4 = np.mean((arr - m) ** 4)
    return float(m4 / (m2 ** 2) - 3.0)


def pav_isotonic(p: ArrayLike, y: ArrayLike) -> tuple[NDArray[np.floating], NDArray[np.floating]]:
    """Pool Adjacent Violators: monotone non-decreasing fit of y on sorted p."""
    s = np.asarray(p, dtype=float)
    yy = np.asarray(y, dtype=float)
    order = np.argsort(s, kind="mergesort")
    x_sorted = s[order]
    y_sorted = yy[order]
    starts = [0]
    block_sum = [float(y_sorted[0])]
    block_n = [1]
    for i in range(1, y_sorted.size):
        starts.append(i)
        block_sum.append(float(y_sorted[i]))
        block_n.append(1)
        while len(starts) >= 2:
            m2 = block_sum[-1] / block_n[-1]
            m1 = block_sum[-2] / block_n[-2]
            if m1 <= m2 + 1e-15:
                break
            block_sum[-2] += block_sum[-1]
            block_n[-2] += block_n[-1]
            starts.pop()
            block_sum.pop()
            block_n.pop()
    fitted = np.empty_like(y_sorted)
    ends = starts[1:] + [y_sorted.size]
    for a, b, sm, n in zip(starts, ends, block_sum, block_n):
        fitted[a:b] = sm / n
    return x_sorted, fitted


# Score-matrix market identities from an arbitrary joint P(H=i,A=j)

def one_x_two(matrix: NDArray[np.floating]) -> dict[str, float]:
    h, a = np.indices(matrix.shape)
    return {
        "home": float(matrix[h > a].sum()),
        "draw": float(matrix[h == a].sum()),
        "away": float(matrix[h < a].sum()),
    }


def over_under(matrix: NDArray[np.floating], line: float) -> dict[str, float]:
    h, a = np.indices(matrix.shape)
    totals = h + a
    return {
        "over": float(matrix[totals > line].sum()),
        "under": float(matrix[totals < line].sum()),
        "push": float(matrix[totals == line].sum()),
    }


def btts(matrix: NDArray[np.floating]) -> dict[str, float]:
    h, a = np.indices(matrix.shape)
    yes = float(matrix[(h > 0) & (a > 0)].sum())
    return {"yes": yes, "no": 1.0 - yes}


def clean_sheet(matrix: NDArray[np.floating]) -> dict[str, float]:
    return {"home": float(matrix[:, 0].sum()), "away": float(matrix[0, :].sum())}


def goal_count_distribution(matrix: NDArray[np.floating]) -> dict[int, float]:
    h, a = np.indices(matrix.shape)
    totals = h + a
    out = {}
    for t in range(0, (matrix.shape[0] - 1) * 2 + 1):
        out[t] = float(matrix[totals == t].sum())
    return out


def goal_difference_distribution(matrix: NDArray[np.floating]) -> dict[int, float]:
    h, a = np.indices(matrix.shape)
    diff = h - a
    out = {}
    max_g = matrix.shape[0] - 1
    for d in range(-max_g, max_g + 1):
        out[d] = float(matrix[diff == d].sum())
    return out


def asian_single(matrix: NDArray[np.floating], line: float, side: str = "home") -> dict[str, float]:
    h, a = np.indices(matrix.shape)
    raw = (h - a) if side == "home" else (a - h)
    margin = raw + line
    win = float(matrix[margin > 1e-12].sum())
    loss = float(matrix[margin < -1e-12].sum())
    push = float(matrix[np.abs(margin) <= 1e-12].sum())
    return {"win": win, "loss": loss, "push": push, "expected_payoff": win - loss}


def shin_probabilities(odds: ArrayLike, *, tol: float = 1e-12, max_iter: int = 100) -> tuple[NDArray[np.floating], float]:
    """Shin (1993) inversion as operationalised by Štrumbelj (2014).

    p_i = (sqrt(z^2 + 4(1-z) π_i^2 / Σ_j π_j) - z) / (2(1-z)),  Σ p_i = 1,
    where π_i = 1/odds_i. The denominator is the sum of raw implied
    probabilities, NOT the sum of squares. (A sum-of-squares variant is a
    documented discrepancy in the code under test and must not be copied here.)
    """
    pi = implied_probabilities(odds)
    total = float(pi.sum())
    ov = total - 1.0
    if ov <= tol:
        return pi / total, 0.0

    def _p(z: float) -> NDArray[np.floating]:
        disc = z * z + 4.0 * (1.0 - z) * (pi ** 2) / total
        return (np.sqrt(np.maximum(disc, 0.0)) - z) / (2.0 * (1.0 - z))

    def _gap(z: float) -> float:
        return float(_p(z).sum() - 1.0)

    lo, hi = 0.0, 1.0 - 1e-12
    glo, ghi = _gap(lo), _gap(hi)
    if glo == 0:
        z = lo
    elif glo * ghi > 0:
        return pi / total, float("nan")
    else:
        z = lo
        for _ in range(max_iter):
            mid = 0.5 * (lo + hi)
            gmid = _gap(mid)
            if abs(gmid) < tol:
                z = mid
                break
            if glo * gmid <= 0:
                hi, ghi = mid, gmid
            else:
                lo, glo = mid, gmid
            z = mid
    probs = _p(z)
    return probs / float(probs.sum()), z


def power_devig_n(odds: ArrayLike, *, tol: float = 1e-12, max_iter: int = 100) -> tuple[NDArray[np.floating], float]:
    """Find n>0 such that Σ π_i^{1/n} = 1, then p_i = π_i^{1/n}."""
    pi = implied_probabilities(odds)
    total = float(pi.sum())
    ov = total - 1.0
    if ov <= tol:
        return pi / total, 1.0
    log_pi = np.log(np.clip(pi, 1e-15, None))

    def _sum(n: float) -> float:
        return float(np.exp(log_pi / n).sum() - 1.0)

    lo, hi = 1e-6, 1.0
    if _sum(lo) * _sum(hi) > 0:
        for _ in range(60):
            hi *= 1.5
            if _sum(lo) * _sum(hi) <= 0 or hi > 1e6:
                break
    if _sum(lo) * _sum(hi) > 0:
        return pi / total, 1.0
    n_hat = hi
    glo = _sum(lo)
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        g = _sum(mid)
        if abs(g) < tol:
            n_hat = mid
            break
        if glo * g <= 0:
            hi = mid
        else:
            lo, glo = mid, g
        n_hat = mid
    raw = np.exp(log_pi / n_hat)
    return raw / float(raw.sum()), float(n_hat)



def excess_kurtosis_bias_corrected(x: ArrayLike) -> float:
    """Bias-corrected Fisher excess kurtosis, matching scipy.stats.kurtosis(bias=False).

    G2 = ((n-1)/((n-2)(n-3))) * ((n+1) g2 + 6), where g2 = m4/m2² - 3.
    """
    arr = np.asarray(x, dtype=float)
    arr = arr[np.isfinite(arr)]
    n = arr.size
    g2 = excess_kurtosis_biased(arr)
    return float(((n - 1) / ((n - 2) * (n - 3))) * ((n + 1) * g2 + 6.0))


def shin_jullien_salanie_probabilities(
    implied: ArrayLike, z: float
) -> NDArray[np.floating]:
    """Closed-form Shin inversion given the insider parameter z.

    p_i = (sqrt(z² + 4(1-z) π_i² / β) - z) / (2(1-z)),  β = Σ_j π_j.

    This is the Jullien–Salanié / Štrumbelj closed form: probabilities are
    explicit in (π, z); z itself is defined implicitly by Σ p_i = 1.
    """
    pi = np.asarray(implied, dtype=float)
    beta = float(pi.sum())
    if abs(1.0 - z) < 1e-18:
        raise ValueError("Shin z approached 1")
    disc = z * z + 4.0 * (1.0 - z) * (pi ** 2) / beta
    return (np.sqrt(np.maximum(disc, 0.0)) - z) / (2.0 * (1.0 - z))


def shin_sum_gap(implied: ArrayLike, z: float) -> float:
    """Implicit equation residual: Σ p_i(z) - 1."""
    return float(shin_jullien_salanie_probabilities(implied, z).sum() - 1.0)


def shin_probabilities_mpmath(
    odds: ArrayLike, *, dps: int = 50, tol: float = 1e-30
) -> tuple[NDArray[np.floating], float]:
    """Independent high-precision Shin solver using mpmath (not NumPy bisection).

    Solves Σ_i p_i(z) = 1 with mpmath.findroot, then evaluates the
    Jullien–Salanié closed form at that z. Does not call futodds.
    """
    import mpmath as mp

    pi = implied_probabilities(odds)
    total = float(pi.sum())
    if total - 1.0 <= 1e-15:
        return pi / total, 0.0

    mp.mp.dps = dps
    pi_m = [mp.mpf(float(x)) for x in pi]
    beta = sum(pi_m)

    def gap(z):
        s = mp.mpf(0)
        one = mp.mpf(1)
        for p in pi_m:
            disc = z * z + 4 * (one - z) * (p * p) / beta
            s += (mp.sqrt(disc) - z) / (2 * (one - z))
        return s - 1

    # Bracket a root in (0, 1). findroot uses a secant/muller solver;
    # start from a mid-interval guess informed by the overround.
    z0 = mp.mpf(min(0.5, max(1e-8, float(total - 1.0))))
    z_hat = mp.findroot(gap, z0)
    z_f = float(z_hat)
    p = shin_jullien_salanie_probabilities(pi, z_f)
    return p / float(p.sum()), z_f
