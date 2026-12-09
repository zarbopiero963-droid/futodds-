# E08 · ID1, ID2, ID8 additional gate observations

test_e08_id1_2_8_integration.py: nine named tests run on the prior exact
scientific runtime from synthetic merge 2edeb92d with this additional
test-only file, no production-function edits. 3 FAST positive reference
checks; 4 explicit compiled one-change source mutants resisted; one
runtime caller and numerical integration check; one joint stress check.
JUnit SHA-256:
4021ee82f57f8aff216cf64b58745ffbc4c9544ff64159e49043d071e5bb02fb.

The runtime check follows calls into actual Poisson and independent-grid
functions from ScoreMatrix and verifies raw tail and a 1X2 projection.
Skellam has an exact test-vector and stress/symmetry contract; no
application caller is asserted. For the archived source scan and 621,555
scoped comparisons see E08_CURRENT_RUN_EVIDENCE.json. They do not prove
future prediction or point-in-time input availability.

All newly collected results remain evidence inputs. The official CI on
the nominated code+test candidate and independent applicable-gate review
are still required. No newly issued certificates or PR merge.
