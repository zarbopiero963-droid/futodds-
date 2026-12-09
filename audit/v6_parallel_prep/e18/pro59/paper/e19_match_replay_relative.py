"""Relative archival Replay clock adapter; no PIT claim and no live gateway."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from e19_match_replay_paper import PaperReplay, Quote, ReplayStep, Terminal, clock

_EPOCH = datetime(2000,1,1,tzinfo=timezone.utc)  # Internal coordinate only, never exposed.
_MAX_US = 7*86_400_000_000


def _utc(e):
    if type(e) is not int or not 0 <= e <= _MAX_US:
        raise ValueError("relative elapsed_us integer outside replay range")
    return (_EPOCH+timedelta(microseconds=e)).isoformat()


def _elapsed(s):
    d=clock(s)-_EPOCH
    return d.days*86_400_000_000+d.seconds*1_000_000+d.microseconds


@dataclass(frozen=True)
class RelativeQuote:
    elapsed_us: int
    market: str
    selection: str
    side: str
    odds: str | None
    depth_backer_stake: str | None
    book_status: str
    attested: bool


@dataclass(frozen=True)
class RelativeTerminal:
    elapsed_us: int
    market: str
    selection: str
    outcome: str
    attested: bool


@dataclass(frozen=True)
class RelativeStep:
    elapsed_us: int
    market: str
    selection: str
    side: str
    entry: object | None = None  # Must be EntryIntent when used in synthetic mode.


class RelativePaperReplay:
    """Relative archive chronology is navigation evidence, not publication time.

    Actual archives are diagnostic only by default: a caller cannot switch
    an observed archive quote into an executable paper fill by setting an
    attested bit. Explicit synthetic fixtures can exercise the accounting.
    """
    def __init__(self, *, max_quote_age_seconds, commission, synthetic=False):
        if type(synthetic) is not bool:
            raise ValueError("explicit synthetic mode required")
        self._synthetic=synthetic
        self._paper=PaperReplay(max_quote_age_seconds=max_quote_age_seconds,commission=commission)
        self._viewed=None
        self._advanced=None

    def seek(self, elapsed_us):
        utc=_utc(elapsed_us)
        if self._viewed is not None and elapsed_us<self._viewed:
            self._advanced=None
        self._paper.seek(utc)
        self._viewed=elapsed_us

    def advance(self, step, quotes, terminals):
        if type(step) is not RelativeStep:
            raise ValueError("explicit relative step required")
        cut=_utc(step.elapsed_us)
        if self._advanced is not None and step.elapsed_us<=self._advanced:
            raise ValueError("advance requires strictly increasing relative elapsed time")
        if type(quotes) not in (list,tuple) or type(terminals) not in (list,tuple):
            raise ValueError("explicit source sequences required")
        if any(type(q) is not RelativeQuote for q in quotes) or any(type(t) is not RelativeTerminal for t in terminals):
            raise ValueError("wrong archive quote or terminal type")
        # Caller flags only count for synthetic fixtures. For real archives
        # this immutable view has no virtual fill nor settlement admission.
        src=[Quote(_utc(q.elapsed_us),q.market,q.selection,q.side,
                   q.odds,q.depth_backer_stake,q.book_status,
                   self._synthetic and q.attested is True) for q in quotes]
        finals=([Terminal(_utc(t.elapsed_us),t.market,t.selection,t.outcome,t.attested)
                 for t in terminals] if self._synthetic else [])
        allowed=step.entry if self._synthetic else None
        r=self._paper.advance(ReplayStep(cut,step.market,step.selection,step.side,allowed),
                              src,finals)
        self._viewed=self._advanced=step.elapsed_us
        r.pop("cursor")
        r["elapsed_us"]=step.elapsed_us
        r["clock_scope"]=("SYNTHETIC_RELATIVE" if self._synthetic else "ARCHIVE_RELATIVE_UNATTESTED")
        r["pit_certified"]=False
        if r["quote"] is not None:
            r["quote"]["elapsed_us"]=_elapsed(r["quote"].pop("observed_at"))
        if not self._synthetic:
            r["diagnostic_quote"]=self._diagnostic_quote(step,quotes,terminals)
            if step.entry is not None:
                r["decision"]="ARCHIVE_EVIDENCE_UNQUALIFIED"
        return r

    @staticmethod
    def _diagnostic_quote(step,quotes,terminals):
        pending=[q for q in quotes if q.market==step.market and q.selection in (step.selection,"*")
                 and q.side in (step.side,"*") and q.elapsed_us<step.elapsed_us]
        past_terminal=any(t.market==step.market and t.selection==step.selection
                          and t.elapsed_us<step.elapsed_us for t in terminals)
        # A terminal observation ends the diagnostic market prefix too; it
        # never settles P&L in the unattested relative mode.
        if not pending or past_terminal:
            return None
        latest=max(q.elapsed_us for q in pending)
        winners=[q for q in pending if q.elapsed_us==latest]
        if len(winners)!=1:
            return None
        q=winners[0]
        if q.selection!=step.selection or q.side!=step.side or q.odds is None:
            return None
        from e19_match_replay_paper import decimal
        try:
            if decimal(q.odds)<=1:
                return None
            if q.depth_backer_stake is not None:
                decimal(q.depth_backer_stake)
        except ValueError:
            return None
        return {"elapsed_us":q.elapsed_us,"odds":q.odds,"observed_depth":q.depth_backer_stake,
                "book_status":q.book_status,"executable":False,"diagnostic_only":True}
