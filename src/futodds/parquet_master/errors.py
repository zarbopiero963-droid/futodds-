"""Errors for the self-contained Parquet MASTER package."""

from __future__ import annotations


class ParquetMasterError(Exception):
    """Base error for the Parquet MASTER certification pipeline."""


class IsolatedModeError(ParquetMasterError):
    """Raised when a production MASTER path would be written in isolated mode."""


class TakeoverRefused(ParquetMasterError):
    """Fail-closed refusal to acquire or overwrite a Codex / production MASTER lock."""


class CheckpointError(ParquetMasterError):
    """Atomic checkpoint / chronological commit protocol error."""


class RestoreMismatchError(ParquetMasterError):
    """SHA-256 of a restored remote artifact does not match the local original."""


class ChronologicalCommitError(ParquetMasterError):
    """A later day cannot be committed because an earlier day failed or is missing."""
