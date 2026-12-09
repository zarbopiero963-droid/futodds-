# E08 · Identità matematiche di allocazione 251–254

Sono casi sintetici offline, non decisioni di esposizione o consigli.
Nessuna chiamata a provider, conto, wallet o funzionalità esecutiva.
[I risultati teorici di Kelly (1956)](https://doi.org/10.1002/j.1538-7305.1956.tb03809.x)
forniscono il contesto per 251–253; 254 è la proiezione su un intervallo.

* **251**, dato p in [0,1] e d>1, l'ottimo non negativo della
  crescita attesa g(f)=p log(1+(d−1)f)+(1−p)log(1−f) è
  f*=max(0,(p d−1)/(d−1)). Vicino al pareggio si calcola
  il segno con razionali esatti sui float in ingresso.
* **252** usa f=κ f*, 0<κ≤1, e restituisce anche g.
  Quando gli argomenti sono piccoli si separa il termine lineare
  (p d−1) f, conservando il resto quadratico di log(1+x).
  A p=1 e f=1 il limite è log d; per p<1 tale allocazione non ha
  crescita finita. Nessuna crescita positiva è pretesa a f*=0.
* **253** usa κ=1/4; 7/16 è un limite di piccolo vantaggio
  con quota fissata, non un'identità del rapporto finito.
* **254** restituisce la mediana fra minimo non negativo, input e
  massimo. Questa è una proiezione di numeri, non un limite validato
  per un conto o un portafoglio.

Oracoli distinti: ottimo razionale sui float binari, valutazione delle
formule dirette con Decimal a 115 cifre (anche intorno alla quota
di pareggio e a p=1), mediana come riferimento della proiezione.
I riferimenti non provano calibratura delle probabilità, validità
delle assunzioni sugli eventi o prestazioni del mondo reale.
