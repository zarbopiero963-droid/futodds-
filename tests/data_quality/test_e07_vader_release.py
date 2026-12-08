import os
from pathlib import Path
from unittest.mock import patch

import pytest

from futodds.science.vader_release_qa import EnglishDocument, vader_compound_batch

ORIGIN = 1_590_160_020_053
TIMING = dict(cutoff_ms=ORIGIN + 12, release_available_ms=ORIGIN + 9)


def doc(text="good", language="en", published_ms=10, available_ms=11):
    return EnglishDocument(text, language, ORIGIN + published_ms, ORIGIN + available_ms)


@pytest.mark.parametrize("documents,timing", [
    ((), TIMING),
    ((doc(""),), TIMING),
    ((doc("a" * 4097),), TIMING),
    ((doc(language="it"),), TIMING),
    ((doc(published_ms=12),), TIMING),
    ((doc(available_ms=13),), TIMING),
    ((doc(),), TIMING | {"release_available_ms": ORIGIN + 13}),
    ((doc(),), TIMING | {"release_available_ms": ORIGIN - 1}),
])
def test_preconditions_do_not_read_wheel(documents, timing):
    with pytest.raises(ValueError):
        vader_compound_batch(documents, wheel=Path("never-open.whl"), **timing)


@pytest.mark.parametrize("size", [0, 125_950, 125_951])
def test_wrong_wheel_fails_before_subprocess(tmp_path, size):
    wheel = tmp_path / "substitute.whl"
    wheel.write_bytes(bytes(size))
    with patch("futodds.science.vader_release_qa.subprocess.run") as run:
        with pytest.raises(ValueError, match="pinned release"):
            vader_compound_batch((doc(),), wheel=wheel, **TIMING)
    run.assert_not_called()


def release_oracle(wheel):
    # Independent reference: authored single-token ratings from release lexicon;
    # normalize by separately evaluating a Decimal square root and output grid.
    from decimal import Decimal
    inputs = (("good", "1.9"), ("bad", "-2.5"), ("excellent", "2.7"),
              ("love", "3.2"), ("zcqzx", "0"))
    values = tuple(Decimal(valence) for _, valence in inputs)
    expected = tuple(float((x / (x*x + 15).sqrt()).quantize(Decimal("0.0001"))) for x in values)
    observed = vader_compound_batch(tuple(doc(word) for word, _ in inputs), wheel=wheel, **TIMING)
    if observed != expected:
        raise AssertionError(f'VADER release score mismatch: {observed!r} != {expected!r}')


def test_oracle_mismatch_fails_without_python_asserts():
    with patch(__name__ + ".vader_compound_batch", return_value=(0.0,) * 5):
        with pytest.raises(AssertionError, match="score mismatch"):
            release_oracle(Path("not-used.whl"))


if __name__ == "__main__":
    release_oracle(Path(os.environ["FUTODDS_QA_VADER_WHEEL"]))
    print("VADER release: 5 independent single-token checks PASS")
