# Riproducibilità — FUTODDS PRE-MATCH

Qualsiasi agente autorizzato deve poter ripetere un risultato da GitHub + Drive, senza una VPS personale e senza segreti nel repository.

## Ambiente pinnato

```bash
git clone https://github.com/zarbopiero963-droid/futodds-.git
cd futodds-
git checkout <sha o branch>
python3.12 -m venv .venv-futodds   # Python >= 3.11
source .venv-futodds/bin/activate
pip install -r requirements.lock
pip install -e ".[dev]"
make test-fast
```

- Dipendenze di runtime e test sono bloccate in `requirements.lock` e `pyproject.toml`.
- Non aggiornare i pin senza una PR dedicata e un riesame dei test FAST.
- L'ambiente si chiama in modo esplicito (es. `.venv-futodds`) e non si mescola con BETWATCH, TXODDS, MatchPilot o Pickfair.
- La VPS Windows e il Box Linux sono ambienti di calcolo intercambiabili per lo streaming; il controllo di versione resta GitHub.

## Recupero dataset da Drive

1. Leggere [drive-map.json](drive-map.json) per gli ID persistenti (mai inventare percorsi locali).
2. Autenticarsi con le credenziali autorizzate dell'owner (OAuth / account), **fuori dal repo**.
3. Scaricare solo gli originali o i prodotti necessari, in streaming o resumable, senza caricare archivi interi in RAM.
4. Verificare dimensione e SHA-256 rispetto al manifest/checkpoint remoto prima di qualsiasi elaborazione.
5. Gli originali (ZIP CSV, Parquet grezzi) sono immutabili. Si scrivono soltanto copie di lavoro e prodotti in cartelle di pipeline proprie (CSV_MASTER per Grok, MASTER Parquet solo per Codex).
6. Dopo la verifica remota si possono cancellare soltanto le copie temporanee **locali**, mai l'originale e mai un prodotto non ancora verificato su Drive.

FAST CI non scarica Drive. I test `real_data` e i run pesanti lo fanno in un ambiente autorizzato, con evidenza di checksum.

## Checksum, seed e run pesanti

- Ogni partizione dati citata in una PR ha checksum SHA-256 e ID Drive.
- I run di simulazione, training e backtest fissano seed, cutoff temporale, versione del catalogo e SHA git.
- Gli artefatti pesanti (modelli, report walk-forward, log completi) vivono su Drive, non su Git. Su Git restano specifiche, codice, manifest e hash.
- Lo schema JSON dell'evidenza di run è in [TESTING.md](TESTING.md). Questi run **escono** dalla CI ordinaria FAST: si eseguono con `make test-hard`, `make test-real-data` o `make test-full` e si archivia l'evidenza.
- Job GPU (RunPod / Vast.ai) restano vietati senza budget e autorizzazione owner. Se un giorno autorizzati: dataset minimo, upload cifrato, teardown obbligatorio, nessun invio della chiave Futodds al worker se non indispensabile. Dettagli V5 conservati, non attivati.

## Cosa non è riproducibile da sola una cartella Drive

Una cartella esistente non certifica un modello, un audit o un MASTER PASS. Servono manifest, checksum, test e verifica remota come da [AGENTS.md](../AGENTS.md).
