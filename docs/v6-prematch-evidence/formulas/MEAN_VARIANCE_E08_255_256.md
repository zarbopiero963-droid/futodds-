# E08 · Minimi sintetici di varianza 255–256

Input: vettore dei rendimenti attesi μ, matrice di covarianza Σ e,
per 255, rendimento obiettivo r. Si richiede una matrice finita,
simmetrica nella scala normalizzata e definita positiva; si rifiuta il
dominio non qualificato o troppo mal condizionato. Non è un sistema che
seleziona asset, conti od operazioni reali.

* **255.** Minimo di wᵀΣw con 1ᵀw=1 e μᵀw=r. Poste A=[1, μ] e
  b=[1,r], la soluzione nell'interno del dominio è
  w=Σ⁻¹A(AᵀΣ⁻¹A)⁻¹b. Il codice esegue sistemi lineari (non inverse
  esplicite), scala Σ e centra/riscala la seconda equazione. Il
  residuo della seconda equazione viene verificato in queste
  coordinate; il rendimento effettivo e il residuo originale sono
  riportati separatamente. Il flag long-only controlla anche
  r∈[min μ,max μ].
* **256.** Con solo vincolo di somma, la soluzione SPD è
  w=Σ⁻¹1/(1ᵀΣ⁻¹1). Scala e verifica la somma unitaria; la varianza
  finale è finita e non negativa. Matrici singolari non sono incluse
  in questo contratto.
* **Proiezione:** per il caso senza shorts la procedura di clipping e
  rinormalizzazione è una **euristica**, non il QP long-only. Può non
  raggiungere r, anche con μ molto ravvicinati. Non qualifica una
  frontiera vincolata né un'allocazione reale.

Oracoli distinti: riduzione dei vincoli a variabile unica e
completamento del quadrato su tre asset, derivata scalare su due,
residui e proiezioni razionali, covarianze invalide e tre scale.
Riferimento teorico: [Markowitz (1952)](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x).
Nessuna pretesa di qualità della covarianza stimata, rischio reale o OOS.
