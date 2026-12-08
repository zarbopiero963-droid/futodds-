# E08 — Supplemental lifetime properties: 76

Scope: Weibull mean and median in the lifetime summary, not a model fit. Exact factorials and 100-digit Decimal arithmetic are independent of the runtime's `lgamma`/exp implementation. The cases use exactly representable inverse shapes.

- Mean: compare scale × n! for n = 16, 256, 512. Includes subnormal mean, an overflowing Gamma intermediate with representable scaled result, and true overflow of the final result. Relative tolerance 1e-12, no absolute tolerance.
- Median: evaluate scale × (ln 2)^n independently, over four scales/shapes; check the median to relative tolerance 1e-12 and verify survival 0.5 at the independently calculated quantile to relative tolerance 2e-14.
- Named deliberate fault: direct binary64 `scale * gamma(1 + n)` instead of the log-scaled mean. The approved HARD test requires detection alongside the three existing faults. Actual runtime source is unchanged.

This is scoped PROPERTY, numerical STRESS, and targeted MUTATION evidence. It does not certify every domain branch or authorize promotion. No fitted or censored real-event cohort, real-data lifetime-validation result, OOS result, or independent end-to-end certification is claimed.
