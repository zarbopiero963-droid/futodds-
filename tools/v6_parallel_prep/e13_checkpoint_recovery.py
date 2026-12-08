"""Owner-only Linux checkpoint publication for an isolated local volume.

An externally pinned model checkpoint is staged and verified before a
no-overwrite commit. Never treats a corrupt artifact as an ordinary retry.
Not a distributed lock, adversarial same-UID guard or Drive implementation.
"""
from hashlib import sha256
import os
import re
import secrets
import stat

_LIMIT=16_384


def _check(raw, expected):
    if (type(raw) is not bytes or not 1<=len(raw)<=_LIMIT
        or type(expected) is not str or re.fullmatch(r"[a-f0-9]{64}",expected) is None
        or sha256(raw).hexdigest()!=expected):
        raise ValueError("externally pinned checkpoint bytes required")
    return raw


def _read(fd, name, expected):
    try:
        item=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
    except FileNotFoundError:
        return None
    with os.fdopen(item,"rb") as stream:
        props=os.fstat(stream.fileno())
        if (not stat.S_ISREG(props.st_mode) or props.st_uid!=os.getuid()
            or stat.S_IMODE(props.st_mode)!=0o600):
            raise ValueError("private regular checkpoint required")
        return _check(stream.read(_LIMIT+1),expected)


def _publish_link(fd, src, dest):
    try:
        os.link(src,dest,src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
        return True
    except FileExistsError:
        return False


def safe_checkpoint(directory, *, expected_sha, raw=None, after_pending=None):
    """Return verified bytes without overwriting an existing pending or commit.

    A digest-addressed incomplete transaction can resume with no fitted bytes
    supplied by the caller when a valid pending object exists. If interrupted
    while writing the random temporary before it was made pending, supplying
    already-pinned bytes can retry only that incomplete staging step.
    """
    if type(expected_sha) is not str or re.fullmatch(r"[a-f0-9]{64}",expected_sha) is None:
        raise ValueError("external SHA-256 required")
    if raw is not None:
        _check(raw,expected_sha)
    fd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        props=os.fstat(fd)
        if props.st_uid!=os.getuid() or stat.S_IMODE(props.st_mode)!=0o700:
            raise ValueError("expected owner-only checkpoint directory")
        pending=expected_sha+".pending.json"
        committed=expected_sha+".model.json"
        already=_read(fd,committed,expected_sha)
        if already is not None:
            return already,"ALREADY_COMMITTED"
        staged=_read(fd,pending,expected_sha)
        created=False
        if staged is None:
            if raw is None:
                raise ValueError("no complete pending checkpoint to resume")
            fresh=".e13-owner-temp-"+secrets.token_hex(16)
            item=os.open(fresh,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
            try:
                with os.fdopen(item,"wb") as stream:
                    os.fchmod(stream.fileno(),0o600)
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
                created=_publish_link(fd,fresh,pending)
            finally:
                # The only deletion is our own exclusive new temporary path.
                os.unlink(fresh,dir_fd=fd)
            staged=_read(fd,pending,expected_sha)
            if staged is None:
                raise ValueError("pending checkpoint disappeared")
        os.fsync(fd)
        if after_pending is not None:
            after_pending()
        committed_now=_publish_link(fd,pending,committed)
        os.fsync(fd)
        verified=_read(fd,committed,expected_sha)
        if verified is None:
            raise ValueError("committed checkpoint disappeared")
        if not committed_now:
            return verified,"ALREADY_COMMITTED"
        return verified,"COMMITTED" if created else "RESUMED_PENDING"
    finally:
        os.close(fd)
