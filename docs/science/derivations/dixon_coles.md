# Derivation — Dixon–Coles τ (slot 3)

Dixon and Coles (1997, DOI `10.1111/1467-9876.00065`) start from independent
Poisson scores and introduce a low-score adjustment $\tau_\rho(i,j)$ on the
$\{0,1\}\times\{0,1\}$ cells:

$$
\begin{aligned}
\tau(0,0)&=1-\lambda_H\lambda_A\rho,\\
\tau(1,0)&=1+\lambda_A\rho,\\
\tau(0,1)&=1+\lambda_H\rho,\\
\tau(1,1)&=1-\rho,\\
\tau(i,j)&=1\quad\text{otherwise.}
\end{aligned}
$$

Admissible $\rho$ keep every $\tau\ge 0$. For $\rho=0$ the model is independent
Poisson. The FUTODDS matrix matches an independent recode of this formula
(max abs error $\sim 10^{-18}$).


*Written 2026-11-30 Europe/Rome (UTC+1) for PL-16_BATCH1.*
