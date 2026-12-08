# E08 · Medie di lega, shrinkage e forma (48–56)

- **48**: media aritmetica dei valori finiti della coorte fornita,
  $\bar x=\sum x_i/n$. Coorte assente → NaN; fallback razionale quando
  la somma float trabocca. Non stima da sé la forza di un campionato o un
  contesto interlega. [Definizione NIST](https://itl.nist.gov/div898/handbook/eda/section3/eda351.htm).
- **49**: shrinkage generico $\frac{nx+k\mu}{n+k}$, con pesi finiti non
  negativi e unità uguali per $x,\mu$. Se $n=0$, restituisce il prior,
  anche con entrambi i pesi nulli; se solo $k=0$, restituisce $x$.
  Un termine inattivo non può contaminare il risultato; termini attivi
  non finiti sono errori. Riferimento sul principio di coniugio:
  [Diaconis–Ylvisaker](https://www.cs.columbia.edu/~blei/fogm/2020F/readings/DiaconisYlvisaker1979.pdf).
  Non attesta selezione o stima del prior, né strategie di promozione.
- **50–51**: stessa media relativa con emivita di 40:
  $\frac{\sum_i x_i2^{-a_i/h}}{\sum_i2^{-a_i/h}}$. Età ed emivita
  hanno la stessa unità. Tre controlli Decimal nuovi condivisi fra
  50 e 51, senza duplicare le misure di 40.
- **52–54**: finestre 3, 5, 10. Senza età, media delle ultime
  osservazioni finite nell'ordine più vecchia → più recente. Con età:
  finestre sulle età minori con ordine stabile nei pareggi, poi media
  con emivita. L'età negativa o infinita fallisce anche se il valore
  è mancante; non basta che un record non entri nella finestra.
- **55–56**: stesso algoritmo su serie casa/trasferta prefiltrate.
  L'oracolo esercita i due sottoinsiemi e l'ordinamento; la funzione
  non verifica da sé l'etichetta della squadra o del luogo.

## Evidenza ed esclusioni

Riferimenti separati con Decimal (1000 cifre per media e shrinkage,
65 cifre per emivita) e finestre nominate. Controlli di errori,
broadcast, round-off e casi di valori subnormali mirati; non promessa
di precisione uniforme su ogni float e non certificazione operativa.

La prova privata facoltativa riproducibile con
«scripts/e08_league_form_real_qa.py» accetta solo PL-10 con SHA verificato.
645 partite storiche Serie A, 25 squadre, 1.290 apparizioni, 1.265
con storico generale, 1.240 anche con storico della stessa sede. Errori
assoluti massimi 8,89×10⁻¹⁶, media lega coincidente. Alterando tutti gli
esiti dalla data di spartizione in avanti, 623 apparizioni fino alla
data stessa conservano gli esiti delle verifiche. La finestra usa la
data sorgente e rifiuta l'aggiornamento intragiornata; non prova il
momento in cui il provider rese disponibili i risultati. Zero training
del motore, previsioni, calibrazione, attestazioni OOS o LIVE operativo.
