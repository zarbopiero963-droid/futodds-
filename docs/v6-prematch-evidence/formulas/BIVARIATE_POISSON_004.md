# Slot 4 · Bivariate Poisson · v1.0

- Roadmap: RM-PR-20 (implementazione), RM-PR-39 (validazione predittiva).
- Fonte: Karlis e Ntzoufras (2003), *Analysis of sports data by using
  bivariate Poisson models*, DOI [10.1111/1467-9884.00366](https://doi.org/10.1111/1467-9884.00366).
- H = X1 + X3, A = X2 + X3, con Xi indipendenti e Poisson di media λi.
  Le medie marginali sono λ1 + λ3 e λ2 + λ3; la covarianza è λ3.
  Non rappresenta la dipendenza negativa o inflazione diagonale.
- Condizioni: λi finiti non negativi, conteggi interi non negativi.
  In griglia [0,K]² la massa fuori griglia è esplicita. La modalità
  rinormalizzata è la distribuzione **condizionata** a entrambi i punteggi
  entro K, non la distribuzione di tutti gli esiti.
- Oracolo: ricorrenza Poisson a 75 cifre per ciascun latente e enumerazione
  esplicita delle triple; nessuna chiamata alla funzione sotto test. Si
  confrontano singole celle, coda, simmetria, momenti e casi degeneri:
  rtol ≤ 6e-13 per le celle, atol 2e-17; coda atol 3e-14, per cancellazione
  numerica in 1 − massa; momenti atol 4e-13 per somma floating-point.
- Esempio: λ1=1.2, λ2=0.7, λ3=0.3. P(0,0)=exp(-2.2);
  P(1,1)=exp(-2.2)·(1.2·0.7+0.3), prima di rinormalizzare.
- Evidenza sintetica matematica. Non attesta accuratezza, calibrazione,
  risultati fuori campione o superiorità rispetto a FUTODDS.
