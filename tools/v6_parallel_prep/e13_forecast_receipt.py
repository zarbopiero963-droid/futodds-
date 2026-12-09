"""Local score-free forecast receipt; no claim of independent custody or OOS."""
from fractions import Fraction
from hashlib import sha256
from hmac import compare_digest
import json
import os
import re
from secrets import token_hex
import stat

from e13_training_receipt import utc

NAME = "forecast-receipt.json"
MAX_BYTES = 2 * 1024 * 1024
DIGESTS = {"model_sha256", "donor_sha256", "target_sha256", "forecast_sha256"}
FIELDS = DIGESTS | {"scope", "promotion", "forecasts", "excluded_insufficient_history"}


def _pin(value):
    if type(value) is not str or re.fullmatch(r"[a-f0-9]{64}", value) is None:
        raise ValueError("external SHA-256 pin required")
    return value


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _envelope(value):
    if (type(value) is not dict or set(value) != FIELDS
        or value["scope"] != "CALLER_ATTESTED_FORECAST_ONLY" or value["promotion"] is not False):
        raise ValueError("unexpected forecast-only envelope")
    row_list, excluded = value["forecasts"], value["excluded_insufficient_history"]
    if (type(row_list) not in (list, tuple) or type(excluded) is not int or excluded < 0
        or not 1 <= len(row_list) + excluded <= 1200):
        raise ValueError("invalid bounded forecast cohort")
    rows, seen, prior = [], set(), None
    for row in row_list:
        if type(row) not in (tuple, list) or len(row) != 3:
            raise ValueError("score-free forecast triple required")
        key, cutoff, p = row
        if (type(key) is not str or not key.strip() or len(key) > 512
            or type(cutoff) is not str or len(cutoff) > 40 or utc(cutoff).isoformat() != cutoff
            or type(p) is not str or re.fullmatch(r"[0-9]{1,48}/[0-9]{1,48}", p) is None):
            raise ValueError("invalid fixture, UTC cutoff or probability")
        try:
            prob = Fraction(p)
        except ZeroDivisionError as exc:
            raise ValueError("invalid probability denominator") from exc
        position = (cutoff, key)
        if not (0 < prob < 1 and str(prob) == p) or key in seen or (
            prior is not None and prior >= position
        ):
            raise ValueError("noncanonical forecast probability, identity or order")
        prior = position
        seen.add(key)
        rows.append([key, cutoff, p])
    pins = {k: _pin(value[k]) for k in DIGESTS}
    if not compare_digest(sha256(_canonical(rows)).hexdigest(), pins["forecast_sha256"]):
        raise ValueError("forecast digest mismatch")
    return dict(pins, scope="CALLER_ATTESTED_FORECAST_ONLY", promotion=False,
                forecasts=rows, excluded_insufficient_history=excluded)


def _directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    props = os.fstat(fd)
    if props.st_uid != os.getuid() or stat.S_IMODE(props.st_mode) != 0o700:
        os.close(fd)
        raise ValueError("owner-only receipt directory required")
    return fd


def _read(fd):
    entry = os.open(NAME, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    with os.fdopen(entry, "rb") as stream:
        props = os.fstat(stream.fileno())
        if (props.st_uid != os.getuid() or not stat.S_ISREG(props.st_mode)
            or stat.S_IMODE(props.st_mode) != 0o600):
            raise ValueError("private regular forecast receipt required")
        data = stream.read(MAX_BYTES + 1)
    if not 0 < len(data) <= MAX_BYTES:
        raise ValueError("invalid forecast receipt size")
    return data


def publish(directory, forecast):
    """Only create a new filename; intentionally refuse overwrite even on retry."""
    raw = _canonical(_envelope(forecast))
    if len(raw) > MAX_BYTES:
        raise ValueError("forecast receipt size exceeds budget")
    fd = _directory(directory)
    temp = ".forecast-" + token_hex(16)
    try:
        entry = os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
                        0o600, dir_fd=fd)
        try:
            with os.fdopen(entry, "wb") as stream:
                os.fchmod(stream.fileno(), 0o600)
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            os.link(temp, NAME, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
        finally:
            os.unlink(temp, dir_fd=fd)
        os.fsync(fd)
        if _read(fd) != raw:
            raise ValueError("forecast receipt readback mismatch")
        return sha256(raw).hexdigest()
    finally:
        os.close(fd)


def reopen(directory, *, expected_receipt_sha256, expected_donor_sha256, expected_target_sha256):
    """Reopen only with independently supplied trusted pins; this does not score."""
    receipt, donor, target = map(_pin, (
        expected_receipt_sha256, expected_donor_sha256, expected_target_sha256,
    ))
    fd = _directory(directory)
    try:
        raw = _read(fd)
    finally:
        os.close(fd)
    if not compare_digest(sha256(raw).hexdigest(), receipt):
        raise ValueError("external receipt digest mismatch")
    result = _envelope(json.loads(raw))
    if raw != _canonical(result):
        raise ValueError("noncanonical receipt bytes")
    if not (compare_digest(result["donor_sha256"], donor)
            and compare_digest(result["target_sha256"], target)):
        raise ValueError("external split digest mismatch")
    return result
