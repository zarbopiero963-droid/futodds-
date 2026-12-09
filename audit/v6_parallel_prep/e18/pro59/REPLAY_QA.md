# Match Replay: staged historical QA

An optional owner-only, SHA-pinned archived projection can be passed as
`--replay` and `--replay-sha` to the loopback backend. The preview loads
only the currently selected frame and uses a server-held high-water mark;
in blind mode it cannot seek ahead of observed frames. Rewinding flags
the session as retrospective. There is no client-side bulk feed or
terminal settlement field. Manual and deterministic iteration apply the
same cursor transition in the gateway. Sessions in this gateway are in
memory and do not yet resume across a backend restart.

Observed market levels, timestamps and per-period scores are descriptive.
Unattested source clock is not converted into provider-attested UTC,
and unverified period codes are not added into a fabricated score.
Unvalidated club label links are not used to attach this QA fixture to
the CSV. Virtual paper accounting is a separate pure core; the observed
archive alone does not permit fill, cashout or terminal settlement.
The user-facing strategy UI/persistent backtest and authenticated Sites
version with a dynamic replay backend are not proven by a static release.

Run the fixture tests with `python -m unittest -q` and
`node --test web/test_ui.mjs web/test_replay.mjs`. Real archive proofs
are aggregate only; raw datasets, checkpoints, exports and credentials
must never be included in this repository.
