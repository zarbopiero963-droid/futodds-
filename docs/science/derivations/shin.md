# Derivation — Shin inversion (slots 220, PB17)

Let $\pi_i=1/o_i$ be raw implied probabilities. The standard Shin inversion
(Shin 1993, as operationalised by Štrumbelj 2014 / Jullien–Salanié) solves
for $z\in[0,1)$ such that $\sum_i p_i=1$ with

$$
p_i=\frac{\sqrt{z^2+4(1-z)\pi_i^2/\beta}-z}{2(1-z)},\qquad \beta=\sum_j\pi_j.
$$

The denominator is $\sum_j\pi_j$, **not** $\sum_j\pi_j^2$.

`futodds.science.scoring.devig_shin` implements this formula (PL-16_MATH_FIXES).
$z$ is found by bisection so that $\sum_i p_i=1$. Overround $\approx 0$ falls
back to multiplicative de-vig $p_i=\pi_i/\sum_j\pi_j$. A same-sign bracket gap
returns `shin_fallback_multiplicative`. The multiplicative branch on the same
slots is independently verified.

On the book $(1.80, 3.60, 4.50)$ (overround $5.56\%$): multiplicative
$(0.5263, 0.2632, 0.2105)$; Shin $z\approx 0.0279$,
$(0.5343, 0.2602, 0.2055)$, matching an independent closed form and an
`mpmath` solver to $\le 10^{-12}$.

**Historical (pre-fix) defect:** an earlier implementation substituted
$\sum_j\pi_j^2$ for $\sum_j\pi_j$, which drove $z\to 1$ and yielded
$(0.7092, 0.1773, 0.1135)$ on the same book. That behaviour is **not**
current. See the live preamble of `AUDIT_FINDINGS_136_SLOTS.md` and
`SHIN_BENCHMARK_V2_DELTAS.md`.

**Literature (Crossref works API, 2026-11-30 CET, Europe/Rome UTC+1):**

- Shin, H. S. (1993), *The Economic Journal* 103(420): DOI `10.2307/2234240` (verified).
- Štrumbelj, E. (2014), *International Journal of Forecasting*: DOI `10.1016/j.ijforecast.2014.02.008` (verified).
- The consultant identifier `10.1016/j.ijforecast.2013.12.003` is **not** Štrumbelj 2014 (Crossref: Sestieri 2014 nowcasting comments) and is not recorded as a source.

Mathematical agreement is not predictive OOS certification.


*Updated 2026-11-30 Europe/Rome (UTC+1) for the PL-16 official-docs sync.*
