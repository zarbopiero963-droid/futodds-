# E08 · Copule di Clayton, Gumbel e coefficienti di coda

Gli argomenti u,v sono probabilità marginali in [0,1]; theta è
adimensionale. Clayton richiede theta > 0, Gumbel theta ≥ 1.

* **189**: C(u,v) = (u^(-theta) + v^(-theta) - 1)^(-1/theta).
  M = max(-log u, -log v), m = min(-log u, -log v). Dopo
  fattorizzazione, C = min(u,v) exp(-log1p(exp(-theta(M-m))
  (-expm1(-theta m))) / theta). Usa il prodotto indipendente nel
  limite theta ≤ 1e-22: la correzione di primo ordine del log
  è theta log(u) log(v), sotto la precisione della macchina per
  input float64 positivi nell'intervallo. Non si dichiara
  arrotondamento esatto sull'intero dominio.
* **190**: C(u,v) = exp(-(((-log u)^theta + (-log v)^theta)^(1/theta))).
  Calcola la norma dopo fattorizzazione per M e valuta
  C = min(u,v) exp(-M expm1(log1p(exp(theta log(m/M))) / theta)).
  A theta=1 il prodotto indipendente è esatto come formula;
  negli estremi non si sostituiscono probabilità positive con soglie.
* **191**: Clayton lambda_L = 2^(-1/theta), lambda_U = 0;
  Gumbel lambda_L = 0, lambda_U = 2 - 2^(1/theta), valutata con
  expm1; Gaussiana entrambe nulle per |rho| < 1 (assert del contratto,
  non un test empirico della distribuzione Gaussiana).

Ai bordi si mantengono le marginali, mentre valori non finiti
producono missing. L'oracolo Decimal usa le formule dirette con
100 cifre e controlla i casi piccoli, l'indipendenza, la simmetria
e il limite superiore di Fréchet, incluso un subnormale.
Tolleranza relativa 2e-13 per C, 2e-15 per i coefficienti;
i limiti teorici al bordo sono confrontati esattamente.

Fonti: [Clayton 1978](https://doi.org/10.1093/biomet/65.1.141),
[Gumbel 1960](https://doi.org/10.1080/01621459.1960.10483368).
Queste sono verifiche matematiche su input controllati. Non
qualificano il modello con margini di Poisson (187), la CDF gaussiana
(188), la stima dei parametri, il fit empirico, OOS o LIVE.
