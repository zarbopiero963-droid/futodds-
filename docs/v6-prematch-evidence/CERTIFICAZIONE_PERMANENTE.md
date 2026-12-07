# FUTODDS V6 · Mandato matematico e certificazione continua

**Ambiente di rilascio V6 (decisione del 7 dicembre 2026): Linux**, su cloud o VPS. Windows è fuori dal perimetro di qualifica e non blocca merge, certificazione o release. Restano obbligatori su Linux FAST, HARD, REGRESSION, REAL DATA/FULL STRICT_DATA, integrazione e revisione indipendente, secondo applicabilità. La decisione riguarda V6 e Training Center, non lo scompattatore Parquet, MASTER o altri progetti.

[Issue #35](https://github.com/zarbopiero963-droid/futodds-/issues/35).
Integra, senza sostituire, i piani A/B e i cinque livelli della Roadmap V6.
PRE-MATCH prima, LIVE dopo. Nessuna modifica a MASTER, PR #16 o VPS
e nessuna nuova spesa senza approvazione.

511 componenti: 327 calcoli, 97 indicatori, 18 famiglie probabilistiche,
12 sistemi analitici e 57 componenti di ricerca. Per ciascun ID, registrare
nome, formula LaTeX o algoritmo, fonti verificabili, derivazione ove
applicabile, variabili, unità, dominio, ipotesi e limiti, versione,
dipendenze, simbolo Python, esempi svolti, risultati di un oracolo separato,
tolleranze motivate, suite, SHA e stato. Per metodi proprietari spiegare
motivazione e differenze rispetto ai metodi pubblicati. Se manca la fonte
o la formula originale, documentare il blocco: nessun equivalente inventato
né divulgazione di formule di terzi.

## Gate permanenti

- Oracoli indipendenti dalla funzione verificata: analitici, manuali,
  alta precisione o librerie scientifiche autorevoli quando applicabili;
  implementazione indipendente per gli indicatori originali.
- FAST: contratti e numeri attesi. HARD: limiti, zeri, NaN/Inf, poche
  osservazioni, precisione, degenerazioni, parametri e convergenza.
  Proprietà: invarianti, simmetrie, monotonicità. Regression: corpus
  versionato. Mutation: dimostrare che errori plausibili vengono rilevati.
  Integrazione, FULL STRICT_DATA, stress ed end-to-end con dati autentici
  ove applicabile. Nessun mock sostitutivo né copertura usata come PASS.
- Massa finita e code esplicite; 1X2, score, Over/Under e BTTS coerenti
  su una base comune; relazione primo tempo/finale, congiunte/marginali e
  condizionali; monotonicità, prezzi teorici e simulazioni. Non mascherare
  discrepanze con la rinormalizzazione.
- Provenienza, esiti, timestamp; training, calibrazione e test cronologici
  separati; confronti appaiati per campionato, mercato e cutoff. Analisi
  di incertezza, confronto Futodds solo se autentico e temporalmente
  allineato. Matematica, informatica, dati reali, predittiva e operativa
  restano distinti. Un replay non certifica l'operatività.
- Ogni esperimento ha unità V6, ID del catalogo, evidenze, stato e gap.
  Integrare nel motore ciò che è validato; non promuovere automaticamente
  il migliore su un singolo campione. Separare modello e ensemble.
- Ogni attestazione usa lo SHA esatto, la versione delle formule e i
  riferimenti delle prove. Non trasferire un PASS al nuovo SHA: rieseguire
  conservativamente tutti gli oracoli registrati per qualsiasi modifica.
  Storico versionato; modifiche intenzionali richiedono motivazione
  scientifica, versione nuova e revisione indipendente.
- Test Linux, CI sul candidato al merge, suite obbligatorie
  bloccanti. Un workflow non equivale a protezione del ramo: il required
  check va configurato e verificato separatamente, senza bypass.
  Non dichiarare attiva la protezione se non osservata.

Registro: FORMULA_DOCUMENTED, SOURCE_VERIFIED, CODE_IMPLEMENTED,
REFERENCE_VERIFIED, FAST_PASS, HARD_PASS, PROPERTY_PASS, REGRESSION_PASS,
MUTATION_PASS, INTEGRATION_PASS, REAL_DATA_PASS, PREDICTIVE_VALIDATED,
OPERATIONAL_PASS, BLOCKED_DATA, NOT_APPLICABLE, NOT_VERIFIED, CERTIFIED.
Per ogni stato: evidenze riproducibili, file, test, commit e CI.
NOT_APPLICABLE richiede un motivo. CERTIFIED richiede tutti i gate
applicabili e revisione indipendente.

Il report deve separare implementati, documentati, matematicamente
verificati, software certificati, dati reali, validazione predittiva,
blocchi motivati e unità chiuse. Obiettivi: 511/511 censiti, copertura
applicabile 100%, zero regressioni, discrepanze irrisolte, false
certificazioni o leakage accertato. I blocchi non fermano il lavoro
indipendente già autorizzato.

### Applicazione E04 (Linux)

Il workflow permanente esamina il candidato Git esatto di ciascuna PR interna
verso `main` e i commit su `main`, usando un ambiente Python nuovo e il lock
delle versioni. Per i riferimenti registrati, l'attestazione include lo SHA del
candidato e un'impronta di formula, sorgente, oracolo e dipendenze transitive.
Un grafo ciclico, un riferimento inesistente o prove mancanti fanno fallire
il gate. L'intero insieme di oracoli registrati viene rieseguito come misura
conservativa, non solo il sottoinsieme il cui fingerprint cambia. Non si
riconoscono PASS da un candidato precedente. Gli slot non registrati non
acquisiscono alcuna attestazione da questo gate.

L'esecuzione CI non configura da sola una regola di protezione di `main` e non
qualifica FULL STRICT_DATA senza gli input autorizzati.
