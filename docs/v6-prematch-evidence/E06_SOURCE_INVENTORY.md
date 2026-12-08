# E06 · Inventario storico verificato delle sorgenti CSV

Perimetro: gli archivi ZIP PRE-MATCH già autorizzati, non l'archivio
operativo Parquet. Il controllo non estrae file su disco, non chiama
l'API FUTODDS e non riconcilia come equivalenti dati di natura diversa.

- **25/25 ZIP**: 421.026.775 byte locali verificati SHA-256 contro i
  manifest di sorgente. Per tutti e 25 i metadati autenticati Drive
  riportano nome, dimensione e SHA-256 uguali alla copia verificata.
  Non è un nuovo scaricamento di tutti i 421 MB da Drive.
- **742 date / 750 attese**. Confermate le otto date assenti
  11–18 ottobre 2026. Non sono stati recuperati contenuti o imputati
  risultati. Il registro distingue un file riapparso dalla verifica
  delle colonne originali e non confonde un risultato API con le
  caratteristiche PRE-MATCH originali.
- Impronta aggregata degli ZIP
  `e616f0e9fea91d4600e118ed943e3e50eaf6d994e1316d6a3938275fb500e312`;
  inventario delle date
  `1f8b39654b242301705060daa6629fc0b56951752a84fae6740897675070d0c8`.
  Gli identificativi privati e i manifest completi non sono pubblicati.
- Nove test mirati locali su registro e inventario, inclusi rilevamento
  della modifica a parità di dimensione, data inattesa, inventario discordante
  e ripetibilità. Nessun servizio o credenziale usati nei test.

Restano da qualificare contratti, rate limit e budget del client, il
recupero incrementale autentico e il raccordo con i Parquet certificati.
Nessuna spesa, chiamata API, variazione al worker o al MASTER.

## Contratto client operativo solo dopo qualifica del budget

Rete disattivata per impostazione predefinita. Il ramo storico consente
solo GET al percorso risultati registrato nelle evidenze della matrice
PR, con origine HTTPS fissata, nessun redirect o proxy implicito e
addebito locale durevole **prima** dell'invio. Un lock Linux serializza
ammissione e risultato sullo stesso ledger e disco; timeout e processo
interrotto non rimborsano l'addebito. Nessun replay automatico. La
risposta 429 persiste la scadenza Retry-After (o attesa prudenziale
se assente) e una nuova istanza la rispetta. Non è una quota condivisa
tra host.

Prove offline con trasporto mock e chiavi fittizie: richieste fuori
contratto respinte, credito visibile prima dell'invio, timeout senza
replay, ultimo credito non duplicato da client concorrenti,
attesa 429 dopo riapertura, abbandono senza rimborso. La chiave non
finisce nel registro o nei parametri. L'inventario conta a parte le
eventuali date esterne alla finestra storica.

Nessuna nuova chiamata al provider. I 66 residui riportati storicamente
non attestano il contatore attuale: prima di abilitare la rete occorrono
la fonte della quota gratuita e un ledger privato riconciliato. Il
recupero di risultati non ricrea le feature PRE-MATCH mancanti.

## Piano incrementale: risultati, non feature

L'inventario iniziale fissa gli otto giorni 11–18 ottobre e riproduce il
piano `eb51891605f1cc91895da9b89ef7671d1e6950f9b55064107d5da698101bdae3`.
Il checkpoint SQLite locale lega le date a entrambe le impronte delle
fonti, riserva un giorno alla volta e memorizza solo l'impronta di una
ricevuta verificata dal chiamante. Un intento senza esito blocca la
ripetizione. Un addebito API rimasto CHARGED blocca anche le richieste
successive, indipendentemente dal tempo trascorso. La prova non attesta
concorrenza tra host né verifica semantica dei risultati del provider.

Stato: 29 test mirati locali PASS. Tutti gli otto recuperi autentici sono
NOT_RUN; non sono stati emessi intenti né effettuate richieste sul
dataset reale. Nessuna certificazione dei Parquet, promozione o scrittura
nel MASTER.

## Compatibilità strutturale e dizionario

- Il controllo legato ai 25 ZIP verificati ha letto **742/742 intestazioni CSV**:
  una sola variante ordinata, 545 campi, digest
  `881a7316c090874d0728473098e6ac8122f498553790d445e57ede40f714980d`.
  La verifica delle intestazioni non convalida i singoli valori.
- Su una copia autorizzata già conservata dell'originale Parquet del
  18 settembre 2025, footer e schema hanno dato **24.426 righe / 35
  campi**, digest schema
  `04e09b5516c14a57de2a84bf613fecf76d758154b4f959e1b41ffcbc1cf2bb6b`.
  È una verifica strutturale di una fonte distinta, non una nuova
  certificazione LOSSLESS né l'inventario dei 437 schemi.
- Il [dizionario versionato](../dictionaries/universal_field_dictionary_counts.json)
  distingue gli ID: CSV `id_betfair` e API `id_betfair` sono Betfair;
  Parquet `event_id` e API `fixture_id` sono interni FUTODDS.
  L'omonimo API `event_id` non è una chiave generica qualificata.
  Il nuovo controllo riusa queste due regole di namespace, non decide
  che due righe coincidano. Il filtro dei candidati CSV è ristretto
  a quattro campi d'identità e non certifica la loro disponibilità
  al cutoff. Risultati e snapshot LIVE non ricostruiscono feature
  della partita PRE-MATCH; il contratto API autentico resta non eseguito.
