# Handover agenti — ripresa a VPS personale zero

## Checkpoint E08 · ID34 certificato offline

Nove formule prioritarie e 9/135 E08 certificate nei rispettivi perimetri e SHA. ID34: ricevuta sul candidato esatto `8d487192774883ac4c30b1b82dd2f0a52dbf488f`, CI esatta e approvazione indipendente, senza trasferire altre certificazioni. È un esito limitato alla libreria deterministica e QA storico HT/FT offline. Nessun merge. Prossimo gruppo: ID48, ID49 e ID52–56, soltanto #43. H24, pronostici, produzione e ID77 distinti.

## Checkpoint E08 · 9 dicembre, ID34 in qualificazione

La [#60](https://github.com/zarbopiero963-droid/futodds-/issues/60#issuecomment-7553540675) conserva **8/16** formule prioritarie e **8/135** componenti E08 con certificazione limitata alla libreria e QA offline sui rispettivi SHA. Non trasferire i PASS a un altro candidato. La #43 rimane l’unica PR scientifica attiva; main invariato.

ID34: ripetizione HT/FT autorizzata sul candidato esatto `4e234bca7221bbe88c79f5aa3cb3305d670cc59d`. Su 247.747 record ammissibili, 6.996 confronti sulle quote dei periodi, 13.992 sulle intensità e 34.980 sugli effettivi chiamanti di libreria, senza discrepanze. Il nuovo test copre anche dati mancanti e stress su scale binarie; 13 test locali, tre varianti matematiche errate rilevate. CI del nuovo candidato, replay sul relativo SHA e revisione indipendente sono separati e ancora necessari. Nessuna attestazione di orario fornitore, pronostici, LIVE o produzione.

## Ultimo checkpoint E08 · 9 dicembre, bozza #43

ID20, ID21 e ID22 hanno ricevute distinte e limitate a libreria/QA. ID20 su 0ef43872; ID21 e ID22 su f490a2c; vedi il registro degli eventi. Nessun merge. Prossimi gruppi delle 13 formule isolate: 1/2/8/24/25, 34, 48/49/52–56. Avviati tutti senza attendere restart orario. La prova del controller non è prova di H24 né dei gate ancora aperti. ID77 conserva separatamente il requisito per eventi/censura autentici.

## Checkpoint operativo — MASTER CONTROL #60
- Una sola PR attiva: #43. Prima di ogni run rileggere [#60](https://github.com/zarbopiero963-droid/futodds-/issues/60), [coda](PR_QUEUE.md), [inventario](MASTER_CONTROL.md) e protocollo. #48 C Hybrid Pro non approvato, produzione privata invariata. Infrastruttura separata; nessun merge/servizio a pagamento, API o trading LIVE.
- Candidato scientifico riproducibile `1bf69fc3cc6ac306c6d7e86df875cb4d6bdde18a`, tree `798dfbd75cbbd79d5fe9dac02d6e0d313e8e78aa`; congelare di nuovo il candidato di merge dopo qualunque aggiornamento al branch. Input privati con manifest, non parte del repository. Il primo run automatico ottobre REUSED/novembre EXECUTED e il processo continuo, blocco doppio e crash test sono documentati in [#60](https://github.com/zarbopiero963-droid/futodds-/issues/60#issuecomment-7549213110). Calcoli 1/2/8/QR04; ID20 evidenza indipendente separata. Non sono gate individuali E08 chiusi.
- Per riprodurre usare Linux/Python con numpy/pyarrow/scipy già qualificati, checkout con oggetti Git del candidato e directory owner-only per lo stato. Lettore E20 verificato e le SHA-256 attese nel runner; recuperare i sorgenti dalla #56 e non modificare i pin per far passare il test. Manifest PL-10 autorizzato con SHA-256 `4929d3de0ed80b830002e686c00390994aeacd516033580b7efd5f22174a2910`. L'indice pubblico non autorizza accesso ai dati privati.
- Script batch: `python -B scripts/e08_master_control/run_math_batch.py --repo "$REPO" --reader "$PINNED_E20_READER" --manifest "$PL10_MANIFEST" --manifest-sha "$MANIFEST_SHA" --state "$PRIVATE_STATE" --start YYYY-MM --end YYYY-MM`. Coda continua: invocare `continuous_math.py` con i medesimi cinque argomenti base, senza start/end. Opzionale `--import-ledger` per ricevute già verificate dallo stesso candidato/manifest/ricetta. Il lock è host-side; usare un solo host autorizzato. Esito 75 = non avviare duplicati. `queue-events.jsonl`, `math.sqlite`, quarantena e ricevute rimangono in area privata. Supervisore orario: verificare avanzamento; non duplicare un processo attivo. Distingui processo osservato da H24 certificato.
- Prossimo gate individuale: ID1 Poisson, recuperare prove FAST/HARD/REG exact e oracolo su dati descrittivi, aggiungere proprietà/mutazioni/stress e negative applicabili, verificare integrazione e revisione. Aggiungere adattatori solo se input e indipendenza sono tracciati. Non passare a #45 finché #43 non soddisfa gate e revisione o venga documentato un vero blocco esterno.


> Batch 3 (t460u, in corso): stato corrente del catalogo e dettaglio per slot in [science/verification/BATCH3_PROGRESS.md](science/verification/BATCH3_PROGRESS.md) (generato da `scripts/update_catalog_batch3.py`); IMPLEMENTED ≠ TRAINED ≠ CALIBRATED ≠ SCIENTIFICALLY_VALIDATED; slot LIVE solo `LIVE_ONLY`, mai collegati alla pipeline PRE-MATCH.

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

- `main` (ultimo merge già atterrato): `b76a835abf34ede9bc82bd35879cff0923713026` (GitHub PR #15, pipeline Parquet MASTER a 10 gate, 30/11/2026 alle 15:47:49 Europe/Rome, CET, UTC+1).
- Predecessori su `main`: `9d1829c3c77078b0456408a1de25f8f2f40b98f6` (GitHub PR #14, orchestratore centrale, 15:15:26 CET), `26beed8bf850a147688885c6efc0a123e84379a3` (GitHub PR #13), `0118725037cb518dfffc9f007666a5c53c9927c3` (GitHub PR #12), `73d980920a400ea3dadc9cef21f9efd963520962` (GitHub PR #11), `0e8594fc9455d40bb70a4106b0486a5987f51605` (GitHub PR #10), `7e2a83578262b0347bcaa4c47b724e8ac7988b0e` (GitHub PR #9).
- Integrazione Benchmark V2 / PL-13 / t431u: branch `feat/benchmark-v2-scientific-gates` (GitHub PR #17). Lo SHA di squash-merge di questa PR va annotato dopo il merge. La GitHub PR #16 (correzioni P0 Parquet MASTER) è un'altra PR aperta e non viene mergiata qui.
- CSV: 25/25 MASTER_PASS, COMPLETED_DRIVE_VERIFIED (12:35:55 CET del 30/11/2026).
- DW PL-9 (perimetro CSV): 272.119 righe, 271.641 entità, 1.903 leghe `(country, competition)`, 25 partizioni FEATURE_STORE ZSTD ≤ 64 MiB (max 7.605.658 B), 1.079 anomalie, 0 cancellazioni, 4.765 righe di dizionario, 20 link dopo la correzione PL9-IDNS-001 (`id_betfair` 34759166 ≠ `event_id`/`fixture_id` 9568409 sul match di test 2025-09-26). `futodds.identity` (facade warehouse) riusa i namespace PL-9. Il laboratorio V2 aggiunge `futodds.identity.canonical_entities` (`league_id`/`team_id` hashati, chiave stretta `(country, competition)`).
- Alias RM-PR-13 (Gate 3): `src/futodds/warehouse/aliases.py` (`canonical_team_id`, `canonical_league_id`, `attach_canonical_ids`). 21.492 stringhe originali preservate, 70 gruppi CERTAIN collegati e non fusi, TBC e 4 altri placeholder isolati UNRESOLVED, 1.903 identità `(country, competition)` mai collassate, `Macedonia` / `North Macedonia` solo CANDIDATE. Nessuna identità di club omonimi presunta.
- Motore PIT RM-PR-17: `src/futodds/warehouse/pit_store.py`, `availability.py`, `collisions.py`. Policy warehouse invariata: i risultati storici richiedono `result_available_at_utc < prediction_cutoff_utc` (lag conservativo 180 min, flag `AVAILABILITY_ESTIMATED_CONSERVATIVE`, mai dichiarato verificato; posticipi/live esclusi). Gate 4 warehouse: niente first-row win sui conflitti. Il laboratorio Benchmark V2 non riscrive questo motore (coda min-heap, soglia inclusiva `<=`, baseline +150 min, sensitività 120/150/180/240/next-day UTC).
- Profili e benchmark PL-10: artefatti su Drive (QUERY/AUDIT, vedi `pl10_status` in drive-map). Team profiles 162 MB non committati (split in 3 parti su Drive). Restore SHA-256 PASS per benchmark V1 JSON, precertification JSON e report testuale (`docs/pl10_drive_sha256_manifest.json`). Il benchmark V1 è `SUPERSEDED_HISTORICAL`.
- Benchmark V2 (questa PR): n_oos_eval 182.981, universo certificato history/eval 257.897, 280 righe escluse (unresolved/conflicting + unione anomalie PL-9), 0 cancellazioni dall'archivio 272.119. Holdout indipendente 2026-09-01..2026-11-26. Perturbazione ufficiale bit-identica (35.001 predizioni, max_abs=0.0). Scoring condiviso (espansione binaria prima del clip; media mensile Over 0.5 HT V1 9.6492 vs V2 ~0.585). Nessuna pretesa di superiorità vs Futodds. Probabilità Futodds: `TEMPORAL_STATUS_UNVERIFIED_CAVEAT`. Artefatti: `docs/benchmark_walkforward_v2.json`, report, comparison, `docs/pl13_drive_sha256_manifest.json`.
- Precertificazione: 705 match key collidenti, 771 righe extra escluse dall'universo history/eval V1 (257.901 primary FT). V2 ricalcola il campione certificato (257.897).
- Parquet dictionary coverage: PARTIAL (1/437, `2025-09-26.parquet`). Codex MASTER non aperto e non scritto.
- `/matches-ai-pregame`: PENDING_OWNER_JSON_SAMPLE (0 chiamate API/Token).
- Parquet MASTER: 11/437 MASTER PASS alla ricognizione, Codex in corso, lock intoccabili da Grok. PR #15 ha atterrato `src/futodds/parquet_master/` (worker isolato a 10 gate; vedi `docs/PARQUET_MASTER_TAKEOVER.md`) senza acquisire `MASTER_LOCK.json`. `RM-PR-07` resta `CODEX_OWNED_IN_PROGRESS`.
- API: 34/100 collaudate il 30/11/2026, 66 residue quel giorno, Premium non testato, **zero nuove chiamate** in PL-8, PL-9, PL-10, PR #13, PR #14, PR #15 e in questa integrazione (PR #17).
- Catalogo: 273 IMPLEMENTED, 194 CATALOGUED, 44 UNRESOLVED (ID invariati). Dei 273, 137 arrivano dal batch 2 PL-15 (unit+HARD per-slot; 45 anche REAL_DATA_TESTED su warehouse; 0 TRAINED / 0 CALIBRATED / 0 INTEGRATION_TESTED / 0 SCIENTIFICALLY_VALIDATED in questo batch). 9 TRAINED restano `OOS_EVALUATED_PENDING_TEMPORAL_RECERTIFICATION` con `docs/benchmark_walkforward_v2.json` (V1 SUPERSEDED). `scientifically_validated_oos`: 0. Discrepanze PL-16 (Shin 220/PB17, ZIP 6, skewness/kurtosis vs SciPy) invariate e non certificate. Nessuna pretesa di superiorità vs Futodds. `RM-PR-43` non è chiuso.
- Orchestratore centrale (t432u / GitHub PR #14): `python -m futodds.orchestrator`; `RM-PR-04` resta `PARTIALLY_COMPLETED`; `RM-PR-49` resta `NOT_STARTED` (nessuno scheduler, nessuna GitHub Action operativa).
- Roadmap (onesto): COMPLETED 7 (`RM-PR-06/10/12/13/14/16/17`); PARTIALLY_COMPLETED 30; CODEX_OWNED_IN_PROGRESS 1; NOT_STARTED 12. Questa PR avanza solo le note di `RM-PR-36/37/39/40`.
- Prossime PR eseguibili senza attendere Codex: `RM-PR-11` (motore gap, senza nuove API se non motivate), `RM-PR-15` (riconciliazione inter-fonte rispettando i namespace), `RM-PR-18`…`23` (laboratorio matematico, 44 UNRESOLVED restano aperti), `RM-PR-24`…`27` (indicatori), `RM-PR-38` (ensemble), `RM-PR-40`/`43` (calibrazione e validazione finale). Non chiudere `RM-PR-42` come superiorità. Il worker Parquet di PR #15 può procedere in isolato, ma il subentro del lock resta subordinato al rilascio Codex.
- Certificazione test: `make test-fast` self-contained (nessun Parquet grande richiesto). `make test-real-data` / `make test-full` con `FUTODDS_STRICT_DATA=1` (o `FUTODDS_CERT_MODE=FULL`) sono fail-closed se i dataset obbligatori PL-9 o PL-10 o gli artefatti V2 mancano (`pytest.fail`, zero `pytest.skip`). Impostare `FUTODDS_PL9_OUTPUT` e/o `FUTODDS_SCIENCE_OUTPUTS` verso i prodotti Drive ripristinati.
- Token GitHub di push: scope `gist`, `read:org`, `repo` — manca `workflow`. I YAML CI restano in `docs/ci-workflows/`. Questa PR non tocca `.github/workflows/`.
- Autorizzazione merge permanente t428u: squash/merge normale dopo gate PASS, vietato il bypass amministrativo.
- Nessun processo LIVE, nessun acquisto, nessun deploy pubblico in corso, VPS personale non usata in questa integrazione. Zero chiamate Futodds API. Zero scritture sul MASTER Parquet Codex.

## Recupero da ambiente completamente vuoto

Seguire anche [RECOVERY_FROM_EMPTY_ENV.md](RECOVERY_FROM_EMPTY_ENV.md). Non assumere che file lasciati su una VPS esistano ancora. La fonte di verità del codice è GitHub; la fonte di verità dei dati è Drive.

### E08: exact-candidate routing and watchdog qualification

On 2edeb92d, Linux re-executed the 13-isolate three-job suite (124 named
cases, 3/3 receipts reused) and performed independent descriptive archive
arithmetic. See [exact evidence](v6-prematch-evidence/E08_CURRENT_RUN_EVIDENCE.json).
Reproduce the exact plan by changing only the candidate to 2edeb92d214a5a6da3b0e63ba9f9deee0518cbf7
and serializing the existing E08_ISOLATE_OFFLINE_PLAN.json with Python
json.dumps(sort_keys=True, indent=2) and a newline; verify the resulting
SHA-256 against the evidence. Use the private state directory and verify
the original hardware-independent runtime inputs.

The scientific controller now requires the independently attested tree of
the **same** CI candidate via `--scientific-tree`; old donor observations
must use explicit `--historical-routing-only` and cannot execute jobs there.
A scoped observation never suppresses a current unfinished recipe without an
exact receipt. The Linux supervisor is not an installed H24 service and
does not execute training, promotion or certifying reviews. See
[sandboxed qualification](../scripts/e08_master_control/E08_LINUX_SUPERVISOR.md).

ID77 is specifically blocked on cause, exposure and authoritative censoring;
[three-day archive sample](v6-prematch-evidence/E08_ID77_AUTHENTIC_SAMPLE.json)
is descriptive only. The block does not apply to the other isolates.
No changes to main, MASTER, the production worker, API or LIVE trading.
