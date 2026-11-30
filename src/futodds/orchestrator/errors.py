"""Orchestrator error hierarchy and process exit codes."""

from __future__ import annotations


class OrchestratorError(Exception):
    """Base error for the central PRE-MATCH pipeline orchestrator."""


class StageError(OrchestratorError):
    """A pipeline stage failed."""


class UnknownStageError(OrchestratorError):
    """The requested stage name is not in the official DAG."""


class LockError(OrchestratorError):
    """Pipeline lock could not be acquired or was held by another process."""


class CheckpointError(OrchestratorError):
    """Checkpoint ledger is missing, corrupt, or could not be persisted atomically."""


class DriveSyncError(OrchestratorError):
    """Drive transport or manifest-diff operation failed."""


class IntegrityError(OrchestratorError):
    """SHA-256 (or other integrity) check failed closed."""


class CodexMasterWriteError(OrchestratorError):
    """Refused an attempt to write Codex Parquet MASTER artefacts."""


class ConfigurationError(OrchestratorError):
    """Invalid orchestrator configuration or missing required adapter setup."""


# Process exit codes used by the CLI.
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_LOCK = 2
EXIT_INTEGRITY = 3
