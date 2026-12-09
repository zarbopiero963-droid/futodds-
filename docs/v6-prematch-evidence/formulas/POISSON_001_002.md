# Slot 1 e 2 · Poisson e distribuzione dei risultati indipendenti

Versione dossier 1.0; RM-PR-20 (implementazione) e RM-PR-39 (integrazione
walk-forward). Codice: futodds.science.distributions.poisson_pmf e
independent_poisson_score_matrix. Fonte:
[NIST/SEMATECH Handbook · Poisson](https://www.itl.nist.gov/div898/handbook/eda/section3/eda366j.htm).

## Slot 1 · conteggio

Per (k\in\mathbb{N}_0) e (0\leq\lambda<\infty),
$$
P(K=k)=\frac{e^{-\lambda}\lambda^k}{k!}.
$$
k è il conteggio e lambda è il numero atteso nell'intervallo
del modello (un incontro per i gol, non un tasso orario). Lambda zero
ha massa 1 a zero e 0 altrove. La massa totale è 1 per la serie
esponenziale. È un'ipotesi distributiva, non prova dell'imparzialità delle
previsioni. Esempio lambda=2: P(0)=0.1353352832366127 e
P(3)=0.1804470443154836.

## Slot 2 · punteggi congiunti

Sotto ipotesi di indipendenza dei gol casa ed ospite, (P_{ij}=P(H=i)P(A=j)).
La griglia (0\le i,j\le M) ha massa (F_H(M)F_A(M)); la coda
$\tau=1-F_H(M)F_A(M)$ è distinta dalle celle. Rinormalizzare produce
una distribuzione condizionata alla griglia, non quella incondizionata.
Le proiezioni 1X2 usano i tre triangoli/diagonale della matrice,
Over 2,5 usa i+j≥3 e BTTS usa i,j≥1: occorre la stessa politica
della coda per tutti. Esempio: lambda casa=2, lambda ospite=1, M=0,
P(0,0)=0.04978706836786394 e coda=0.9502129316321361.
Il valore condizionato [1] non implica che lo 0–0 sia certo.
Dipendenza: slot 1 e ipotesi di indipendenza; il dossier non certifica
Dixon-Coles o altri motori.

Oracolo: potenze, esponenziale e fattoriali a 90 cifre con mpmath,
senza chiamare la funzione certificata o i suoi helper. Tolleranze:
2e-14 assoluta per le somme e 4e-13 relativa per le celle del riferimento.
Per evitare la cancellazione sottraendo dalla massa uno, la coda è
calcolata direttamente dalle due probabilità marginali di superamento:
`tau = S_H + (1 - S_H) S_A`. Il caso M=0 usa `expm1` per conservare
anche code subnormali rappresentabili; per M≥1 si usa la gamma incompleta
regolarizzata, che può sottoscorrere su code subnormali estreme.
La griglia e la sua eventuale normalizzazione restano invariate.

Test mirati, proprietà generate e tre mutanti rappresentativi:
`tests/unit/test_v6_poisson_reference.py`. I casi HARD di
`tests/scientific/test_v6_poisson_tail_e08_hard.py` confrontano la coda
con una serie di masse positive indipendente, con tolleranza relativa
5e-13 e nessun margine assoluto quando la coda è positiva. Nessuna prova
del motore completo, dei dati reali o della capacità predittiva deriva
da queste sonde.
