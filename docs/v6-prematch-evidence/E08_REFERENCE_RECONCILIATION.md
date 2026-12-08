# E08 · Riconciliazione delle evidenze matematiche

Baseline versionata: 511 chiavi concordanti tra registro scientifico
storico e matrice a cinque livelli. I 266 vecchi indicatori VERIFIED_INDEPENDENT
si dividono in 144 righe con corroborazione concordante e 122 senza quella
corroborazione nella matrice (sole prove sintetiche censite). Le 201
SPEC_DOCUMENTED e 44 storicamente UNRESOLVED non fanno parte dei 122.
La suddivisione storica aggregata 89/33 non è inferita per singolo ID
dai soli due registri. La verifica corrente non modifica gli stati storici
né li somma ai nuovi esiti.

Primo lotto: slot **7, 9, 10**, già fra i 122. Riferimenti Decimal, casi
limite di dispersione e inflazione dello zero, massa e momenti, griglie
condizionate e code, clean sheet. Registrati nel gate permanente per
formula, stadi scientifici invariati; esiti da accertare per SHA.
26 casi matematici locali e un controllo di riconciliazione iniziale.
[Formule, tolleranze, fonti e limiti](formulas/COUNT_SLOTS_E08_007_009_010.md).

Aperto un difetto dello **slot 8**: con tassi (1000,1000), differenza 0,
la formula in float restituisce NaN (valore di riscontro circa 0,00892118);
per (900,100), differenza 800, NaN (riscontro circa 0,01261556).
Le valutazioni diagnostiche della libreria SciPy non sono ancora
una certificazione di questa funzione. Richiesti oracolo separato al centro
e nelle code e correzione numericamente stabile. Nessun PASS esteso allo
slot 8, nessuna promozione generale o modifica al worker/MASTER.

## Correzione del primo difetto

Il ramo Skellam positivo usa la libreria stabile già bloccata dal lock. Correzione e [riferimento ad alta precisione](formulas/SKELLAM_E08_008.md) candidati; nessuna promozione prima di revisione indipendente e CI exact.

Slot **189–191**: compensazione logaritmica a probabilità estreme e limite
di Fréchet verificato anche sui subnormali dopo revisione indipendente.
[Riferimenti e perimetro](formulas/ARCHIMEDEAN_E08_189_191.md). Gli slot
187–188 rimangono da qualificare; nessuna promozione scientifica o predittiva.

Slot **187–188**: marginali Poisson troncate stabili rispetto
all’underflow e integrazione gaussiana scalata. I quattro casi
dipendenti dell’oracolo rettangolare includono i rilievi della
revisione, ora superati. [Formule e limiti](formulas/COUPLED_SCORE_GRID_E08_187_188.md).

Slot **251–254**: identità teoriche di allocazione con verifica razionale
del segno vicino all’equilibrio, crescita logaritmica confrontata in Decimal,
limiti e proiezioni. [Formule, oracoli e limiti](formulas/ALLOCATION_IDENTITIES_E08_251_254.md).
Implementazione offline, nessun accesso a quote, account o ordini.

Slot **255–256**: minimi SPD risolti con sistemi lineari e oracoli
scalari indipendenti. La proiezione long-only resta euristica e
riporta il residuo centrato/delinea un obiettivo fuori dominio.
[Formule e limiti](formulas/MEAN_VARIANCE_E08_255_256.md).
