# Slot 3 · Dixon–Coles: dipendenza tra punteggi bassi

Fonte primaria: Dixon e Coles (1997), [Modelling Association Football
Scores](https://doi.org/10.1111/1467-9876.00065).

La base è il prodotto di due Poisson indipendenti con tassi home/away
h e a. L'oracolo applica un trasferimento additivo: sia
d = ρ × h × a × exp(−h−a). Sottrae d dalle celle (0,0) e (1,1);
aggiunge d a (0,1) e (1,0). Le correzioni si annullano su una
griglia contenente tutte e quattro le celle, anche per riga e colonna.
Su una griglia di sola cella (0,0), la massa esclusa deve invece
riflettere la correzione in quella cella. Nessuna correzione interessa
le altre celle. Con ρ = 0 si ottiene la distribuzione indipendente.

L'API richiede tassi finiti non negativi e un ρ nel dominio applicativo
(non negatività delle celle corrette, con limite inferiore prudenziale −1).
Il risultato condizionato alla griglia finita, quando richiesto, è distinto
dalla probabilità non condizionata e mantiene la metrica di massa esclusa.
Il riferimento usa 70 cifre; tolleranze e casi limite sono nel test
[test_v6_dixon_nb_reference.py](../../../tests/unit/test_v6_dixon_nb_reference.py).
Validazione tecnica della formula, non attestazione del fit, della qualità
predittiva o dell'operatività.
