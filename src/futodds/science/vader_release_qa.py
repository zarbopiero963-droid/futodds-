"""E07 #146: opt-in offline VADER release qualification, not a feature feed."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from math import isfinite
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from .news_lineage_qa import _chronology
from .spatial_exposure_qa import _int

WHEEL_SHA256 = "3bf1d243b98b1afad575b9f22bc2cb1e212b94ff89ca74f8a23a588d024ea311"
_WHEEL_BYTES = 125_950
# PyPI UTC upload timestamp, rounded upward to the next millisecond.
_RELEASE_MS = 1_590_160_020_053
_MEMBERS = ("__init__.py", "vaderSentiment.py", "vader_lexicon.txt", "emoji_utf8_lexicon.txt")

# Only this path is called; the wheel's demo entry point is not executed.
_CHILD = """
import json
import sys
sys.path.insert(0, sys.argv[1])
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
analyzer = SentimentIntensityAnalyzer()
data = json.load(sys.stdin)
json.dump([analyzer.polarity_scores(text)["compound"] for text in data], sys.stdout, allow_nan=False)
"""


@dataclass(frozen=True)
class EnglishDocument:
    text: str
    language: str
    published_ms: int
    available_ms: int


def vader_compound_batch(
    documents: tuple[EnglishDocument, ...], *, wheel: Path,
    cutoff_ms: int, release_available_ms: int,
) -> tuple[float, ...]:
    """Run the pinned English upstream scorer on a small, qualified QA batch."""
    if type(documents) is not tuple or not 1 <= len(documents) <= 64:
        raise ValueError("one to 64 English documents required")
    _int(release_available_ms, _RELEASE_MS, _int(cutoff_ms, 0, 2**63 - 1))
    inputs = []
    for doc in documents:
        if (type(doc) is not EnglishDocument or doc.language != "en"
                or type(doc.text) is not str or len(doc.text) > 4096 or not doc.text.strip()):
            raise ValueError("bounded English document text required")
        _chronology(doc.published_ms, doc.available_ms, cutoff_ms)
        inputs.append(doc.text)
    with wheel.open("rb") as file:
        raw = file.read(_WHEEL_BYTES + 1)
    if len(raw) != _WHEEL_BYTES or sha256(raw).hexdigest() != WHEEL_SHA256:
        raise ValueError("VADER wheel does not match the pinned release")
    with tempfile.TemporaryDirectory(prefix="futodds-vader-qa-") as work:
        package = Path(work) / "vaderSentiment"
        package.mkdir()
        with ZipFile(BytesIO(raw)) as archive:
            for name in _MEMBERS:
                (package / name).write_bytes(archive.read("vaderSentiment/" + name))
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-c", _CHILD, work],
            input=json.dumps(inputs, ensure_ascii=True), capture_output=True, text=True,
            encoding="utf-8", cwd=work, env={}, check=True, timeout=20,
        )
    scores = json.loads(result.stdout)
    if type(scores) is not list or len(scores) != len(inputs) or any(
        type(score) not in (int, float) or not isfinite(score) or abs(score) > 1 for score in scores
    ):
        raise ValueError("unexpected upstream compound output")
    return tuple(map(float, scores))
