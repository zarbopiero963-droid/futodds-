# Handover agenti — ripresa a VPS personale zero

Protocollo permanente. Un agente nuovo (Grok, Codex, Claude Code, Cursor o successore) riprende da **GitHub + Google Drive**. Non è richiesto l'accesso a una VPS personale di nessun operatore. Una VPS di progetto, se esiste, è solo capacità di calcolo opzionale.

## Autorizzazione operativa permanente e limiti invalidabili (t428u)

Copia operativa della tabella anche in [AGENTS.md](../AGENTS.md) e [ROADMAP_PREMATCH_V6.md](ROADMAP_PREMATCH_V6.md).

| Ambito | Autorizzazione permanente | Limiti invalidabili |
|---|---|---|
| Formalizzazione roadmap e PR documentali | Autonoma | Non aprire 50 PR GitHub vuote; non effettuare push diretto su `main`. |
| Apertura di PR GitHub successive | Autonoma, con artefatti concreti e dipendenze rispettate | Evidenze, test e criteri di accettazione obbligatori. |
| Merge dopo gate PASS | Autonoma con squash/merge normale (t428u) | Vietato il bypass amministrativo. Gate: test verdi, zero segreti, DAG valido, tracciabilità 511 coerente, zero conflitti, rispetto lock Codex. |
| Release `PRE-MATCH 1.0` | **Non autonoma** | Approvazione esplicita dell'owner. |
| Ambiente di calcolo | Box Linux prioritario; VPS Windows opzionale | Nessun acquisto VPS/GPU senza autorizzazione. Nessuna VPS personale obbligatoria. |
| API Futodds | Solo con ledger e motivazione tecnica precisa | Chiave solo in cassaforte / `FUTODDS_API_KEY`. Conservare il budget residuo. |
| Acquisti, denaro reale, deploy pubblico | Vietati | Solo con autorizzazione esplicita. |
| Motori LIVE | Vietati in V6 | Parquet LIVE solo come storia PRE-MATCH. |
| MASTER Parquet Codex | Sola lettura / piano di riconciliazione | Mai scrivere `MASTER_LOCK.json` o checkpoint Parquet MASTER. |
| 44 slot UNRESOLVED | Restano UNRESOLVED | Vietato inventare formule o nomi. |
| Certificazione scientifica | Solo con evidenze OOS | `IMPLEMENTED` ≠ `TRAINED` ≠ `VALIDATED`. `VALIDATED` (metriche OOS misurate) ≠ superiorità vs Futodds. |
| Progetti terzi | Isolati | BETWATCH, TXODDS, MatchPilot, Pickfair. |

## Protocollo di ripresa (passo-passo)

