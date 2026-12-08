# E08 · Elo e forza squadra (36–40)

- **36 · Elo Rating**: con differenza orientata (d=(R_A-R_H-H)/s),
  il punteggio atteso casa è (E_H=1/(1+10^d)). L'aggiornamento
  unilaterale è (R'_H=R_H+K(S_H-E_H)).
- **37 · Dynamic Elo**: la squadra ospite usa (S_A=1-S_H),
  il vantaggio (-H) ed (E_A=1-E_H). A (K) comune la somma
  dei rating si conserva in aritmetica esatta. Questo non è un modello
  autonomo per l'esito di pareggio: (E_H) è un punteggio atteso.
- **38 · Time-Decayed Elo**: con inattività (a), emivita (h) e
  media di riferimento `mean`, il rating è
  (M+(R-M)2^{-a/h}).
- **39 · Team Strength Model**: dati fattori positivi e finiti,
  (lambda_H=B A_H D_A H_g) e (lambda_A=B A_A D_H),
  con attacco (A), concessione (D), fattore casa (H_g) e livello
  gol (B). Il prodotto è qualificato per fattori forniti; la stima
  degli stessi è una parte distinta (11, 12, 17).
- **40 · Dynamic Team Strength**: media
  (sum_i x_i2^{-a_i/h}/sum_i2^{-a_i/h}). Negli input si scartano
  coppie non utilizzabili secondo il contratto esistente; un'età
  negativa (osservazione futura) o infinita è un errore, anche se il
  valore corrispondente manca. Nessuna coppia ammissibile restituisce NaN.

I numeri 36 e 37 condividono la stessa aspettativa; 38 e 40 la stessa
legge di emivita. Richiami: [Elo (1978)](https://books.google.com/books?id=MeWBAAAAMAAJ)
per il quadro di rating, [NBS Circular 476](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular476.pdf#page=7)
per l'identità di decadimento esponenziale (qui applicata per scelta del
laboratorio) e [Maher (1982)](https://doi.org/10.1111/j.1467-9574.1982.tb00782.x)
come motivazione del prodotto attacco/difesa. Nessuna affermazione che
si tratti delle tabelle FIDE o delle formule del fornitore FUTODDS.

L'aspettativa Elo usa sempre una potenza con esponente non positivo,
con recupero esatto della differenza scalata se la somma intermedia
supera il campo float. Il peso di inattività assoluto può arrotondare a
zero, senza annullare prematuramente un residuo di rating rappresentabile.
Per la media si sottrae l'età ammissibile minima prima di calcolare i
pesi relativi: il fattore comune si cancella, anche quando tutti i pesi
assoluti sono zero in binary64. La scomposizione mantissa/esponente
preserva anche un contributo rappresentabile quando un peso è troppo
piccolo da rappresentare da solo. Nessun parametro di fit né default
di modello è stato modificato.

Gli oracoli sintetici usano il reciproco originario in Decimal ad alta
precisione per Elo, quozienti e prodotti razionali esatti per emivita e
gol attesi, senza richiamare la funzione in esame per i valori attesi.
Verificano simmetria dell'aggiornamento, coda estrema, cancellazione e
overflow intermedi, traslazione comune delle età, assenza di dati,
rifiuto del futuro e comportamento su fattori di scala estrema.
Tolleranze dei casi registrati: fino a 3e−15 relativa per le formule
scalari e 3e−13 assoluta per il singolo aggiornamento dell'Elo
dinamico. Non è verifica real-data, stima dei parametri, calibrazione,
convalida OOS, certificazione end-to-end o promozione operativa.
