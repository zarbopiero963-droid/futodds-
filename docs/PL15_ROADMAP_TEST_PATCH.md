# Required honesty patch for `tests/test_roadmap_v6.py` at integration time

The current assertion for IMPLEMENTED + NOT_TRAINED slots forces:

- `hard_tested == "NO"`
- `real_data_tested == "NO"`
- `certification_state in {"IMPLEMENTED", "UNIT_TESTED"}`

PL-15 honestly sets `hard_tested=YES` for every new slot and
`real_data_tested=YES` for the 45 slots exercised on warehouse rows,
while keeping `training_status=NOT_TRAINED`, `calibration_status=NOT_CALIBRATED`,
`validation_status=NOT_VALIDATED`, `integration_tested=NO`, and
`scientifically_validated_oos=NO`.

At PR integration, relax that block to:

- allow `hard_tested` / `real_data_tested` to be YES independently
- allow `certification_state` in `{IMPLEMENTED, UNIT_TESTED, HARD_TESTED, REAL_DATA_TESTED}`
- still forbid `SCIENTIFICALLY_VALIDATED`, `TRAINED`, and `VALIDATED` without a walk-forward artifact

This is an honesty fix so test evidence is not collapsed into "untested".
It is not scientific certification.
