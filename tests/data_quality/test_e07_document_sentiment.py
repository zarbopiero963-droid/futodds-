from fractions import Fraction
from itertools import product
from math import lcm, prod

import pytest

from futodds.science.document_sentiment_qa import lexical_polarity, news_polarity

TIME = dict(document_language="en", model_language="en", published_ms=8, available_ms=9,
            cutoff_ms=10, model_available_ms=7)
MODEL = dict(positive_documents=2, negative_documents=3, training_labels_available_ms=6)
LEX = (("gain", 500_000), ("loss", -1_000_000), ("flat", 0))
COUNTS = (("gain", 3, 0), ("loss", 0, 2), ("flat", 1, 1))


def test_lexical_occurrences_and_coverage():
    result = lexical_polarity(("gain", "gain", "loss", "x", "flat"), LEX, **TIME)
    assert (result.polarity, result.covered_tokens, result.total_tokens) == (0, 4, 5)
    assert lexical_polarity(("gain", "loss"), LEX, **TIME).polarity == Fraction(-1, 4)
    assert lexical_polarity(("x",), LEX, **TIME).polarity is None


def test_lexical_oracle_on_625_documents():
    # Atom shares in a 2-point exact valence scale, independently enumerated.
    atoms = {"gain": 1, "loss": -2, "flat": 0}
    for words in product(("gain", "loss", "flat", "unk", "new"), repeat=4):
        votes = [atoms[w] for w in words if w in atoms]
        result = lexical_polarity(words, LEX, **TIME)
        assert result.polarity == (Fraction(sum(votes), 2 * len(votes)) if votes else None)
        assert result.covered_tokens == len(votes)


def test_posterior_oracle_on_256_documents():
    # Count equiprobable discrete paths from two urns of equal padded size.
    positive, negative = ("gain",) * 4 + ("loss", "flat", "flat"), (
        "gain", "loss", "loss", "loss", "flat", "flat",
    )
    grid = lcm(len(positive), len(negative))
    urns = [positive * (grid // len(positive)), negative * (grid // len(negative))]
    for words in product(("gain", "loss", "flat", "unk"), repeat=4):
        covered = tuple(w for w in words if w != "unk")
        paths = [prior * prod(urn.count(w) for w in covered)
                 for prior, urn in zip((2, 3), urns, strict=True)]
        result = news_polarity(words, COUNTS, **MODEL, **TIME)
        assert result.positive_posterior == (Fraction(paths[0], sum(paths)) if covered else None)
        assert result.covered_tokens == len(covered)


def test_vocab_denominators_include_other_terms():
    assert news_polarity(("gain",), COUNTS, **MODEL, **TIME).positive_posterior == Fraction(16, 23)
    assert news_polarity(("gain",), COUNTS[:2], **MODEL, **TIME).positive_posterior == Fraction(32, 47)


@pytest.mark.parametrize("changes", [
    {"published_ms": 10}, {"available_ms": 11}, {"model_available_ms": 11},
    {"cutoff_ms": 8}, {"document_language": "it"}, {"document_language": "EN"},
])
def test_bad_provenance_rejected_for_both(changes):
    with pytest.raises(ValueError):
        lexical_polarity(("gain",), LEX, **(TIME | changes))
    with pytest.raises(ValueError):
        news_polarity(("gain",), COUNTS, **MODEL, **(TIME | changes))


@pytest.mark.parametrize("tokens", [(), ["gain"], ("Gain",), ("gain!",), ("gain",) * 257])
def test_malformed_prepared_documents(tokens):
    with pytest.raises(ValueError):
        lexical_polarity(tokens, LEX, **TIME)


def test_bad_lexicon_and_counts():
    for bad in (LEX + (LEX[0],), (("gain", True),), (("gain", 1_000_001),)):
        with pytest.raises(ValueError):
            lexical_polarity(("gain",), bad, **TIME)
    for bad in (COUNTS + (COUNTS[0],), (("gain", 0, 0),), (("gain", -1, 1),)):
        with pytest.raises(ValueError):
            news_polarity(("gain",), bad, **MODEL, **TIME)


@pytest.mark.parametrize("changes", [
    {"positive_documents": 0}, {"negative_documents": True}, {"training_labels_available_ms": 8},
])
def test_reject_bad_prior_or_training_time(changes):
    with pytest.raises(ValueError):
        news_polarity(("gain",), COUNTS, **(MODEL | changes), **TIME)
