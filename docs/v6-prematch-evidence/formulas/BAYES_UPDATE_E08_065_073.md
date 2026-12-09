# E08 · Aggiornamenti e distribuzioni Bayes (65–73)

- 65 e 72 riusano lo stesso aggiornamento coniugato e i quantili Gamma
  del 43; 66 riusa la stima pooled del 44; 68 riusa il mixture NB del 5.
  Quattro collegamenti a ID distinti, **non** ulteriori certificazioni.
  Lo slot 69 è LIVE_ONLY e fuori dalla scheda E08 PRE-MATCH: nessuna attivazione.
- 67: a ogni osservazione valida, shape $a$ ed exposure-adjusted rate $b$
  crescono additivamente, media $a/b$. Le coppie con NaN non aggiornano lo
  stato; valori infiniti, negativi o esposizione nulla sono rifiutati.
  Ogni prefisso ha riscontro Fraction separato. Non è un audit temporale.
- 70: pool geometrico con esponenti $1/(1+k)$ e $k/(1+k)$ sulle masse.
  Con $k=0$ rende il prior normalizzato senza modificare gli zeri;
  con $k>0$ conserva solo il supporto comune, rifiuta il supporto disgiunto
  e non inserisce un floor fittizio. Per $k$ grande tende alle masse di
  mercato condizionate al supporto comune, non alle masse complete
  se i supporti differiscono. Non è una likelihood calibrata, né prova
  che le quote fossero disponibili prima dell'evento.
- 71: diagnostica MoM con media pesata e varianza
  $within\approx\max(prior,10^{-6})/n$ sotto ipotesi Poisson, e residuo
  fra gruppi $tau^2$; $k$ è limitato secondo il contratto. Il riscontro
  verifica la formula, non una stima empiricamente ottima.
- 73: probabilità Gamma–Poisson **condizionate** a $0..max_k$ e
  rinormalizzate; non è una PMF integrale quando c'è coda.
  Parametri e massa devono essere finiti. Riferimento binomiale negativo
  tramite coefficienti esatti quando lo shape è intero; nessun esito OOS.

[Diaconis–Ylvisaker](https://www.cs.columbia.edu/~blei/fogm/2020F/readings/DiaconisYlvisaker1979.pdf) per coniugio e aggiornamenti;
[Bishop, capitolo 2](https://www.microsoft.com/en-us/research/wp-content/uploads/2006/01/Bishop-Pattern-Recognition-and-Machine-Learning-2006.pdf) per operazioni sulle distribuzioni.
I riferimenti sintetici non attestano training o calibrazione.
