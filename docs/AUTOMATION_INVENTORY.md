# Inventario dell'automazione FUTODDS (PL-14 / t432u)

Mappa esatta dei moduli già versionati in `src/futodds/`, degli script
essenziali ancora presenti solo sul box Linux (`/workspace/futodds/`) e del
modo in cui l'orchestratore centrale li consolida **senza duplicarli**.

Vincoli permanenti: zero scritture sul MASTER Parquet di Codex, zero chiamate
API Futodds da questa pipeline, zero accesso alla VPS personale, zero motori
LIVE, zero servizi a pagamento, zero modifiche a `.github/workflows/`.

## 1. Moduli già versionati su GitHub (`src/futodds/`)

| Modulo | Ruolo già automatizzato | Cosa mancava | Consolidamento nell'orchestratore |
|---|---|---|---|
| `ingest/csv_audit.py` | Apertura ZIP, lettura integrale CSV, SHA-256, audit lossless di una cartella di archivi | Partizionamento ZSTD ≤ 64 MiB e checkpoint di pipeline | Stage `ingest-csv` chiama `audit_zip` / `audit_zip_directory` / `iter_zip_members` e `sha256_file`. Il partizionamento è il protocollo del box-script promosso in `orchestrator/zstd_partition.py`. |
| `ingest/parquet_schema.py` | Lettura Parquet in streaming (`iter_record_batches`), fingerprint dello schema, conteggio righe, SHA-256. Dichiara esplicitamente di **non** essere una pipeline MASTER | Elaborazione parallela, commit cronologico transazionale, lock Codex in sola lettura | Stage `ingest-parquet` chiama `inspect_parquet` e `count_rows_streaming`, elabora i file in un pool di worker e promuove i prodotti **solo** in area isolata tramite `orchestrator/chronological.py`. |
| `ingest/provenance.py` | Inventario in sola lettura degli script Drive e dei writer MASTER proibiti | Esecuzione operativa | L'inventario resta la fonte documentale. L'orchestratore non invoca i writer elencati in `forbidden_master_writers()`. |
| `warehouse/schemas.py` | Contratti dei registri MATCH/TEAM/LEAGUE/… | Aggiornamento incrementale del DW e del dizionario | Stage `build-dw` materializza i contratti (`required_fields`) e un aggiornamento del dizionario, senza reimplementare il builder one-off PL-9. |
| `warehouse/counts.py` | Censimento PL-9 verificato | — | Consultato, non duplicato. |
| `warehouse/equivalence.py` | Classi di equivalenza (`VERIFIED_EXACT` / `PARTIAL` / `CANDIDATE_UNVERIFIED` / `SOURCE_SPECIFIC`) | — | Stage `build-dw` usa `assert_legal_class` e `classify_correspondence` e non inventa equivalenze. |
| `warehouse/gaps.py` | Registro gap temporali | Recupero risultati vs feature (RM-PR-48) | `catalog_gaps` è richiamato dallo stage `build-dw`; il recupero resta una PR successiva. |
| `warehouse/identifiers.py` | Namespace `internal_futodds_match_id` vs `betfair_event_id` (correzione PL9-IDNS-001) | — | Stage `reconcile` applica `assert_legal_verified_exact_link` e `known_illegal_links`. |
| `warehouse/aliases.py` | Motore alias non distruttivo team/lega (`league_id` = nazione+competizione) | — | Stage `reconcile` chiama `resolve_teams`, `resolve_leagues`, `attach_canonical_ids`. |
| `warehouse/availability.py` | `result_available_at_utc`, `feature_available_at_utc`, `prediction_cutoff_utc` (Gate 1) | — | Stage `build-profiles` annota i frame con `annotate_availability`. Un timestamp solo stimato non viene mai etichettato come verificato. |
| `warehouse/collisions.py` | Tassonomia SINGLETON / IDENTICAL / COMPLEMENTARY / CONFLICTING / UNRESOLVED (Gate 4) | — | Stage `reconcile` chiama `annotate_collisions` e `certified_extract`. Gli originali sono sempre conservati. |
| `warehouse/pit_store.py` | Motore Point-in-Time del Feature Store (RM-PR-17) | Orchestrazione quotidiana | Pronto per essere usato da `build-profiles` / `predict-prematch` quando le partizioni mensili sono nel work dir; non è reimplementato. |
| `identity/namespaces.py` | ID tipizzati e `IdentityError` su join cross-namespace | — | Stage `reconcile` chiama `forbid_cross_namespace_join`. Nessun secondo modello di namespace. |
| `reconcile/csv_collisions.py` | Classificazione collisioni in-month CSV | — | Disponibile; lo stage usa il tassonomista warehouse (stesso principio, già testato in PR #13). |
| `reconcile/entities.py` | Proposte di match per nome (mai assunte come prove) | — | Disponibile per estensioni; non duplicato. |
| `reconcile/parquet_master_anomalies.py` | Piano anomalie in sola lettura; `refuse_master_write` | — | `ingest-parquet` e i test richiamano `refuse_master_write`. `inspect_codex_lock` è in sola lettura. |
| `profiles/incremental.py` | Profili incrementali leak-free | Coda di disponibilità del risultato (non solo kickoff) | Stage `build-profiles` combina `compute_profiles_for_frame` con `annotate_availability`. |
| `benchmark/walkforward.py` | Laboratorio walk-forward | Gate 1–5 (V2) in corso in un flusso parallelo | Stage `train-eval` non rilancia l'intero laboratorio V1; usa lo scoring condiviso e lascia V1 come artefatto `SUPERSEDED`. |
| `benchmark/certification.py` | Fail-closed FULL/REAL_DATA (`pytest.fail`, mai skip) | Runner di pipeline | Stage `verify` chiama `require_all_mandatory` quando `--strict-data` / `FUTODDS_STRICT_DATA=1`. |
| `benchmark/precertification.py`, `temporal_audit.py` | Audit pre-certificazione e caveat temporali Futodds | — | Non duplicati; restano i gate scientifici da eseguire nelle PR dedicate. |
| `science/catalog.py` | Catalogo 511 slot | Aggiornamento incrementale degli indicatori | Stage `compute-science` chiama `load_and_validate` e `status_breakdown`. Nessuna formula inventata. |
| `science/scoring.py` | Log loss, Brier, RPS, devig (funzione condivisa) | — | Stage `train-eval` usa `mean_log_loss` / `mean_brier`. |
| `science/calibration.py`, `markets.py`, `distributions.py`, `ratings.py`, `indicators_*`, `engines_prematch.py` | Implementazioni tecniche PRE-MATCH | Certificazione scientifica | Disponibili a `compute-science` / `predict-prematch`; stato invariato (`IMPLEMENTED` ≠ `VALIDATED`). |
| `engines/prematch.py` | Facade `forecast_from_lambdas` (`NOT_VALIDATED`, `NO_REAL_MONEY`) | Generazione batch quotidiana | Stage `predict-prematch` wrappa la facade. Nessun motore LIVE. |
| `api_client/client.py`, `budget.py` | Client e ledger budget API | — | **Non invocati** da questo orchestratore (zero chiamate API). |
| `scripts/update_catalog_pl10.py` | Aggiornamento one-off del catalogo | — | Resta uno script di PR; l'orchestratore legge il catalogo già versionato. |
| `Makefile` | `test-fast` / `test-hard` / `test-real-data` / `test-full` | Target della pipeline operativa | Patch documentata in `docs/MAKEFILE_PATCH.md` (include `Makefile.orchestrator.inc`). I target di test non si toccano. |

## 2. Script essenziali ancora sul box Linux (`/workspace/futodds/`)

Questi script **non devono restare l'unico modo** di eseguire il lavoro. I
protocolli indispensabili sono stati promossi in moduli versionati. I file
box restano riferimenti storici, non una seconda pipeline.

| Script box | Funzione | Destino |
|---|---|---|
| `csv_master/scripts/audit_csv_master.py` (1026 righe) | Audit ZIP + partizioni ZSTD + checkpoint CSV_MASTER | Audit già in `ingest/csv_audit.py`. Protocollo ZSTD promosso in `orchestrator/zstd_partition.py`. Lo stage `ingest-csv` è il successore versionato. |
| `csv_master/scripts/bench_csv_compute.py` | Benchmark streaming/PyArrow/DuckDB | Resta un utility di misura sul box; non è indispensabile all'esecuzione quotidiana. |
| `dw_build/src/build_pl9.py` (2969 righe) | Builder one-off del DW e del dizionario universale PL-9 | I contratti e gli aggiornamenti incrementali sono in `warehouse/*` + stage `build-dw`. Il builder originale è un artefatto storico già eseguito; non va ricopiato. |
| `parquet_master_bench/pipeline/partition.py` | Partizionamento ZSTD 64 MiB | Consolidato in `orchestrator/zstd_partition.py` (helper generico, senza richiedere `source_row_index`). |
| `parquet_master_bench/pipeline/promote.py` | Commit cronologico transazionale isolato | Consolidato in `orchestrator/chronological.py`. |
| `parquet_master_bench/pipeline/hashutil.py` | SHA-256 | Non duplicato: si riusa `futodds.ingest.csv_audit.sha256_file`. |
| `parquet_master_bench/pipeline/process_file.py`, `dw_ingest_autonomous.py`, `master_gates.py`, `run_benchmark.py`, `recertify_existing.py`, `monitor.py` | Pipeline isolata MASTER LOSSLESS e 10 gate (PL-11, area isolata) | Lo stage `ingest-parquet` espone il controllo operativo (streaming, worker paralleli, commit cronologico, rifiuto MASTER, lock in sola lettura). I 10 gate LOSSLESS restano il riferimento di certificazione del banco isolato e andranno importati come libreria nella PR di subentro MASTER, **solo dopo** il rilascio del lock Codex e la conferma dell'owner. Non sono invocati contro il MASTER Codex. |
| `parquet_master_bench/codex_scripts_ref/*` | Script Codex di finalizzazione giorno-specifica e writer MASTER | **DOCUMENT_ONLY / CODEX_MASTER_ONLY** (già in `provenance.py`). Mai invocati. |
| `science_bench/scripts/run_pl10.py`, `science_bench_v2/scripts/run_benchmark_v2.py` | Esecuzioni di laboratorio PL-10 / Benchmark V2 | Restano runner di ricerca isolati. Lo stage `train-eval` non li sostituisce e non dichiara superiorità vs Futodds. V1 resta `SUPERSEDED`. |
| `api_test/run_api_verification.py` | Verifica API controllata PL-6 | Fuori da questa pipeline (zero chiamate API). |

## 3. Cosa l'inventario precedente segnalava come mancante

| Funzionalità (revisione t432u) | Stato dopo PL-14 |
|---|---|
| Pipeline unica di elaborazione MASTER / PRE-MATCH | Presente: `python -m futodds.orchestrator run-all` (DAG ufficiale). Destinazione Parquet = **isolata**; il MASTER Codex non è un target autorizzato. |
| Download automatico da Drive | Presente: stage `sync-drive` + adapter pluggable (`local-mirror`, `google-drive` da env, ponte `mcp`). Nessuna credenziale in git. |
| Rilevamento automatico dei nuovi file | Presente: `diff_manifest` (added / changed / removed / unchanged). |
| Scompattamento ZIP, lettura integrale CSV/Parquet, normalizzazione LOSSLESS, SHA-256, ZSTD, elaborazione parallela | Presente negli stage `ingest-csv` e `ingest-parquet`. |
| Deduplicazione, riconciliazione, alias canonici, namespace ID | Presente nello stage `reconcile`. |
| Aggiornamento DW, dizionario, profili, calcoli, training, pronostici PRE-MATCH, upload+restore, HARD/REAL_DATA | Presente negli stage successivi. I profili usano la coda `result_available_at_utc`. |
| Checkpoint, ripristino, idempotenza, ripresa dopo interruzione | Presente: `CheckpointStore` (write-and-rename atomico), lock con rilevamento stale, `--resume`, `--dry-run`, `--from-stage`, `--only`. |
| Aggiornamento automatico giornaliero / GitHub Actions operative | **Non in questa PR.** `RM-PR-49` e i workflow in `.github/workflows/` restano bloccati dallo scope del token e dalla milestone di scheduler. I comandi Makefile rendono eseguibile la pipeline da qualsiasi agente; lo scheduler quotidiano arriverà in RM-PR-49. |

## 4. Principio di non-duplicazione

- Ogni stage **importa** i moduli GitHub esistenti. Non esiste una seconda copia di `csv_audit`, `identifiers`, `aliases`, `scoring`, ecc.
- I due protocolli box-only indispensabili all'esecuzione (ZSTD ≤ 64 MiB e commit cronologico transazionale) sono stati promossi in moduli corti e testati, non ricopiati integralmente.
- Nessun script indispensabile resta esclusivamente sul box Linux: un agente autorizzato riparte da GitHub + Drive con `python -m futodds.orchestrator`.
