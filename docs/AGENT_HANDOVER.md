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
| Certificazione scientifica | Solo con evidenze OOS | `IMPLEMENTED` ≠ `TRAINED` ≠ `VALIDATED`. |
| Progetti terzi | Isolati | BETWATCH, TXODDS, MatchPilot, Pickfair. |

## Protocollo di ripresa (passo-passo)

1. Clonare `https://github.com/zarbopiero963-droid/futodds-` (repo privato) e leggere, in quest'ordine: [README.md](../README.md), [AGENTS.md](../AGENTS.md), questo file, [PROJECT_STATUS.md](PROJECT_STATUS.md), [ROADMAP_PREMATCH_V6.md](ROADMAP_PREMATCH_V6.md), [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).
2. Annotare lo SHA di `main` e l'eventuale PR aperta. Non lavorare direttamente su `main`.
3. Leggere [drive-map.json](drive-map.json) e verificare l'accesso alle cartelle citate. La mappa non concede permessi da sola.
4. Installare l'ambiente pinnato come in [REPRODUCIBILITY.md](REPRODUCIBILITY.md) e lanciare `make test-fast`. Se i test non passano, fermarsi e documentare.
5. Consultare `docs/PR_MATRIX.json` per lo stato effettivo di `RM-PR-01`…`RM-PR-50` (non sono numeri GitHub).
6. Se si riprende il CSV: usare solo i checkpoint/lock di **CSV_MASTER**, mai quelli Parquet di Codex.
7. Se si osserva il Parquet MASTER: sola lettura. Se Codex sta scrivendo, non correggere anomalie e non toccare `MASTER_LOCK.json`.
8. Se serve l'API: leggere il ledger del budget, non spremere le richieste residue, non stampare la chiave. Al 30/11/2026 risultavano **66/100** residue dopo 34 usate; il budget giornaliero si resetta secondo la policy del fornitore, ma ogni nuova chiamata deve essere motivata.
9. Scegliere la prima roadmap PR `READY` le cui dipendenze sono soddisfatte. Aprire una PR GitHub solo con artefatti concreti.
10. Al termine: aggiornare `docs/PROJECT_STATUS.md`, la matrice se lo stato è cambiato, le issue pertinenti (#2 per la roadmap, #7 per il warehouse se rilevante), e salvare su Drive i prodotti dati con verifica remota.

## Stato live di handover (30/11/2026, Europe/Rome, CET, UTC+1)

Aggiornare questa sezione a ogni cambio verificato. `docs/PROJECT_STATUS.md` traccia lo SHA di `main` all'ultimo merge già atterrato.

- `main` (ultimo merge già atterrato): `0e8594fc9455d40bb70a4106b0486a5987f51605` (GitHub PR #10, formalizzazione ROADMAP MASTER V6, 30/11/2026). La formalizzazione non è più un branch aperto.
- Predecessore su `main`: `7e2a83578262b0347bcaa4c47b724e8ac7988b0e` (GitHub PR #9).
- Integrazione PL-9: branch `feat/dw-dictionary-reconciliation-gaps`. Lo SHA di squash-merge di questa PR va annotato dopo il merge (non è ancora `main` al momento della stesura).
- CSV: 25/25 MASTER_PASS, COMPLETED_DRIVE_VERIFIED (12:35:55 CET del 30/11/2026).
- DW PL-9 (perimetro CSV): 272.119 righe, 271.641 entità, 1.903 leghe `(country, competition)`, 25 partizioni FEATURE_STORE ZSTD ≤ 64 MiB (max 7.605.658 B), 1.079 anomalie, 0 cancellazioni, 4.765 righe di dizionario, 20 link dopo la correzione PL9-IDNS-001 (`id_betfair` 34759166 ≠ `event_id`/`fixture_id` 9568409 sul match di test 2025-09-26). Cartelle Drive `CSV_MASTER/*/PL9` in `docs/drive-map.json`. Integrità: SHA-256 + restore, non solo presenza/size.
- Parquet dictionary coverage: PARTIAL (1/437, `2025-09-26.parquet`), strutturato per arricchimento futuro. Codex MASTER non aperto e non scritto.
- `/matches-ai-pregame`: PENDING_OWNER_JSON_SAMPLE (nessun esempio Token JSON già presente sulla box; 0 chiamate API/Token).
- Parquet MASTER: 11/437 MASTER PASS alla ricognizione, Codex in corso, lock intoccabili da Grok.
- API: 34/100 collaudate il 30/11/2026, 66 residue quel giorno, Premium non testato, **zero nuove chiamate** in PL-8, PL-9 e in questa integrazione.
- Catalogo: 53 IMPLEMENTED tecnici, 414 CATALOGUED, 44 UNRESOLVED, 0 TRAINED, 0 VALIDATED. I 54 test della PR #9 non sono una certificazione scientifica; i nuovi test PL-9 non promuovono quei 53 slot.
- Roadmap (onesto): COMPLETED 5 (`RM-PR-06/10/12/14/16`); PARTIALLY_COMPLETED 25 (incluso `RM-PR-09/11/13/15/17`); CODEX_OWNED_IN_PROGRESS 1; NOT_STARTED 19.
- Certificazione test: `make test-fast` self-contained; `make test-real-data` / `make test-full` con `FUTODDS_STRICT_DATA=1` sono fail-closed se i dataset obbligatori mancano.
- Token GitHub di push: scope `gist`, `read:org`, `repo` — manca `workflow`. I YAML CI restano in `docs/ci-workflows/`. Questa PR non tocca `.github/workflows/`.
- Autorizzazione merge permanente t428u: squash/merge normale dopo gate PASS, vietato il bypass amministrativo.
- Nessun processo LIVE, nessun acquisto, nessun deploy pubblico in corso, VPS personale non usata in questa integrazione.

## Recupero da ambiente completamente vuoto

Seguire anche [RECOVERY_FROM_EMPTY_ENV.md](RECOVERY_FROM_EMPTY_ENV.md). Non assumere che file lasciati su una VPS esistano ancora. La fonte di verità del codice è GitHub; la fonte di verità dei dati è Drive.
