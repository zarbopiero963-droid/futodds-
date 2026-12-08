# QA locale della migrazione a due livelli

Questo modello è deliberatamente scollegato da Drive, dal worker e dal
MASTER. Non può caricare, pubblicare, sovrascrivere o cancellare oggetti.
Ogni file originario e archivio storico resta nella sua custodia attuale.

Un singolo lavoro conserva identificativo e SHA-256 della rappresentazione
storica, SHA-256 dell'originale e piano JSON canonico con hash e byte attesi
del candidato. La transizione usa revisioni esplicite e SQLite in
transazione: PLANNED → STAGED → VERIFIED → READY_LOCAL.

Il passaggio STAGED controlla di nuovo i byte di picco rispetto a spazio
libero meno riserva, senza contabilizzare credito per copie vecchie.
VERIFIED distingue tre elementi: rilettura indipendente del nuovo
pacchetto che corrisponde a dimensione+SHA del piano, SHA binario
dell'originale e digest di prova scientifica separata. Il modello non
misura né riserva spazio e non esegue questi controlli esterni: vincola
soltanto le osservazioni fornite dal chiamante. READY_LOCAL non è
pubblicazione, certificazione o approvazione alla cancellazione.

Esecuzione locale (solo libreria standard): nella directory del modello,
python -m unittest -v. Prove negative: byte/hash incompatibili, prova
assente o alterata, rollback da eccezione, reale morte del processo prima
del commit, contesa, ripresa/replay e vincoli in lettura. Non si simula una
verifica su Drive o la perdita di una copia storica. Conservare output e
prove su una destinazione a cui il vecchio writer non abbia accesso
prima di qualunque migrazione autorevole.
