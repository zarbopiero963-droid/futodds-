# E08 · Slot 8 Skellam, stabilità numerica

K=X−Y, X e Y Poisson indipendenti di medie μ₁, μ₂, in conteggi attesi
non negativi. E[K]=μ₁−μ₂ e Var[K]=μ₁+μ₂. Per μ₁, μ₂ positivi,
P(K=k)=∑ⱼP(X=j+k)P(Y=j), sugli indici possibili. Il segno di k
si inverte scambiando i tassi. Un tasso zero riduce al Poisson con
segno appropriato; tassi entrambi zero concentrano la massa in k=0.

La formula di Bessel non scalata dava NaN in due casi finiti riprodotti
((1000,1000), k=0 e (900,100), k=800), per overflow/underflow intermedi.
Il ramo positivo usa ora [SciPy Skellam](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.skellam.html)
della versione fissata dal lock. Se l'implementazione non restituisce
un numero finito su input altrimenti ammissibili, si segnala
esplicitamente la mancata convergenza. I conteggi frazionari non vengono
arrotondati; gli input mancanti restano distinti dai conteggi zero.
Fonte: [Skellam (1946)](https://doi.org/10.2307/2981372).

Riferimento indipendente: convoluzione Decimal di due serie Poisson
a 100 cifre. Controllo di massa omessa <1e−55 sui range prescritti.
Tolleranze delle celle: relativa 2e−10 e assoluta 1e−45 per casi
selezionati. Valori esempio: P₁₀₀₀,₁₀₀₀(0)≈0,0089211783;
P₉₀₀,₁₀₀(800)≈0,0126155569. Controllo separato di massa, media e
varianza su k=500…1100 per (900,100). Quest'evidenza non garantisce
precisione in tutti i tassi IEEE, né calibrazione, previsioni,
timestamp dei dati o applicazione LIVE. Un caso esplicito di coda positiva sottile usa soltanto
tolleranza relativa, senza soglia assoluta che mascheri l'underflow.
