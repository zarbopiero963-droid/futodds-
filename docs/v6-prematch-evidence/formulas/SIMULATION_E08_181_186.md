# E08 · Monte Carlo per eventi di punteggio (181–186)

- **181**: due conteggi Poisson IID; la probabilità di ciascun evento
  (1X2, più di due gol, entrambi segnano) è la media dell'indicatore.
- **182**: coppie antitetiche per l'indicatore casa e variabile di
  controllo differenza gol, con media nota. La stima del coefficiente
  usa le stesse coppie: l'indipendenza statistica o assenza esatta di bias
  finito della stima aggiustata non è rivendicata.
- **183**: 100.000 estrazioni predefinite da una matrice non negativa.
  Normalizzazione scalata, errori Monte Carlo binomiali stimati e
  nessuna inferenza predittiva sui dati che hanno generato la matrice.
- **184**: inverse CDF per $U$ e $1-U$, unità di varianza = coppia
  e non singolo risultato. Per il generatore discreto a 53 bit vengono
  aggiustati solo 0 e 1, non tutta la coda. Nessuna garanzia di riduzione
  della varianza per funzioni di punteggio arbitrarie.
- **185**: shock comune con margini Poisson; in 1X2 la differenza di
  punteggio cancella lo shock, non nei totali o nel BTTS.
- **186**: Rao–Blackwell condizionato ai gol ospite; l'integrale
  $P(H>A\mid A)$ viene stimato dalle estrazioni di $A$.

[Glasserman, capitolo 4](https://doi.org/10.1007/978-0-387-21617-1)
per antitetiche, controllo e condizionamento. Gli oracoli sommano le
masse di Poisson in Decimal su griglia indipendente, con soglie
conservative per seme fisso e confronto deterministico dei casi
degeneri. Le estrazioni 100.000 verificano sostegno e normalizzazione,
non sono 100.000 partite reali. Nessun input temporale del provider,
training, uso LIVE o attestazione predittiva in questo lotto.
