# Derivation — Poisson PMF (slot 1)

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


*Written 2026-11-30 Europe/Rome (UTC+1) for PL-16_BATCH1.*
