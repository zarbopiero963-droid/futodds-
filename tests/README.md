# Test layout

La tassonomia a 16 cartelle è il destino dei **nuovi** test (`unit`, `math`, `properties`, `numerical`, `golden`, `integration`, `real_data`, `regression`, `data_quality`, `leakage`, `probability`, `calibration`, `backtesting`, `reproducibility`, `security`, `performance`).

I 54 test introdotti dalla GitHub PR #9 restano sotto `tests/science`, `tests/ingest`, `tests/api_client`, `tests/reconcile`, `tests/warehouse` e `tests/test_integration_foundation.py` per non romperne la raccolta. Appartengono al livello FAST.

`tests/test_roadmap_v6.py` verifica la coerenza della ROADMAP MASTER V6.

Comandi: vedere [docs/TESTING.md](../docs/TESTING.md) e il `Makefile` alla radice (`make test-fast` / `test-hard` / `test-real-data` / `test-full`).
