# E08 — Score-grid invariants, slots 19–22

Synthetic exact dyadic inputs only. The test computes integer atoms, marginal sums and sparse score lookups independently of the runtime masks. Transposition swaps correct scores, keeps total-goal probabilities, reverses goal differences and preserves raw tail mass. The 257×257 square stress case includes structural zeros; raw sums and probabilities are binary-exact, with absolute tolerance 1e-14 only for normalization's summed output. Four named mathematical faults are injected in memory and must fail through assertions in the numeric oracle; no file mutations or runtime changes.

This complements earlier per-ID reference checks; it does not certify all application domains, underlying empirical distributions, actual cutoff availability, or predictive performance.
