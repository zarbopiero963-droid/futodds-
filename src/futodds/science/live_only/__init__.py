"""LIVE_ONLY pure-mathematics components (Batch 3D).

This package is quarantined: no PRE-MATCH module may import it (enforced by
tests/science/test_batch3d_live_import_guard.py). Every function takes the
in-play state explicitly as arguments; nothing here reads a live feed, places
a bet or is wired into any pipeline. The LIVE phase has not started.
"""

LIVE_ONLY = True
