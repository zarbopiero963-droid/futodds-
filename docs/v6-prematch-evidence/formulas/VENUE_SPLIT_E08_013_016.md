# E08 · Indicatori di forza separati casa/trasferta 13–16

Per squadra, lato e ruolo, la media ponderata dei gol pertinenti è
∑wᵢgᵢ/∑wᵢ, solo su una coorte completa di risultati, squadre e pesi
finiti. I ruoli sono rispettivamente gol casa per attacco casa (13), gol
trasferta per attacco trasferta (14), subiti casa (15), subiti trasferta
(16). La media locale viene divisa per la media semplice dei tassi
delle squadre osservate nello stesso ruolo. I valori ottenuti sono
adimensionali. Riferimento per la media ponderata:
[R stats, Weighted Arithmetic Mean](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/weighted.mean.html).
Se i soli tassi sono 2 e 1, gli indici prima dello shrink sono 4/3 e 2/3.

Dato un rating aggregato G e peso s∈[0,1], la miscela è (1−s)L+sG;
senza supporto locale (anche somma dei pesi pari a zero) si usa G.
Se tutti i tassi locali osservati sono nulli, il denominatore è 1,
quindi il contributo locale è zero e rimane sG. Si verifica la miscela **condizionatamente**
a G: non valida il fit aggregato degli slot 11/12/17 o una stima
calibrata. Una squadra osservata soltanto in record incompleti non
è valutata. I record incompleti in precedenza potevano contaminare
selettivamente le medie, creare lookup senza rating aggregato, oppure
essere saltati differentemente dal fit rispetto allo split. Ora si
usano la stessa coorte finita e gli stessi pesi per entrambi.

Oracolo sintetico: replicazione per pesi interi in scala Fraction,
incrocio ruoli, s=0, 1/4 e 1 e moltiplicazioni dei gol. Tolleranza
assoluta 1e−14; cinque casi di coorte incompleta. Si verificano anche assenza di supporto,
pesi locali nulli, zero aggregato e rifiuto di array non monodimensionali.
Su 645 record reali Serie A (25 squadre), con pesi unitari e s=0,
concordanza con un conteggio indipendente per squadra/ruolo
entro circa 2,22e−16; SHA del report aggregato
`6e65b28095d7a7c81283819421936cd0052a701a1445516df977b5c496c55379`.
Nessun training predittivo, holdout o certificazione del timestamp:
è un confronto numerico retrospettivo.
