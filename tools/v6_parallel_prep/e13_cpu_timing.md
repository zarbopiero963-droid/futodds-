# E13 CPU timing receipt

`e13_cpu_timing.benchmark_history` drives the same bounded `e13_history_model`
path as `train`. Its returned model report is unchanged; telemetry is a separate
receipt, never a checkpoint hash input. Time is measured for validation, three
preparation splits, model estimation, frozen historical holdout scoring and
calibration diagnostics. The latter is not calibrator training. Hyperparameter
search and calibration fit are explicitly NOT_RUN. The CPU and wall totals
exclude imports/data reads, include receipt assembly, and do not describe the
legacy five-market workflow. Peak RSS is process-lifetime Linux high-water, not
incremental stage RSS; use a clean one-core process for meaningfully comparable
measurements. The timing receipt includes no fixtures, labels or model parameters.

The head's synthetic tests validate that the new timing path emits the same
scientific outputs as the prior uninstrumented call, refuses a donor observed
exactly at the next stage cutoff, and changes no model or frozen prediction
receipt when synthetic holdout labels are perturbed. The cold-resume fixture
hash is rotated because it binds exact source bytes even for telemetry changes;
the historical digest remains meaningful for the historical code only.

No authentic E13 model timing, GPU pricing, cross-platform, production or
predictive certification is established. Authentic E13 input normalization and
stable match/team/league/lineage identity remain separate gates. Measure HPO over
a real E13 training/validation implementation only once built; the separate
lightweight HPO pilot is not this model or a substitute.
