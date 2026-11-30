# FUTODDS scientific documentation (`docs/science/`)

Architecture mandated by owner `t445u` (MASTER SCIENTIFIC DOCUMENTATION 100%)
and filled for the first time by `t443u` / PL-16 Batch 1
(MASTER SCIENTIFIC FORMULA VERIFICATION), generated 2026-11-30 Europe/Rome (UTC+1).

## Single registry

All 511 slots are listed exactly once in
[`MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv`](MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv).
There is no duplicate registry.

Family counts that must always hold: 327 `MATH_CALCULATION`, 97 `INDICATOR`,
30 `PROBABILISTIC_ENGINE`, 57 `SCIENTIFIC_COMPONENT`.

## Directory map

| Path | Content |
|---|---|
| `formulas/` | Markdown+LaTeX and JSON cards for mathematical calculations |
| `indicators/` | Cards for the 97 indicators |
| `probabilistic_engines/` | Cards for the 30 engines |
| `advanced_components/` | Cards for the 57 advanced scientific components |
| `unresolved/` | The 44 unnamed IDs, honestly unresolved, never certified |
| `references/` | Bibliography of sources actually used (no fabricated DOIs) |
| `derivations/` | Longer derivations for standard methods verified in Batch 1 |
| `verification/` | Schema, ROADMAP V6 extension, audit findings, pytest evidence |
| `openrouter_consultations/` | Reserved; no OpenRouter consultations were performed in Batch 1 |

Each implemented or catalogued slot has **both** a human-readable `.md` card
(Markdown + LaTeX) and a structured `.json` card with the mandatory fields
listed in [`verification/SCHEMA.md`](verification/SCHEMA.md). Completeness is
enforced by [`scripts/validate_scientific_docs.py`](../../scripts/validate_scientific_docs.py),
which fails closed if an unresolved or incomplete slot claims certification.

Mathematical correctness and predictive quality are certified separately.
`UNIT_TESTED`, `HARD_TESTED` and `REAL_DATA_TESTED` are never treated as
`SCIENTIFICALLY_VALIDATED`.
