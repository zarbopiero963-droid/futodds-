# FUTODDS · Confronto offline A/B/C

Parquet maggiore, 51.871 righe; stesso sorgente e stessi prodotti del
[rapporto di collaudo #31](https://github.com/zarbopiero963-droid/futodds-/issues/31#issuecomment-7438926147).
Profilo Linux: processo vincolato a 2 CPU e 4 GiB di spazio di indirizzamento;
DuckDB un thread e 1 GiB. Con limite interno di 512 MiB il primo tentativo C
ha restituito OutOfMemory; nessuna modifica al file. Nessuna chiamata a Drive.
Non sono pubblicati i dati, gli identificativi delle selezioni o i valori.

| Percorso | Misura | Limiti dell'evidenza |
|---|---|---|
| A · MASTER esistente | PASS LOSSLESS locale: 51.871 righe, 81.065.557 valori annidati, 31 prodotti; ripresa da checkpoint e picco RSS campionato ~1,43 GiB nella verifica. | Prova storica del file, non certificazione MASTER. Il costo totale nuovo end-to-end non è stato misurato in un'unica esecuzione. |
| B · Stesso normalizzatore, verifica ZIP senza duplicare i prodotti | 31/31 membri, 842.026.258 byte verificati con SHA-256 per membro. Estrazione e rilettura comparabile: 4,08 s (CPU 3,79 s), 803,02 MiB temporanei. Lettura ZIP in streaming: 3,46 s (CPU 3,44 s), 0 byte di prodotti temporanei. RSS massimo cumulativo del confronto 50,4 MiB. | Misura solo questo passaggio, una ripetizione. Non sostituisce la ricostruzione indipendente, il verificatore scientifico, o il recupero da Drive. B non è ancora una pipeline end-to-end certificata. |
| C · Interrogazione diretta | 10 aggregati esatti per ambito, incluse estrazioni da stats, pressione e mercati, identici al prodotto normalizzato in 4 ripetizioni alternate. 30,4 s per l'intero banco prova, CPU 30,3 s, RSS massimo ~0,93 GiB, non scrive prodotti. | Vale per le proiezioni confrontate, non per tutte le formule, feature, snapshot temporali o mercati dei 511 componenti. Nessun recupero persistente o certificazione del provider dati. |

## C · Latenza mediana di una query, cache non azzerata

| Ambito | Originale diretto | Prodotto normalizzato |
|---|---:|---:|
| Tutte le righe | 2.436 ms | 2.097 ms |
| Partita | 640 ms | 583 ms |
| Squadra | 606 ms | 426 ms |
| Campionato | 507 ms | 227 ms |

I valori includono il parsing annidato richiesto nella stessa query SQL.
Non estrapolare queste misure ai 437 file, a query multi-giorno o a Drive:
il test era offline sul cloud e non dedicato a misure cold-cache.

## Raccomandazione e gate

- Mantieni A come riferimento di certificazione. È l'unico percorso che ha
  ripreso tutte le fasi già esercitate senza perdita informativa.
- Valuta B per ridurre lo spazio della verifica locale, mantenendo l'originale,
  i manifest e il recupero realmente indipendente come gate. Non promettere
  che una verifica in streaming renda superfluo provare l'estrazione o che il
  15% sul singolo passaggio sia un'accelerazione dell'intera pipeline.
- C è promettente per esplorare e sviluppare subito feature LIVE/Parquet in
  lettura isolata, senza attendere la normalizzazione generale. Nel campione
  interroga più lentamente del prodotto normalizzato, ma evita di attenderne
  la costruzione. Per integrarlo come fonte scientifica alternativa servono
  mapping schema/chiavi e tipi, point-in-time per ciascuna feature, copertura
  di NULL/JSON malformato, cross-file e confronto di feature e predizioni a
  parità di modello. Non confondere snapshot in-play con input PRE-MATCH.
- Un PASS di query raw non promuove alcun componente, unità V6 o giorno MASTER.

## Riproduzione

Usare `bench_futodds_abc.py` con `--source`, `--normalized`, `--zip`, `--scratch`
su copie già disponibili e `--mode c` e `--mode ab` in processi distinti.
Il modo ab scrive un'estrazione temporanea solo per misurare il termine A e
la elimina quando finisce; non tocca i prodotti esistenti o gli originali.
