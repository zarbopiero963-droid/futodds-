# Slot 5 · Binomiale negativa Gamma–Poisson: stabilità del PMF

Fonte: [Confidence Intervals for Negative Binomial Random Variables of
High Dispersion](https://doi.org/10.2202/1557-4679.1164), eq. 1,
parametrizzata con μ media e α dispersione (forma r = 1/α).

Per μ ≥ 0, α ≥ 0, k intero non negativo, la varianza è μ + α μ².
A μ = 0 tutta la massa è su k = 0; a α = 0 esattamente il limite
Poisson(μ). Per α > 0, il rapporto tra probabilità consecutive è
P(k+1)/P(k) = [(r+k)/(k+1)] × μ/(r+μ) e P(0) = [r/(r+μ)]^r.
L'oracolo parte da P(0) e usa questo rapporto con 400 cifre.

Versione implementativa 1.1: sui conteggi fino a 256 si cancellano
algebricamente i fattori α prima di valutare il coefficiente. In log-spazio
la PMF è la somma di log(1+jα), j = 0…k−1, + k × [log μ − log(1+αμ)],
− log(k!) − log(1+αμ)/α. Il termine finale tende a −μ e viene
valutato al limite soltanto sotto la risoluzione relativa binary64.
Si evita così sia la sottrazione di termini gamma quasi uguali sia
l'overflow di 1/α per dispersioni subnormali.

Difetto riprodotto nella versione precedente: con μ=2, α=10⁻¹⁰⁰
la massa a zero diventava 1 invece di circa 0,135335, e con α=10⁻³¹⁰
comparivano NaN. Le prove includono tali casi, la massa e la varianza.
Il percorso generale per conteggi >256 è invariato e non certificato
da queste prove. Nessuna promozione predittiva o operativa.
