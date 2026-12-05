# OpenRouter consultations

Reserved location under the `t445u` documentation architecture.

**PL-16 Batch 1 (2026-11-30 Europe/Rome (UTC+1)): no OpenRouter consultations were performed.**
Independent mathematical verification used SciPy, published closed forms and
from-scratch recodes, not an LLM consultation, as the source of expected
values.


## Hook for a later stream (t449u point 7)

Point 7 of the owner mandate — an OpenRouter comparison of independently
verified formulas against a second-model consultation — is **intentionally
not performed in PL-16_MATH_FIXES**. This directory is the placeholder.
A later stream should add dated consultation records here without changing
`math_equivalence_state` unless the consultation is corroborated by an
independent (non-LLM) reference.

## Portable filenames

Evidence records now use `consultation-<SHA-256 of UTF-8 consultation_id>.json`.
The original `consultation_id` and all evidence record bytes remain unchanged;
the filename digest is an address derived from the ID, not a document checksum.
Resolve links by the ID in the record and validate names with
`python scripts/check_windows_checkout_paths.py` from a full checkout.
