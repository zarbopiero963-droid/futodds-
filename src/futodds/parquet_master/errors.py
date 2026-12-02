"""Errors for the self-contained Parquet MASTER package."""

from __future__ import annotations


class ParquetMasterError(Exception):
    """Base error for the Parquet MASTER certification pipeline."""


class IsolatedModeError(ParquetMasterError):
    """Raised when a production MASTER path would be written in isolated mode."""


class TakeoverRefused(ParquetMasterError):
    """Fail-closed refusal to acquire or overwrite a Codex / production MASTER lock."""


class LockCorruptError(TakeoverRefused):
    """Existing MASTER_LOCK.json is unreadable, incomplete, or has an invalid expiry.

    Fail-closed: a corrupt lock is never treated as expired and never stolen.
    """


class FenceError(ParquetMasterError):
    """The local fencing token does not match the remote MASTER_LOCK.json."""


class CheckpointError(ParquetMasterError):
    """Atomic checkpoint / chronological commit protocol error."""


class EvidenceError(CheckpointError):
    """MASTER_PASS was requested without mandatory positive gate/restore evidence."""


class RestoreMismatchError(ParquetMasterError):
    """SHA-256 of a restored remote artifact does not match the local original."""


class ChronologicalCommitError(ParquetMasterError):
    """A later day cannot be committed because an earlier day failed or is missing."""


class DriveError(ParquetMasterError):
    """Google Drive backend error (including duplicate-file and read-back failures)."""


class PreconditionFailed(DriveError):
    """A conditional Drive update (If-Match / etag / headRevisionId) was rejected.

    Another writer changed the object; the caller must fail closed and re-inspect.
    """


class ResourceSuspended(ParquetMasterError):
    """Scheduling is paused because RAM or free disk is below the safe minimum."""


class HandoverError(TakeoverRefused):
    """A Codex single-writer handover record is missing, incomplete, or does not verify."""