1. Clonare `https://github.com/zarbopiero963-droid/futodds-` (repo privato) e leggere, in quest'ordine: [README.md](../README.md), [AGENTS.md](../AGENTS.md), questo file, [PROJECT_STATUS.md](PROJECT_STATUS.md), [ROADMAP_PREMATCH_V6.md](ROADMAP_PREMATCH_V6.md), [AUTOMATION_ARCHITECTURE.md](AUTOMATION_ARCHITECTURE.md), [AUTOMATION_INVENTORY.md](AUTOMATION_INVENTORY.md), [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).
2. Annotare lo SHA di `main` e l'eventuale PR aperta. Non lavorare direttamente su `main`.
3. Leggere [drive-map.json](drive-map.json) e verificare l'accesso alle cartelle citate. La mappa non concede permessi da sola. I prodotti PL-10 sono in `pl10_status` (QUERY profili, AUDIT benchmark); integrità in [pl10_drive_sha256_manifest.json](pl10_drive_sha256_manifest.json).
4. Installare l'ambiente pinnato come in [REPRODUCIBILITY.md](REPRODUCIBILITY.md) e lanciare `make test-fast`. Se i test non passano, fermarsi e documentare. La pipeline PRE-MATCH quotidiana si esegue con `python -m futodds.orchestrator run-all --resume` (o `make orch-run-all` / `make orch-dry-run`); dettagli in [AUTOMATION_ARCHITECTURE.md](AUTOMATION_ARCHITECTURE.md). Destinazione Parquet: area isolata, mai il MASTER Codex.
5. Consultare `docs/PR_MATRIX.json` per lo stato effettivo di `RM-PR-01`…`RM-PR-50` (non sono numeri GitHub).
6. Se si riprende il CSV: usare solo i checkpoint/lock di **CSV_MASTER**, mai quelli Parquet di Codex.
7. Se si osserva il Parquet MASTER: sola lettura. Se Codex sta scrivendo, non correggere anomalie e non toccare `MASTER_LOCK.json`.
8. Se serve l'API: leggere il ledger del budget, non spremere le richieste residue, non stampare la chiave. Al 30/11/2026 risultavano **66/100** residue dopo 34 usate; il budget giornaliero si resetta secondo la policy del fornitore, ma ogni nuova chiamata deve essere motivata.
9. Scegliere la prima roadmap PR `READY` le cui dipendenze sono soddisfatte. Aprire una PR GitHub solo con artefatti concreti.
10. Al termine: aggiornare `docs/PROJECT_STATUS.md`, la matrice se lo stato è cambiato, le issue pertinenti (#2 per la roadmap, #7 per il warehouse se rilevante), e salvare su Drive i prodotti dati con verifica remota SHA-256.

## Stato live di handover (30/11/2026, Europe/Rome, CET, UTC+1)

Aggiornare questa sezione a ogni cambio verificato. `docs/PROJECT_STATUS.md` traccia lo SHA di `main` all'ultimo merge già atterrato.

- `main` (ultimo merge già atterrato): `26beed8bf850a147688885c6efc0a123e84379a3` (GitHub PR #13, alias RM-PR-13 e PIT RM-PR-17, 30/11/2026).
- Predecessori su `main`: `0118725037cb518dfffc9f007666a5c53c9927c3` (GitHub PR #12), `73d980920a400ea3dadc9cef21f9efd963520962` (GitHub PR #11), `0e8594fc9455d40bb70a4106b0486a5987f51605` (GitHub PR #10), `7e2a83578262b0347bcaa4c47b724e8ac7988b0e` (GitHub PR #9).
- Integrazione orchestratore centrale t432u / PL-14: branch `feat/central-orchestrator-v6-automation` (GitHub PR #14). Lo SHA di squash-merge di questa PR va annotato dopo il merge. Il Benchmark V2 resta in workspace isolato e atterrerà come GitHub PR #15.
- CSV: 25/25 MASTER_PASS, COMPLETED_DRIVE_VERIFIED (12:35:55 CET del 30/11/2026).
- DW PL-9 (perimetro CSV): 272.119 righe, 271.641 entità, 1.903 leghe `(country, competition)`, 25 partizioni FEATURE_STORE ZSTD ≤ 64 MiB (max 7.605.658 B), 1.079 anomalie, 0 cancellazioni, 4.765 righe di dizionario, 20 link dopo la correzione PL9-IDNS-001 (`id_betfair` 34759166 ≠ `event_id`/`fixture_id` 9568409 sul match di test 2025-09-26). `futodds.identity` riusa i namespace PL-9 (event_id e fixture_id condividono `internal_futodds_match_id`).
- Alias RM-PR-13 (Gate 3): `src/futodds/warehouse/aliases.py` (`canonical_team_id`, `canonical_league_id`, `attach_canonical_ids`). 21.492 stringhe originali preservate, 70 gruppi CERTAIN collegati e non fusi, TBC e 4 altri placeholder isolati UNRESOLVED, 1.903 identità `(country, competition)` mai collassate, `Macedonia` / `North Macedonia` solo CANDIDATE. Nessuna identità di club omonimi presunta.
- Motore PIT RM-PR-17: `src/futodds/warehouse/pit_store.py`, `availability.py`, `collisions.py`. Gate 1: i risultati storici richiedono `result_available_at_utc < prediction_cutoff_utc` (lag conservativo 180 min, flag `AVAILABILITY_ESTIMATED_CONSERVATIVE`, mai dichiarato verificato; posticipi/live esclusi). Gate 4: niente first-row win sui conflitti; IDENTICAL / COMPLEMENTARY (coalesced) / CONFLICTING / UNRESOLVED. Gate 3: `league_id` e `canonical_team_id` in metadata. Su dati reali: 0 risultati non ancora disponibili, 0 target leak, perturbazione 2026-06 bit-identica, 272.119 righe / 271.641 entità a fine archivio.
- Profili e benchmark PL-10: artefatti su Drive (QUERY/AUDIT, vedi `pl10_status` in drive-map). Team profiles 162 MB non committati (split in 3 parti su Drive). Restore SHA-256 PASS per benchmark JSON, precertification JSON e report testuale (`docs/pl10_drive_sha256_manifest.json`).
- Precertificazione: 705 match key collidenti, 771 righe extra escluse dall'universo history/eval (257.901 primary FT); perturbazione futura bit-identical su slice reale. Probabilità Futodds: `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`.
- Parquet dictionary coverage: PARTIAL (1/437, `2025-09-26.parquet`). Codex MASTER non aperto e non scritto.
- `/matches-ai-pregame`: PENDING_OWNER_JSON_SAMPLE (0 chiamate API/Token).
- Parquet MASTER: 11/437 MASTER PASS alla ricognizione, Codex in corso, lock intoccabili da Grok. Un eventuale subentro sui 437 Parquet richiede il rilascio del lock Codex e non è parte di questa PR. L'orchestratore scrive solo in area isolata.
- API: 34/100 collaudate il 30/11/2026, 66 residue quel giorno, Premium non testato, **zero nuove chiamate** in PL-8, PL-9, PL-10, PR #13 e in questa integrazione (PR #14).
- Catalogo: 136 IMPLEMENTED, 331 CATALOGUED, 44 UNRESOLVED (ID invariati), 9 TRAINED+VALIDATED con `docs/benchmark_walkforward_v1.json`. `scientifically_validated_oos`: 0. Nessuna pretesa di superiorità vs Futodds. Questa PR #14 non promuove ulteriori slot.
- Orchestratore centrale (t432u / GitHub PR #14): `python -m futodds.orchestrator`; `RM-PR-04` resta `PARTIALLY_COMPLETED`; `RM-PR-49` resta `NOT_STARTED` (nessuno scheduler, nessuna GitHub Action operativa).
- Roadmap (onesto): COMPLETED 7 (`RM-PR-06/10/12/13/14/16/17`); PARTIALLY_COMPLETED 30; CODEX_OWNED_IN_PROGRESS 1; NOT_STARTED 12.
- Prossime PR eseguibili senza attendere Codex: `RM-PR-11` (motore gap, senza nuove API se non motivate), `RM-PR-15` (riconciliazione inter-fonte rispettando i namespace), `RM-PR-18`…`23` (laboratorio matematico, 44 UNRESOLVED restano aperti), `RM-PR-24`…`27` (indicatori), `RM-PR-38` (ensemble), `RM-PR-40`/`43` (calibrazione e validazione finale). Non chiudere `RM-PR-42` come superiorità.
- Certificazione test: `make test-fast` self-contained (nessun Parquet grande richiesto). `make test-real-data` / `make test-full` con `FUTODDS_STRICT_DATA=1` (o `FUTODDS_CERT_MODE=FULL`) sono fail-closed se i dataset obbligatori PL-9 o PL-10 mancano (`pytest.fail`, zero `pytest.skip`). Impostare `FUTODDS_PL9_OUTPUT` e/o `FUTODDS_SCIENCE_OUTPUTS` verso i prodotti Drive ripristinati.
- Token GitHub di push: scope `gist`, `read:org`, `repo` — manca `workflow`. I YAML CI restano in `docs/ci-workflows/`. Questa PR non tocca `.github/workflows/`.
- Autorizzazione merge permanente t428u: squash/merge normale dopo gate PASS, vietato il bypass amministrativo.
- Nessun processo LIVE, nessun acquisto, nessun deploy pubblico in corso, VPS personale non usata in questa integrazione.

## Recupero da ambiente completamente vuoto

Seguire anche [RECOVERY_FROM_EMPTY_ENV.md](RECOVERY_FROM_EMPTY_ENV.md). Non assumere che file lasciati su una VPS esistano ancora. La fonte di verità del codice è GitHub; la fonte di verità dei dati è Drive.
