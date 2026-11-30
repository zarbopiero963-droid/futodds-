# Derivation — Elo expected score and update (slots 36–37)

Elo (1978) defines the expected score of a rating $R$ against $R_{\mathrm{opp}}$
with optional home advantage $\mathrm{HA}$ and scale $400$ as

$$
E=\frac{1}{1+10^{(R_{\mathrm{opp}}-R-\mathrm{HA})/400}}.
$$

The linear update is $R'=R+K(S-E)$ with $S\in[0,1]$. A two-sided match update
with opposite home advantage is zero-sum in rating points. This is the original
two-way method. Any 1X2 draw-mass extension used elsewhere in the package is a
laboratory construct and is not attributed to Elo (1978).


*Written 2026-11-30 Europe/Rome (UTC+1) for PL-16_BATCH1.*
