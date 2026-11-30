# Derivation — bivariate Poisson (slot 4)

Let $X_1,X_2,X_3$ be independent Poisson random variables with rates
$\lambda_1,\lambda_2,\lambda_3\ge 0$. Then $H=X_1+X_3$, $A=X_2+X_3$ follow a
bivariate Poisson (Karlis and Ntzoufras 2003, DOI `10.1111/1467-9884.00366`):

$$
P(H=x,A=y)=\mathrm{e}^{-(\lambda_1+\lambda_2+\lambda_3)}
\sum_{k=0}^{\min(x,y)}
\frac{\lambda_1^{x-k}\lambda_2^{y-k}\lambda_3^k}{(x-k)!(y-k)!k!}.
$$

Marginals are Poisson($\lambda_1+\lambda_3$) and Poisson($\lambda_2+\lambda_3$),
and $\mathrm{Cov}(H,A)=\lambda_3$. For $\lambda_3=0$ the law factorises.
Finite score grids omit a tail; that tail is not a formula error.


*Written 2026-11-30 Europe/Rome (UTC+1) for PL-16_BATCH1.*
