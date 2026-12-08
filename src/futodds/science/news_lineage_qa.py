"""E07 #148-150: lineage diagnostics and pre-cutoff sentiment aggregation."""
from dataclasses import dataclass
from math import fsum

from .spatial_exposure_qa import _identifier, _int


def _chronology(published_ms: int, available_ms: int, cutoff_ms: int) -> int:
    cutoff = _int(cutoff_ms, 0, 2**63 - 1)
    published = _int(published_ms, 0, cutoff)
    _int(available_ms, published, cutoff)
    return cutoff - published


@dataclass(frozen=True)
class ClaimReport:
    report_id: str
    claim_id: str
    origin: str | None
    stance: str
    published_ms: int
    available_ms: int


@dataclass(frozen=True)
class ClaimCoverage:
    support_only: int
    contradict_only: int
    mixed_origins: int
    unresolved_reports: int


def claim_origin_coverage(
    reports: tuple[ClaimReport, ...], *, claim_id: str, cutoff_ms: int,
) -> ClaimCoverage:
    """Summarize supplied provenance, not truth, independence or insider activity."""
    _identifier(claim_id)
    _int(cutoff_ms, 0, 2**63 - 1)
    by_origin: dict[str, set[str]] = {}
    seen: set[str] = set()
    unknown = 0
    for report in reports:
        ident = _identifier(report.report_id)
        if ident in seen or report.claim_id != claim_id:
            raise ValueError("duplicate report or different claim")
        seen.add(ident)
        _chronology(report.published_ms, report.available_ms, cutoff_ms)
        if report.stance not in ("SUPPORT", "CONTRADICT"):
            raise ValueError("unsupported evidentiary stance")
        if report.origin is None:
            unknown += 1
        else:
            by_origin.setdefault(_identifier(report.origin), set()).add(report.stance)
    return ClaimCoverage(
        sum(s == {"SUPPORT"} for s in by_origin.values()),
        sum(s == {"CONTRADICT"} for s in by_origin.values()),
        sum(len(s) == 2 for s in by_origin.values()),
        unknown,
    )


def sentiment_decay_weight(
    *, published_ms: int, available_ms: int, cutoff_ms: int, half_life_ms: int,
) -> float:
    """One at publication, halving every half-life; reject post-cutoff inputs."""
    age = _chronology(published_ms, available_ms, cutoff_ms)
    half_life = _int(half_life_ms, 1, 2**63 - 1)
    return 2.0 ** (-age / half_life)


@dataclass(frozen=True)
class TeamSentimentItem:
    document_id: str
    team_id: str
    original_story_id: str
    score_ppm: int
    published_ms: int
    available_ms: int


@dataclass(frozen=True)
class TeamSentiment:
    score: float
    eligible_stories: int
    excluded_old: int
    weight_total: float


def team_sentiment_score(
    items: tuple[TeamSentimentItem, ...], *, team_id: str, cutoff_ms: int,
    half_life_ms: int, max_age_ms: int,
) -> TeamSentiment:
    """Average of pre-scored distinct stories, not a population survey."""
    _identifier(team_id)
    _int(cutoff_ms, 0, 2**63 - 1)
    half_life = _int(half_life_ms, 1, 2**63 - 1)
    max_age = _int(max_age_ms, 0, min(64 * half_life, 2**63 - 1))
    seen: set[str] = set()
    stories: set[str] = set()
    weights, terms = [], []
    excluded = 0
    for item in items:
        ident = _identifier(item.document_id)
        story = _identifier(item.original_story_id)
        if ident in seen or story in stories or item.team_id != team_id:
            raise ValueError("duplicate document/story or different team")
        seen.add(ident)
        stories.add(story)
        score = _int(item.score_ppm, -1_000_000, 1_000_000) / 1_000_000
        age = _chronology(item.published_ms, item.available_ms, cutoff_ms)
        if age > max_age:
            excluded += 1
            continue
        weight = sentiment_decay_weight(
            published_ms=item.published_ms, available_ms=item.available_ms,
            cutoff_ms=cutoff_ms, half_life_ms=half_life,
        )
        weights.append(weight)
        terms.append(score * weight)
    if not weights:
        raise ValueError("no eligible sentiment story")
    total = fsum(weights)
    return TeamSentiment(fsum(terms) / total, len(weights), excluded, total)
