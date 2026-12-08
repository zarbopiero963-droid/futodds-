# E08 — SD04 experiment receipts and SD05 local sensitivity

Synthetic reference only. Neither contract validates match data, requires
training, estimates causal effects or establishes predictive accuracy.

## SD04 — bounded offline experiment-grid bookkeeping

For a fixed configuration and root integer seed, SHA-256 binds the UTF-8 bytes
of Python's sorted-key, ASCII-escaped JSON object with fields cfg and seed
and its existing separators. The child seed remains the unsigned integer
in the first eight hex digits. Configuration and seed identity do not bind
code, model, input data, environment, callback side effects or results.

Existing canonical JSON configurations retain their digest, child seed,
and key-permutation invariance. Input values are ordinary unambiguous JSON
values (None, booleans, bounded int, finite float, Unicode scalar strings,
JSON lists and string-keyed dictionaries), not implicit string conversions.
Nested tuples, custom values, non-finite floats and surrogate code points
are rejected rather than silently coerced. The callable receives a fresh copy.
Grid axes may be a list, tuple, range or 1-D NumPy array; numerical ndarray
elements go through normal list conversion. Top-level seed is reserved.
Root seed is an unsigned 64-bit integer. Limits: 32 axes, 4096 combinations,
16 KiB encoded configuration and JSON depth 32. The entire grid is validated
before any dispatch, with a pre-serialization cumulative budget counting repeated
visits to shared list/dict nodes rather than object identity, including rejection of duplicate canonical receipts or
two distinct receipts sharing the 32-bit derived seed.

The independent test has four frozen hash/seed pairs and a known pair of
different canonical inputs sharing first eight SHA-256 digits. That case
must fail before invoking even an earlier valid callback. No cryptographic
claim beyond SHA-256 identity of the scoped inputs is made.

## SD05 — local finite differences on represented coordinates

For axis center x with actual left spacing l and right spacing r (both
positive), the derivative of the local three-point quadratic interpolant
is [r (f(x)-f(x-l))/l + l (f(x+r)-f(x))/r] / (l+r). This reduces to the usual
central difference when the spacings agree. If the requested displacement
rounds to x, the nearest distinct float on that side is used; when a finite
side is unavailable the request is invalid. Ratios use represented floats
as exact rationals to avoid intermediate overflow/underflow; no precision
can be recovered when the callback rounds away the underlying signal.

Callbacks must supply a finite real numeric scalar at all three points.
Arrays and nonnumeric string/bool/complex outputs are rejected, even where
plain float conversion would have accepted them. Nonfinite coordinates,
callbacks and unrepresentable finite-difference results fail closed.
Elasticity is gradient times x divided by baseline f(x); when the baseline
is ±0 it is undefined (NaN), not zero. Numerical oracles include an analytic
monomial/linear function, asymmetric adjacent representable floats, and a
zero derivative on an asymmetric quadratic fixture, and a
finite derivative requiring differences larger than binary64 range.
No assertion is made for nondifferentiable functions, choice of optimal step,
or inference from noisy historical data.

Run the new synthetic test with:
PYTHONPATH=src python -m pytest -q tests/scientific/test_sd04_sd05_edge_oracles.py
