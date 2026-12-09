# E08 · Griglia dei punteggi, marginali e Top-N (18–23)

Gli atomi della griglia sono gli eventi disgiunti {(H=i,A=j)}.
La probabilità di un insieme finito di atomi è la somma delle celle
([MIT, Fundamentals of Probability](https://ocw.mit.edu/courses/6-436j-fundamentals-of-probability-fall-2018/f6a391ad22d454dea0903bb72eb58728_MIT6_436JF18_lec06.pdf)).
Le masse sono adimensionali. La funzione 18 seleziona il modello
Poisson indipendente, Dixon–Coles o Poisson bivariata e dichiara
la massa fuori griglia. Riferimenti delle componenti:
[Poisson](POISSON_001_002.md), [Dixon–Coles](DIXON_COLES_003.md),
[bivariata](BIVARIATE_POISSON_004.md).

- **19:** una griglia condizionata alla finestra somma a uno. La modalità
  esplicita non rinormalizzata conserva le masse assolute in griglia:
  somma in griglia + tail = 1. Il vecchio costruttore normalizzava anche
  con il flag falso, quindi il risultato esatto poteva totalizzare
  **1 + tail**. Ora rifiuta input non finiti, negatività complessiva
  oltre 1e−12 e massa raw/tail incoerente (assoluta 1e−10). Nei mercati
  raw il complemento BTTS e 1X2 coprono gli atomi rappresentati, non
  assegnano la coda ignota.
- **20:** P(T=t) è la somma sulle celle con i+j=t; **21:** P(D=d)
  è la somma con i−j=d. Senza condizionamento sono somme in griglia.
- **22:** correct score restituisce la cella per due indici interi
  entrambi presenti, oppure l'intera griglia. Una cella marcata
  `in_grid=False` è un placeholder non modellato, non attesta che
  il risultato sia impossibile. La chiave `other` espone la coda
  soltanto in modalità raw; lì non si somma a una griglia condizionata.
  DNB è invece condizionata ai soli atomi non pareggio rappresentati.
  Un output parziale raw non è una probabilità di mercato completa.
- **23:** mantiene i 28 esiti esistenti (25 punteggi 0–4 e tre categorie
  aggregate per segno fuori dalla sotto-griglia), condizionati alla griglia
  del modello. Il nuovo argomento opzionale Top-N ordina per massa,
  mantenendo l'ordine documentato per i pareggi esatti di valore. Non
  rinormalizza i selezionati e non assegna la coda fuori dalla griglia
  del modello a categorie di esito.

Esempio: nella griglia raw con P(0,0)=1/4 e P(1,0)=1/4, il totale
1 così come la differenza +1 valgono 1/4, la coda è 1/2.
Oracoli distinti: Decimal per le tre famiglie di punteggi e i 28 esiti;
enumerazione di atomi replicati per la proiezione; ordinamento per
massa ad alta precisione e caso di pareggio esatto. Casi dichiarati:
assoluta fino a 3e−15 (2e−15 per aggregazioni su atomi).
`scripts/e08_score_grid_real_qa.py`: 645 risultati Serie A dallo stesso
PL-10 hash-pinned, 625 in griglia 0–4, 20 di coda; le somme empiriche
delle celle, dei totali e delle differenze concordano. SHA del report
`d167324ec33e5393900bc83c52b837fd1899d6af68cdd6684d3e08f9fc22f1a7`.
Non si qualificano tassi pre-partita, calibratura o valori predittivi.
