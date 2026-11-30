"""FUTODDS central PRE-MATCH pipeline orchestrator.

Permanent, versioned automation for ROADMAP MASTER V6. Any authorised
agent can run a single stage or the full daily PRE-MATCH pipeline from
GitHub + Drive, without a personal VPS and without rewriting scripts.

This package never writes Codex Parquet MASTER artefacts
(``MASTER_LOCK.json``, ``MASTER_CHECKPOINT.json``, ``ingest_state.json``)
and never implements LIVE engines.
"""

from futodds.orchestrator.dag import STAGE_ORDER, known_stages, resolve_plan
from futodds.orchestrator.errors import (
    CodexMasterWriteError,
    IntegrityError,
    LockError,
    OrchestratorError,
)

__all__ = [
    "STAGE_ORDER",
    "known_stages",
    "resolve_plan",
    "CodexMasterWriteError",
    "IntegrityError",
    "LockError",
    "OrchestratorError",
]
