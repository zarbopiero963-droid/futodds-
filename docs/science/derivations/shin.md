# Derivation — Shin inversion (slots 220, PB17) and the recorded discrepancy

Let $\pi_i=1/o_i$ be raw implied probabilities. The standard Shin inversion
solves for $z\in[0,1)$ such that $\sum_i p_i=1$ with

$$
p_i=\frac{\sqrt{z^2+4(1-z)\pi_i^2/\sum_j\pi_j}-z}{2(1-z)}.
$$

The FUTODDS implementation substitutes $\sum_j\pi_j^2$ for $\sum_j\pi_j$,
which drives $z$ to the boundary and yields probabilities that do not match
this formula (see `AUDIT_FINDINGS_136_SLOTS.md`). Multiplicative de-vig
$p_i=\pi_i/\sum_j\pi_j$ on the same slots is independently verified.


*Written 2026-11-30 Europe/Rome (UTC+1) for PL-16_BATCH1.*
