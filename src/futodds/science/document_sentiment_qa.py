"""E07 #145/#147: offline document polarity candidates, not outcome models."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import re

from .news_lineage_qa import _chronology
from .spatial_exposure_qa import _int

_TOKEN = re.compile(r"[a-z0-9][a-z0-9_'’-]{0,47}")
_LANG = re.compile(r"[a-z]{2,3}(?:-[a-z]{2})?")


def _token(value: str) -> str:
    if type(value) is not str or _TOKEN.fullmatch(value) is None:
        raise ValueError("invalid prepared token")
    return value


def _prepared(tokens, *, document_language, model_language, published_ms, available_ms,
              cutoff_ms, model_available_ms):
    _chronology(published_ms, available_ms, cutoff_ms)
    _int(model_available_ms, 0, cutoff_ms)
    if type(document_language) is not str or _LANG.fullmatch(document_language) is None:
        raise ValueError("invalid declared language")
    if type(model_language) is not str or document_language != model_language:
        raise ValueError("language mismatch")
    if type(tokens) is not tuple or not 1 <= len(tokens) <= 256:
        raise ValueError("bounded nonempty prepared document required")
    return Counter(_token(t) for t in tokens)


@dataclass(frozen=True)
class LexicalPolarity:
    polarity: Fraction | None
    covered_tokens: int
    total_tokens: int


def lexical_polarity(
    tokens: tuple[str, ...], lexicon: tuple[tuple[str, int], ...], *,
    document_language: str, model_language: str,
    published_ms: int, available_ms: int, cutoff_ms: int, model_available_ms: int,
) -> LexicalPolarity:
    """Average supplied token valence (ppm) over covered occurrences only."""
    observed = _prepared(
        tokens, document_language=document_language, model_language=model_language,
        published_ms=published_ms, available_ms=available_ms, cutoff_ms=cutoff_ms,
        model_available_ms=model_available_ms,
    )
    if type(lexicon) is not tuple or not 1 <= len(lexicon) <= 64_000:
        raise ValueError("bounded lexicon required")
    scores = {}
    for token, score in lexicon:
        token = _token(token)
        if token in scores:
            raise ValueError("duplicate lexicon entry")
        scores[token] = _int(score, -1_000_000, 1_000_000)
    n = sum(observed[t] for t in scores)
    value = Fraction(sum(observed[t] * scores[t] for t in scores), n * 1_000_000) if n else None
    return LexicalPolarity(value, n, len(tokens))


@dataclass(frozen=True)
class NewsPolarity:
    positive_posterior: Fraction | None
    covered_tokens: int
    total_tokens: int


def news_polarity(
    tokens: tuple[str, ...], token_counts: tuple[tuple[str, int, int], ...], *,
    positive_documents: int, negative_documents: int, training_labels_available_ms: int,
    document_language: str, model_language: str,
    published_ms: int, available_ms: int, cutoff_ms: int, model_available_ms: int,
) -> NewsPolarity:
    """Binary multinomial Naive Bayes using prior, add-one and qualified counts.

    Rows are token, positive count, negative count over the complete frozen vocabulary.
    Out-of-vocabulary tokens are excluded. No covered words means abstention.
    """
    observed = _prepared(
        tokens, document_language=document_language, model_language=model_language,
        published_ms=published_ms, available_ms=available_ms, cutoff_ms=cutoff_ms,
        model_available_ms=model_available_ms,
    )
    _int(training_labels_available_ms, 0, model_available_ms)
    positives = _int(positive_documents, 1, 10**9)
    negatives = _int(negative_documents, 1, 10**9)
    if type(token_counts) is not tuple or not 1 <= len(token_counts) <= 64_000:
        raise ValueError("bounded complete model vocabulary required")
    counts = {}
    totals = [0, 0]
    for token, positive, negative in token_counts:
        token = _token(token)
        if token in counts:
            raise ValueError("duplicate vocabulary entry")
        counts[token] = _int(positive, 0, 10**9), _int(negative, 0, 10**9)
        if not any(counts[token]):
            raise ValueError("unsupported vocabulary entry")
        totals[0] += positive
        totals[1] += negative
    weights = [Fraction(positives), Fraction(negatives)]
    n = 0
    for token, frequency in observed.items():
        if token in counts:
            n += frequency
            for i, count in enumerate(counts[token]):
                weights[i] *= Fraction(count + 1, totals[i] + len(counts)) ** frequency
    value = weights[0] / sum(weights) if n else None
    return NewsPolarity(value, n, len(tokens))
