# E08 · Rating aggregato di attacco, concessione e vantaggio casa (11, 12, 17)

I tre ID condividono una sola implementazione, non tre formule indipendenti.
I termini A_i (attacco) e D_i (propensione a concedere) sono moltiplicatori
adimensionali normalizzati a media 1; H è il rapporto casa/trasferta e B
la scala di gol per partita. Il modello di conteggi in stile Poisson per
attacco/difesa è motivato da [Maher (1982)](https://doi.org/10.1111/j.1467-9574.1982.tb00782.x);
questo è un aggiornamento iterativo di laboratorio, non una replica
integrale dell'articolo.

Per la partita tra casa i e trasferta j, le intensità sono
λ_H=B A_i D_j H e λ_A=B A_j D_i. Il modo storico fissa B=1:
solo il livello casa è rifittato. Il modo esplicitamente opzionale
`fit_league_base=True` mantiene l'aggiornamento sequenziale e usa,
dopo i due aggiornamenti normalizzati per squadra, per i livelli di
gol per ruolo i rapporti fra gol ponderati e somma ponderata dei
prodotti A·D. B è il livello trasferta; H è livello casa / B.
I consumatori storici e lo split 13–16 restano sul default B=1.
Per usare il risultato opzionale bisogna passare B a `expected_goals`;
nessuna modifica automatica al motore o alla pipeline. Il nuovo modo esclude
le righe a peso zero anche quando introducono una squadra non osservata.
Il prodotto di intensità scompone i fattori in mantissa ed esponente per
non perdere intensità rappresentabili per overflow intermedio. Fuori
intervallo strettamente positivo e finito restituisce un errore esplicito.

Oracolo indipendente: costruzione con numeri razionali di un calendario
bilanciato di tre squadre i cui conteggi aggregati corrispondono esattamente
ai tassi noti, quindi verifica di recupero dei parametri e delle medie
dei risultati. Per esempio A_i=1/2, D_j=3/4, B=3/2, H=1 producono
9/16 gol attesi casa. Si verificano anche permutazione, peso comune,
esaurimento delle iterazioni, contratto non finito, array non vettoriali
e insufficiente supporto nei totali per il nuovo modo. Tolleranza
assoluta 1e−11 nei casi razionali. Non garantisce identificazione di
calendari disconnessi, convergenza universale o un ottimo statistico globale.

QA privato: hash e parse dello stesso PL-10 da Drive, 645 partite
Serie A, 25 squadre. Il modo storico converge in 9 iterazioni ma produce
uno scarto aggregato trasferta di −164,18024335 gol; il modo opzionale
converge in 8 iterazioni e annulla entrambi gli scarti entro 1e−7
per costruzione. È un'identità **in campione**, non un confronto
predittivo/promozione di modello e non prova la calibrazione per partita.
Script `scripts/e08_pooled_base_real_qa.py`, SHA report redatto
`abc7f4c66d61dfd9ddc0997e9fb8610a526692502f0049fa9fd254412647e891`.
