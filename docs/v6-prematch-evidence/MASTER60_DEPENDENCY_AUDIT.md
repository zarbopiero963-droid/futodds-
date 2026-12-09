# Component dependency and numerical-boundary checks

The Python tool reads the actual 511-slot catalog, the 135-entry E08 mathematical-reference registry and the 44 E07 QA overlay mappings. It checks IDs, dependencies, cycles, and file routing. Registered mathematics, conceptual catalog edges, static module imports and explicit integration checks remain separate evidence. An absent edge is not proof of absent runtime dependency. Dynamic imports and unmapped changes make the selective set advisory, not a basis to skip release gates.

On the nominated repository snapshot: 511 unique IDs, 63 legacy catalog edges, 86 registered mathematical edges (deduplicated to 134 together with four typed integration checks). Eight legacy strongly connected groups affect 19 IDs; there are no cycles in the registered mathematics layer or the registered integration checks. These are legacy declaration issues, not proof of a runtime recursion. The tool returns code 2 for the graph conflict, still emits the report and allows focused tests to proceed; it does not invent an execution order for those groups.

For `src/futodds/science/timing.py` the conservative impact includes 48 IDs: 7 in E08, 41 only reported to their owners. Only E08's registered tests are nominated for this PR. No other PR is opened or changed. Full CI is still advised before merge. The list includes conservative file-level aliases, not an assertion that all 48 changed semantically.

```bash
python scripts/e08_master_control/dependency_impact.py --root . \
  --changed src/futodds/science/timing.py > dependency-report.json
PYTHONPATH=scripts/e08_master_control python -m unittest -v \
  scripts/e08_master_control/test_dependency_impact.py
```

The isolated Decimal probe checks related cancellation failures without scores or predictions. With the original scientific modules, IDs **3**, **4**, **77** fail small representable-tail checks. **PB03** is routed to #47 and **PB04** to #49; the current branch only records their reproducible limits. These are deliberately adversarial numerical fixtures, not observed provider anomalies. Exit 1 means at least one failure persists. Do not equate any previous statistical or historical PASS with closure of these cases.
