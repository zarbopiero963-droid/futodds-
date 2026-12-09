# MATCHPILOT PRO V3 / Live Match Center

## Published scope
The owner-only V3 deployment uses the same fixed read-only PRE-MATCH archive as V2. It adds a permanent LIVE tab with the "Feed in diretta non disponibile" state, not a confirmed zero. It does not publish private replay frames, a dynamic feed, or a recovery service. No API credentials, proprietary data, or session files are included in source control.

Chrome browser QA at viewport widths 320, 360, 390, 412, 768, 1024, 1280, 1440, and 1920: no page horizontal overflow; 113 first-day links and 48 archived 1X2 rows rendered. Clicked LIVE, verified unavailable message, returned to the archive, opened a real match and rendered the two observed goals bars. Chrome was simulated, not the owner's physical Android. Source and served viewport/style/module matched; this does not establish phone zoom or embedding. Optional ?display=1 shows device measurements locally only. Test code:
```sh
node --test web/test_ui.mjs web/test_replay.mjs web/test_replay_assistant.mjs
node --test test_live_center.mjs
python -m pytest -q test_live_recovery_gate.py test_e59_census.py
```

## Verified separately
- Local browser pilot: New Mexico United–Lexington SC replay, virtual LAY at a manual 2.50 and 20 units, 5% commission; theoretical loss 30.00 or profit 19.00, not a fill. Labels remain archival; no assumed cashout or account actions.
- LIVE inventory audit: 6 explicitly pinned local archive/mirror pairs, 198,229 capture rows, 1,556 distinct root LIVE IDs. A nested book identifier gave 832 one-to-one **candidates**, no independently admitted PL-10 reconciliations. No automatic replay badges are promoted from those counts.
- Connection reducer and per-component SQLite recovery are testable offline. Recovery requires same-match/current-generation verified, fresh, temporally coherent and reconciled evidence. Only declared component inputs can resume; comparisons, revisions, interruptions and supervised restart are covered by synthetic tests. The recovery gate accepts proof from a trusted upstream verifier; it does not certify provider timestamps, reconcile identities, or activate hosted operations.
- Live scheduling, authenticated provider observation, persisted hosted workflows, automatic backfill, and actual Android acceptance remain separate; no trading and no Premium API activation.
